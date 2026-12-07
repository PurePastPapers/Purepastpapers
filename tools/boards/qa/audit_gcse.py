#!/usr/bin/env python3
"""Audit staged GCSE content independently using the publisher PDFs and a coverage ledger."""

import argparse
import base64
from collections import Counter
from contextlib import ExitStack, closing
import hashlib
import io
from itertools import combinations, pairwise, product
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

import fitz
import numpy as np
from PIL import Image, ImageDraw

from audit_packs import cached_pdfs, pdfium_source_pixels, region_boxes, walk_values


BOARD_HOSTS = {
    'aqa': ('aqa.org.uk', 'cdn.sanity.io'),
    'edexcel': ('qualifications.pearson.com',),
    'pearson edexcel': ('qualifications.pearson.com',),
    'ocr': ('ocr.org.uk',),
    'eduqas': ('eduqas.co.uk', 'wjec.co.uk'),
    'wjec eduqas': ('eduqas.co.uk', 'wjec.co.uk'),
    'wjec': ('wjec.co.uk', 'eduqas.co.uk'),
}
ROLES = {
    'question': ('full_paper_pdf_url', 'source_regions'),
    'scheme': ('full_mark_scheme_pdf_url', 'part_scheme_regions'),
}
BLOCKED_SOURCE = {'held', 'locked', 'withheld', 'withdrawn', 'unpublished', 'missing', 'not_sat'}
VALID_SOURCE = {'scored', 'partial', 'catalogue', *BLOCKED_SOURCE}


def load(path):
    return json.loads(path.read_text())


def rendered_asset(path):
    return isinstance(path, str) and path.startswith('assets/') and path.endswith(('.webp', '.png', '.jpg'))


def official(url, board):
    if not isinstance(url, str):
        return False
    parsed = urlsplit(url)
    host = parsed.hostname or ''
    if host == 'cdn.sanity.io' and not parsed.path.startswith('/files/p28bar15/green/'):
        return False
    return parsed.scheme == 'https' and not parsed.username and not parsed.password and any(
        host == site or host.endswith('.' + site)
        for site in BOARD_HOSTS.get(str(board).lower(), ())
    )


def tag_index(spec):
    points = {}

    def visit(node, tier=None):
        if isinstance(node, list):
            for item in node:
                visit(item, tier)
        elif isinstance(node, dict):
            tier = node.get('tier', tier)
            for key in ('spec_point_id', 'id', 'section_id'):
                if node.get(key):
                    points[node[key]] = tier
            for alias in node.get('legacy_ids') or []:
                points[alias] = tier
            for value in node.values():
                if isinstance(value, (list, dict)):
                    visit(value, tier)
    visit(spec)
    return points


def overlay(path, document, regions, raw):
    panels = []
    for page, rectangle in region_boxes(document, regions):
        pix = page.get_pixmap(matrix=fitz.Matrix(.95, .95), alpha=False)
        panel = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
        drawn = ImageDraw.Draw(panel)
        box = tuple(round(float(v) * .95) for v in rectangle)
        drawn.rectangle(box, outline='#b91c1c', width=4)
        drawn.rectangle((0, 0, 90, 22), fill='white')
        drawn.text((3, 3), f'PDF p{page.number + 1}', fill='#18253c')
        panels.append(panel)
    with Image.open(io.BytesIO(raw)) as image:
        crop = image.convert('RGB')
    # Preserve the entire published image at a comparable scale.
    crop.thumbnail((600, 800 * len(panels)))
    sheet = Image.new('RGB', (max(p.width for p in panels) + crop.width + 20,
                              max(sum(p.height for p in panels), crop.height) + 24), 'white')
    ImageDraw.Draw(sheet).text((4, 4), 'Publisher PDF regions and published crop', fill='#18253c')
    y = 24
    for panel in panels:
        sheet.paste(panel, (0, y))
        y += panel.height
    sheet.paste(crop, (sheet.width - crop.width, 24))
    sheet.save(path)


def stack(pieces, gap):
    expected = Image.new('RGB', (max(piece.width for piece in pieces),
                                sum(piece.height for piece in pieces) + gap * (len(pieces)-1)), 'white')
    y = 0
    for piece in pieces:
        expected.paste(piece, (0, y))
        y += piece.height + gap
    return expected


def similar_stack(actual, pieces):
    remaining = actual.height - sum(piece.height for piece in pieces)
    gaps = len(pieces) - 1
    if remaining < 0 or (not gaps and remaining) or (gaps and (remaining % gaps or remaining // gaps > 24)):
        return False
    if max(piece.width for piece in pieces) != actual.width:
        return False
    expected = np.asarray(stack(pieces, remaining // gaps if gaps else 0).convert('L'), dtype=np.int16)
    rendered = np.asarray(actual.convert('L'), dtype=np.int16)
    difference = np.abs(expected-rendered)
    dark = expected < 125
    if not dark.any():
        return False
    # JPG/WebP quantisation can change tonal values. Require the strong-ink masks to
    # agree as well, so a wrong prompt/scheme cannot pass on mostly empty white space.
    actual_dark = rendered < 140
    return (difference.mean() <= 2.2 and (dark & actual_dark).sum() / dark.sum() >= .94
            and (actual_dark & (expected < 155)).sum() / max(1, actual_dark.sum()) >= .94)


def pixel_match(raw, document, path, regions, rasters):
    boxes = list(region_boxes(document, regions))
    bounds = max(rect.width for _, rect in boxes)
    with Image.open(io.BytesIO(raw)) as encoded:
        actual = encoded.convert('RGB')
    estimate = actual.width / bounds
    for scale in dict.fromkeys([1.6, 1.5, 1.55, 1.65, 1.75, 2, 150 / 72, round(estimate, 2)]):
        if abs(actual.width - scale * bounds) > 3:
            continue
        pieces = []
        for page, rect in boxes:
            pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=rect, alpha=False)
            pieces.append(Image.frombytes('RGB', (pix.width, pix.height), pix.samples))
        if similar_stack(actual, pieces):
            return 'pymupdf'
    if not all('bbox' in region for region in regions):
        return None
    import pypdfium2
    with pypdfium2.PdfDocument(path) as pdf:
        if pdfium_source_pixels(raw, pdf, regions):
            return 'pdfium_clipped'
        for scale, use_media_box in ((1.6, False), (1.6, True), (1.5, False)):
            pieces = []
            for region in regions:
                number = region['page']
                key = (path, scale, number, use_media_box)
                if key not in rasters:
                    if len(rasters) >= 28:
                        rasters.pop(next(iter(rasters)))
                    with closing(pdf[number - 1]) as page:
                        if use_media_box:
                            page.set_cropbox(*page.get_mediabox())
                        with closing(page.render(scale=scale)) as pix:
                            rasters[key] = pix.to_pil().convert('RGB')
                page_image = rasters[key]
                rect = tuple(round(edge * size) for edge, size in zip(
                    region['bbox'], (*page_image.size, *page_image.size)))
                crop = page_image.crop(rect)
                rotate = region.get('rotate_degrees', 0)
                pieces.append(crop.rotate(rotate, expand=True) if rotate else crop)
            if similar_stack(actual, pieces):
                return 'pdfium_media_box' if use_media_box else 'pdfium_crop_box'
    return None


class Review:
    def __init__(self, args):
        self.args = args
        self.root = args.root.resolve()
        self.pdfs = cached_pdfs(args.sources)
        self.findings = []
        self.counts = Counter()
        self.paper_ids = set()
        self.members = set()
        self.papers = []
        self.overlay_results = []
        self.ledger = {}
        self.cache_spec = {}
        self.cached_assets = {}
        self.rasters = {}
        report_index_path = self.root/'data/reports/index.json'
        self.report_index = load(report_index_path) if report_index_path.is_file() else {}
        if args.registered and not self.report_index:
            self.flag('missing_runtime_report_index', None)
        self.registered = load(self.root/'data/packs/index.json')
        if args.overlay_dir:
            args.overlay_dir.mkdir(parents=True, exist_ok=True)
        if args.registered:
            self.pack_entries = {x['file']: x['subject_id'] for x in self.registered['packs']}
            self.subjects = {x['subject_id']: x for x in load(self.root/'data/subjects.json')}
        if args.inventory:
            for entry in load(args.inventory)['papers']:
                paper_id = entry['paper_id']
                if paper_id in self.ledger:
                    self.flag('inventory_duplicate', paper_id)
                self.ledger[paper_id] = entry
                if entry['state'] not in VALID_SOURCE:
                    self.flag('inventory_invalid_status', paper_id, actual=entry['state'])
                if entry['state'] not in {'scored', 'partial'} and not entry.get('reason'):
                    self.flag('inventory_missing_hold_reason', paper_id)

    def flag(self, code, paper, unit=None, source=None, severity='fail', **details):
        self.findings.append(dict(severity=severity, code=code, paper_id=paper,
                                  question_id=unit, source=source, **details))

    def source_issue(self, code, paper, unit=None, source=None, **details):
        self.flag(code, paper, unit, source,
                  severity='review' if self.args.reference else 'fail', **details)

    def load_asset(self, asset, pid):
        if asset in self.cached_assets:
            return self.cached_assets[asset]
        base = self.root/asset
        if base.is_file():
            raw = base.read_bytes()
        else:
            segments = Path(asset).parts
            if len(segments) != 4 or segments[2] != pid:
                raise ValueError('asset path lacks same-paper namespace')
            _, bank, paper, filename = segments
            bundle_path = self.root/'data'/f'{bank}-assets'/f'{paper}.json'
            if bundle_path not in self.cached_assets:
                self.cached_assets[bundle_path] = load(bundle_path)
            bundle = self.cached_assets[bundle_path]
            if bundle['paper_id'] != pid:
                raise ValueError('asset catalogue belongs to another paper')
            entry = bundle['assets'][filename]
            raw = base64.b64decode(entry['base64'], validate=True)
            if hashlib.sha256(raw).hexdigest() != entry['sha256']:
                raise ValueError('asset payload SHA-256 differs')
        with Image.open(io.BytesIO(raw)) as image:
            image.load()
            if image.width < 12 or image.height < 8 or sum(image.convert('L').histogram()[:160]) < 14:
                raise ValueError('blank or implausibly small crop')
        self.cached_assets[asset] = raw
        self.counts['assets_decoded'] += 1
        return raw

    def pdf(self, sha, opened, docs):
        path = self.pdfs.get(sha)
        if not path:
            return None, None
        if sha not in docs:
            docs[sha] = opened.enter_context(fitz.open(path))
        return docs[sha], path

    def compare(self, paper, unit, role, asset, sha, regions, url, opened, docs):
        pid, qid = paper['paper_id'], unit['question_id']
        details = {'role': role, 'asset': asset, 'sha256': sha, 'regions': regions}
        if not sha or not regions:
            self.source_issue('region_or_hash_missing', pid, qid, url, **details)
            return
        document, path = self.pdf(sha, opened, docs)
        if not document:
            self.source_issue('source_pdf_not_in_cache', pid, qid, url, **details)
            return
        self.counts[f'{role}_regions_checked'] += 1
        try:
            raw = self.load_asset(asset, pid)
            method = pixel_match(raw, document, path, regions, self.rasters)
            if method:
                self.counts[method] += 1
                self.counts[f'{role}_reconstructed'] += 1
            else:
                self.source_issue('crop_differs_from_recorded_source', pid, qid, url, **details)
            if qid in self.args.overlay:
                filename = self.args.overlay_dir/f'{qid}-{role}.png'
                with fitz.open(path) as overlay_source:
                    if method == 'pdfium_media_box':
                        for page in overlay_source:
                            page.set_cropbox(page.mediabox)
                    overlay(filename, overlay_source, regions, raw)
                self.overlay_results.append(dict(paper_id=pid, question_id=qid, role=role, reconstruction=method,
                                                 pdf=url, pages=[r['page'] for r in regions], file=str(filename)))
        except (OSError, KeyError, ValueError, TypeError, IndexError) as error:
            self.flag('region_comparison_error', pid, qid, url, error=str(error), **details)

    def coverage(self, paper, units):
        pid = paper['paper_id']
        caps = {u['question_id']: u['marks'] for u in units}
        option_ids = set()
        selections = []
        counts = paper.get('choice_choose', [])
        for index, group in enumerate(paper.get('choice_groups') or []):
            options = [option if isinstance(option, list) else [option] for option in group]
            keys = set(key for option in options for key in option)
            choose = counts[index] if index < len(counts) else 1
            if (type(choose) is not int or not 0 < choose <= len(options)
                    or not all(options) or any(len(set(option)) != len(option) for option in options)
                    or not all(type(caps.get(key)) is int for key in keys)):
                self.flag('invalid_paper_choice', pid, group=index, options=options, choose=choose)
                continue
            option_ids.update(keys)
            selections.append([set().union(*combination) for combination in combinations(options, choose)])
        mandatory = sum(c for qid, c in caps.items() if qid not in option_ids and type(c) is int)
        works = {unit['question_id']: unit.get('work') or {} for unit in units}
        caps_by_choice = []
        for combination in product(*selections):
            chosen = set().union(*combination)
            if paper.get('choice_rule') == 'two_distinct_works':
                if len(chosen) != 2:
                    continue
                first, second = (works[key] for key in chosen)
                if not (first.get('id') and second.get('id') and first['id'] != second['id']
                        and {first.get('type'), second.get('type')} in ({'text'}, {'text', 'film'})):
                    continue
            caps_by_choice.append(mandatory + sum(caps[key] for key in chosen))
        if not caps_by_choice:
            self.flag('no_legal_paper_choices', pid)
        minimum = min(caps_by_choice, default=0)
        maximum = max(caps_by_choice, default=0)
        paper_cap = paper.get('total_marks')
        partial = (paper.get('coverage_status') == 'partial' or paper.get('resources_only')
                   or (type(paper_cap) is int and type(paper.get('available_marks')) is int
                       and paper['available_marks'] < paper_cap))
        available = paper.get('available_marks')
        if type(paper_cap) is not int or maximum > paper_cap:
            self.flag('paper_cap_exceeded_or_missing', pid, expected=paper_cap, actual=maximum)
        elif units and (minimum != paper_cap or maximum != paper_cap):
            if not partial or (available is not None and available != maximum):
                self.source_issue('attainable_paper_cap_differs', pid, source=paper.get('full_paper_pdf_url'), expected=paper_cap,
                                  minimum=minimum, maximum=maximum, available_marks=available)
        return minimum, maximum, bool(partial)

    def check_report(self, paper, units, ledger, opened, docs, slug):
        pid = paper['paper_id']
        url = paper.get('examiner_report_url')
        reports = self.report_index.get('papers', self.report_index.get('reports', {}))
        entry = reports.get(pid) if isinstance(reports, dict) else None
        if not url:
            if units and not self.args.reference and not ledger.get('report_status') in {
                'board_not_published', 'unavailable', 'specimen', 'withheld', 'paper_level_only'
            }:
                self.flag('report_availability_unresolved', pid)
            return
        if not official(url, paper.get('board')):
            self.source_issue('report_source_is_not_board_host', pid, source=url)
        if ledger.get('examiner_report', {}).get('url', url) != url:
            self.flag('report_url_differs_from_inventory', pid, source=url)
        local_reports = [str(path.relative_to(self.root)) for path in
                         (self.root/'data/reports'/slug/f'{pid}.json',
                          self.root/'data/imports'/slug/'reports'/f'{pid}.json') if path.is_file()]
        report_path = ledger.get('report_file') or (entry or {}).get('file') or next(iter(local_reports), None)
        if self.args.registered and report_path and not entry:
            self.flag('report_not_registered', pid, source=url, report_file=report_path)
        if not report_path:
            self.counts['paper_level_report_links'] += 1
            if units and not self.args.reference and ledger.get('report_status') != 'paper_level_only':
                self.flag('paper_level_report_scope_unverified', pid, source=url)
            return
        path = self.root/report_path
        if not path.is_file() and not report_path.startswith('data/'):
            path = self.root/'data/reports'/report_path
        report = load(path)
        if (report.get('paper_id') != pid or report.get('subject_id') != paper.get('subject_id')
                or report.get('source_url') != url):
            self.flag('report_identity_differs', pid, source=url, report_file=str(path))
        expected_sha = ledger.get('examiner_report', {}).get('sha256', report.get('source_sha256'))
        if expected_sha != report.get('source_sha256'):
            self.flag('report_hash_differs_from_inventory', pid, source=url, report_file=str(path))
        doc, _ = self.pdf(expected_sha, opened, docs)
        if not doc:
            self.source_issue('report_pdf_not_in_cache', pid, source=url, sha256=expected_sha)
        if doc and report.get('source_pages') != len(doc):
            self.flag('report_page_count_differs', pid, source=url, expected=len(doc), actual=report.get('source_pages'))
        active_number = {str(u.get('question_number')).lstrip('0') for u in units}
        page_count = len(doc) if doc else (report.get('source_pages') or 0)
        for section in [report.get('general') or {}, *report.get('sections', [])]:
            pages = section.get('pages', [])
            if any(type(page) is not int or not 1 <= page <= page_count for page in pages):
                self.flag('report_page_outside_pdf', pid, source=url, pages=pages)
                continue
            for target in section.get('targets', []):
                number = str(target.get('q', '')).lstrip('0')
                if number and number not in active_number:
                    # Reports can legitimately cover withheld parts as well.
                    self.counts['report_targets_outside_active_questions'] += 1
            if doc:
                bodies = [' '.join(doc[p-1].get_text(sort=order).casefold().split())
                          for p in pages for order in (False, True)]
                for paragraph in section.get('paras', []):
                    words = (paragraph.get('t') or '').casefold().split()
                    anchors = [' '.join(words[i:i+6]) for i in range(0, len(words)-5, 6)]
                    if len(words) >= 12 and anchors and not paragraph.get('img') and not any(
                            anchor in body for anchor in anchors for body in bodies):
                        self.source_issue('report_text_not_found_on_assigned_page', pid, source=url,
                                          pages=pages, section=section.get('id'))
        self.counts['scoped_report_bundles'] += 1

    def check_pack(self, path):
        pack = load(path)
        paper, = pack['papers']
        units = pack['questions']
        pid, sid = paper['paper_id'], paper['subject_id']
        self.cached_assets.clear()
        self.rasters.clear()
        self.counts['packs'] += 1
        self.counts['units'] += len(units)
        if pid in self.paper_ids or path.stem != pid:
            self.flag('duplicate_paper_or_wrong_filename', pid, file=str(path))
        self.paper_ids.add(pid)
        ledger = self.ledger.get(pid, {})
        if self.args.inventory and not ledger:
            self.flag('paper_absent_from_inventory', pid)
        if ledger.get('state') in BLOCKED_SOURCE:
            self.flag('held_paper_has_pack', pid, state=ledger['state'])
        identities = ('subject_id', 'board', 'level', 'year', 'series', 'tier', 'spec_code')
        qualification = paper.get('qualification_code') or paper.get('spec_code')
        for field in (*identities, 'paper_code', 'total_marks'):
            if field in ledger and ledger[field] != paper.get(field):
                self.flag('paper_differs_from_inventory', pid, field=field,
                          expected=ledger[field], actual=paper.get(field))
        if self.args.registered:
            name = str(path.relative_to(self.root/'data/packs'))
            if self.pack_entries.get(name) != sid or sid not in self.subjects:
                self.flag('missing_or_wrong_runtime_registration', pid, file=name, subject=sid)
            tiers = self.subjects.get(sid, {}).get('tiers') or []
            if tiers and paper.get('tier') not in tiers:
                self.flag('invalid_registered_paper_tier', pid, expected=tiers, actual=paper.get('tier'))
        if sid not in self.cache_spec:
            spec_path = self.root/'data/specs'/f'{sid}.json'
            self.cache_spec[sid] = tag_index(load(spec_path)) if spec_path.is_file() else {}
        tags = self.cache_spec[sid]
        paper_tier = paper.get('tier')
        ids = [u['question_id'] for u in units]
        order = {qid: no for no, qid in enumerate(ids)}
        caps = {u['question_id']: u['marks'] for u in units}
        if len(order) != len(ids) or ids != paper.get('question_ids'):
            self.flag('pack_question_identity_or_order_differs', pid, expected=paper.get('question_ids'), actual=ids)
        if ledger.get('question_caps') is not None and ledger['question_caps'] != caps:
            expected = ledger['question_caps']
            self.flag('scored_parts_differ_from_independent_source_ledger', pid,
                      missing=sorted(expected.keys()-caps.keys()), unexpected=sorted(caps.keys()-expected.keys()),
                      mismatched=sorted(key for key in expected.keys() & caps.keys() if expected[key] != caps[key]))
        if 'question_order' in ledger and ledger['question_order'] != ids:
            self.flag('printed_order_differs_from_source_ledger', pid)
        if ledger.get('state') == 'scored' and not units:
            self.flag('expected_scored_paper_has_no_units', pid)
        if ledger.get('state') == 'catalogue' and units:
            self.flag('catalogue_resource_exposes_scored_units', pid)
        minimum, maximum, partial = self.coverage(paper, units)
        if ledger.get('state') == 'partial' and not partial:
            self.flag('partial_paper_can_present_as_complete', pid, source=paper.get('full_paper_pdf_url'))
        held = set(ledger.get('held_question_ids', []))
        printed_order = []
        self.papers.append(dict(paper_id=pid, subject_id=sid, qualification=qualification,
                                year=paper.get('year'), series=paper.get('series'), tier=paper_tier,
                                component=paper.get('paper_code'), units=len(units), partial=partial,
                                min_marks=minimum, attainable_marks=maximum, printed_marks=paper.get('total_marks')))
        for unit in units:
            qid = unit['question_id']
            content, provenance = (unit.get(k) or {} for k in ('content', 'provenance'))
            context = unit.get('context') or {}
            if qid in self.members:
                self.flag('question_id_reused_across_papers', pid, qid)
            self.members.add(qid)
            if unit.get('paper_id') != pid or any(unit.get(k) != paper.get(k) for k in identities):
                self.flag('unit_differs_from_parent_identity', pid, qid,
                          fields=[key for key in (*identities, 'paper_id') if unit.get(key) != paper.get(key)])
            if (unit.get('qualification_code') or unit.get('spec_code')) != qualification:
                self.flag('wrong_qualification', pid, qid)
            if type(unit.get('marks')) is not int or unit['marks'] < 1:
                self.flag('invalid_unit_tariff', pid, qid, actual=unit.get('marks'))
            if qid in held or context.get('required_stimulus_unavailable'):
                if unit.get('include_in_custom_pool') or not partial:
                    self.flag('held_question_exposed_to_scoring', pid, qid, source=paper.get('full_paper_pdf_url'))
            dependencies = unit.get('depends_on_question_ids') or []
            if len(dependencies) != len(set(dependencies)) or any(order.get(d, len(ids)) >= order[qid] for d in dependencies):
                self.flag('dependency_missing_cross_paper_duplicate_or_out_of_order', pid, qid, dependencies=dependencies)
            if dependencies:
                self.counts['dependency_units'] += 1
            primary = unit.get('primary_spec_points') or []
            if unit.get('include_in_custom_pool') and (not primary or provenance.get('reviewer_type') != 'model'):
                self.source_issue('practisable_unit_missing_model_tag_evidence', pid, qid)
            for tag in primary + (unit.get('crossover_spec_points') or []):
                if tag not in tags:
                    self.source_issue('tag_missing_from_qualification_spec', pid, qid, tag=tag)
                if paper_tier == 'Foundation' and str(tags.get(tag)).lower() == 'higher':
                    self.flag('higher_only_tag_in_foundation', pid, qid, tag=tag)
            regions = provenance.get('source_regions') or []
            if regions and not self.args.reference:
                first = regions[0]
                box = first.get('bbox') or first.get('bbox_points')
                if box:
                    printed_order.append((qid, (first.get('page'), box[1])))
            for asset in set(item for item in walk_values(unit) if rendered_asset(item)):
                try:
                    self.load_asset(asset, pid)
                except (OSError, KeyError, ValueError, TypeError) as error:
                    self.flag('asset_missing_invalid_or_blank', pid, qid, asset=asset, error=str(error))
            if not context.get('required_stimulus_unavailable') and not content.get('question_image_url'):
                self.source_issue('official_question_crop_missing', pid, qid, paper.get('full_paper_pdf_url'))
            if not context.get('required_stimulus_unavailable') and not content.get('mark_scheme_image_url'):
                self.source_issue('official_scheme_crop_missing', pid, qid, paper.get('full_mark_scheme_pdf_url'))
        for (prev_id, prev), (qid, current) in pairwise(printed_order):
            if current < prev:
                self.flag('source_rectangles_out_of_printed_order', pid, qid, previous=prev_id,
                          expected_after=prev, actual=current, source=paper.get('full_paper_pdf_url'))
        with ExitStack() as opened:
            docs = {}
            for role, (link_field, region_field) in ROLES.items():
                url = paper.get(link_field)
                if units and not official(url, paper.get('board')):
                    self.source_issue('paper_source_is_not_board_host', pid, source=url, role=role)
                independent = ledger.get('question_paper' if role == 'question' else 'mark_scheme', {})
                if independent.get('url', url) != url:
                    self.flag('paper_source_url_differs_from_inventory', pid, source=url, role=role)
                for unit in units:
                    provenance = unit.get('provenance') or {}
                    sha = provenance.get(f'{role}_source_sha256')
                    if independent.get('sha256', sha) != sha:
                        self.flag('source_hash_differs_from_inventory', pid, unit['question_id'], url,
                                  role=role, expected=independent['sha256'], actual=sha)
                    regions = provenance.get(region_field)
                    if role == 'scheme' and not regions:
                        regions = provenance.get('scheme_regions')
                    if not regions:
                        pages_key = 'inline_prompt_pdf_pages' if role == 'question' else 'inline_scheme_pdf_pages'
                        regions = [{'page': page, 'bbox': [0, 0, 1, 1]}
                                   for page in provenance.get(pages_key, [])]
                    asset = (unit.get('content') or {}).get(
                        'question_image_url' if role == 'question' else 'mark_scheme_image_url')
                    if asset:
                        self.compare(paper, unit, role, asset, sha, regions, url, opened, docs)
                    if role == 'question':
                        context = unit.get('context') or {}
                        stem = context.get('stem_image_url')
                        stem_regions = provenance.get('context_regions_refined') or provenance.get('context_regions')
                        if stem and stem_regions:
                            self.compare(paper, unit, 'stem', stem, sha, stem_regions, url, opened, docs)
            self.check_report(paper, units, ledger, opened, docs, path.parent.name)

    def finish(self):
        for pid, expected in self.ledger.items():
            if expected['state'] in ('scored', 'partial') and pid not in self.paper_ids:
                self.flag('expected_public_paper_missing_pack', pid, source=expected.get('question_paper', {}).get('url'))
        matched = {entry['question_id'] for entry in self.overlay_results}
        for qid in set(self.args.overlay)-matched:
            self.flag('requested_overlay_not_generated', None, qid)
        return {'counts': dict(self.counts), 'papers': self.papers,
                'overlays_generated': self.overlay_results, 'findings': self.findings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument('--sources', type=Path, action='append', required=True)
    parser.add_argument('--inventory', type=Path, help='Independently prepared inventory with expected, held and available papers')
    parser.add_argument('--paper', action='append', default=[])
    parser.add_argument('--overlay', action='append', default=[], help='Generate an overlay pair for this exact question ID')
    parser.add_argument('--overlay-dir', type=Path)
    parser.add_argument('--registered', action='store_true', help='Verify activated runtime registry rows')
    parser.add_argument('--reference', action='store_true', help='Report legacy source/provenance differences for calibration')
    parser.add_argument('banks', nargs='+')
    args = parser.parse_args()
    if args.overlay and not args.overlay_dir:
        parser.error('--overlay requires --overlay-dir')
    for source in args.sources:
        if not source.is_dir():
            parser.error(f'source directory does not exist: {source}')
    review = Review(args)
    all_packs = []
    for bank in args.banks:
        paths = sorted((review.root/'data/packs'/bank).glob('*.json'))
        if args.paper:
            paths = [path for path in paths if path.stem in args.paper]
        if not paths:
            review.flag('no_matching_packs', None, bank=bank)
        all_packs.extend(paths)
    for path in all_packs:
        try:
            review.check_pack(path)
        except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as error:
            review.flag('pack_could_not_be_audited', path.stem, file=str(path), error=str(error))
    evidence = review.finish()
    print(json.dumps(evidence, indent=2))
    return bool([finding for finding in evidence['findings'] if finding['severity'] == 'fail'])


if __name__ == '__main__':
    raise SystemExit(main())
