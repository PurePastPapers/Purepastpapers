"""Screen every starting part and rank evidence for review without modifying content."""
import argparse
import collections
import json
import re
import sqlite3
import zlib
from pathlib import Path

from geometry import compact, encoded, blake, protected, published, regions, read


def rx(s):
    return re.compile(s, re.I)


WORK = rx(r"\b(?:us(?:e|ing)|from|with|taking|substitut(?:e|ing)|refer(?:ring)? to)\b.{0,38}?"
          r"\b(?:your|you (?:found|calculated|obtained|drew|plotted|gave))\s*(?:(?:answer|value|result|solution|equation|working|graph|diagram|table|sketch|line|estimate|data|calculation|model|response|expression)s?)?.{0,28}?"
          r"\b(?:part|question|answer to|answer in|result from)\s*\.?\s*(?:\(?[a-h]\)|\d)")
PREVIOUS = rx(r"\b(?:your (?:graph|diagram|sketch|plot|line|histogram|answer|estimates?|results?)"
              r" (?:from|to|in|above|for)|(?:part|question) ?\(?[a-z0-9.]+\)? ?above|hence\b)")
PRINTED = rx(r"\b(?:given that|it is given|show that|prove that|deduce that|you (?:may|should) use the value)\b")
OPTIONAL = rx(r"\b(?:or otherwise|alternative method|or use|if you (?:have|do|did) not|if you (?:cannot|could not)|alternatively)\b")
FT = rx(r"\b(?:follow[- ]?through|e\.?c\.?f|ft\b|their (?:value|answer|graph|result|response|work|figure|equation|line|calculation|estimate))")
NEEDS = rx(r"\b(?:(?:figure|fig\.?|diagram|table|graph|source|extract|map|resource|image|photograph|passage)\s+(?:[A-Z]|\d{1,2}(?:\.\d+)?))\b")
SPACE = rx(r"\b(?:draw|label|complete|sketch|plot|shade|circle|tick|write on|mark on|annotate)\b")
UNAVAILABLE = rx(r"(?:removed|omitted|unavailable|not (?:been )?reproduced|unable to reproduce).{0,48}?(?:copyright|permission)|"
                 r"(?:copyright|permission).{0,63}?(?:removed|omitted|unavailable|not (?:been )?reproduced)")
TURN = rx(r"\b(?:continued (?:on|over)|continue(?:s)? on|turn (?:over|to page)|go to page|see (?:the )?next page|on the (?:following|next|opposite|previous) page)\b")
OTHER = rx(r"\b(?:blank page|end of questions|there are no questions printed|intentionally blank|additional page|do not write on this page)\b")
ALTERNATE = rx(r"\b(?:alternative (?:method|solution|route)|method (?:2|two)|either\b.{0,70}\bor\b)")
LEVELS = rx(r"\b(?:indicative content|level [12345]\b|level of response|levels of response|band [12345]\b|assessment grid)\b")
NUMBER = rx(r"^(?:question\s+|q\s*)?0*(\d{1,3})\b")


def image_path(url):
    parts = (url or '').split('/')
    if len(parts) == 4 and parts[0] == 'assets':
        return 'data/' + parts[1] + '-assets/' + parts[2] + '.json', parts[3]
    return '', ''


def scan(run, receipts, out):
    pixels = sqlite3.connect(run / 'images.db', timeout=40)
    data = sqlite3.connect(run / 'geometry.db', timeout=40)
    report = sqlite3.connect(out)
    report.execute('pragma journal_mode=WAL')
    report.execute('create table if not exists papers(pid text primary key, stamp text, stats text, signals blob)')
    counts = collections.Counter()
    version = blake(Path(__file__).read_bytes())
    by_file = dict(pixels.execute('select path, hash||rule from processed'))
    for paper, qs in published():
        pid, sid = paper['paper_id'], paper['subject_id']
        r = read(receipts / sid / (pid + '.json'))
        evidence = data.execute('select stamp,evidence from papers where pid=?', (pid,)).fetchone()
        if not evidence:
            raise RuntimeError('Run geometry.py first for ' + pid)
        files = {image_path(q['content'].get(field))[0] for q in qs
                 for field in ['question_image_url', 'mark_scheme_image_url']}
        stamp = blake(encoded([version, evidence[0], r['stamp'], sorted((f, by_file.get(f)) for f in files)]))
        last = report.execute('select stamp,stats from papers where pid=?', (pid,)).fetchone()
        if last and last[0] == stamp:
            counts.update(json.loads(last[1]))
            continue
        images = {}
        for f in files:
            if not f:
                continue
            for key, sha, stats in pixels.execute("""select key, a.sha, m.result from assets a join metrics m
                    on m.sha=a.sha and m.rule='pixels-1' where a.path=?""", (f,)):
                images[f, key] = (sha, json.loads(stats))
        rows = json.loads(zlib.decompress(evidence[1]))
        result, totals = {}, collections.Counter()
        fingerprints = {}
        positions = {q['question_id']: i for i, q in enumerate(qs)}
        for i, q in enumerate(qs):
            uid = q['question_id']
            raw = rows[uid]
            v = q.get('provenance') or {}
            ctx = q.get('context') or {}
            status = r['parts'][uid]
            task = raw['q'] or raw['own'] or compact(q.get('preview_text'))
            scheme = raw['s'] or compact(q['content'].get('mark_scheme_html'))
            setup = raw['c'] or compact(ctx.get('shared_stem_html'))
            depends = q.get('depends_on_question_ids') or []
            group = status.get('start', [uid])
            separate = not depends
            signals = []
            def flag(name, yes=True):
                if yes:
                    signals.append(name)
            sources = []
            for role, text, field, cuts in [('qp', task, 'question_image_url', raw['edges'][0]),
                                            ('ms', scheme, 'mark_scheme_image_url', raw['edges'][1])]:
                source = regions(v, role)
                seq = [reg.get('page') for reg in source]
                flag('turn:' + role, len(set(seq)) > 1)
                flag('reversed:' + role, seq != sorted(seq))
                flag('nonconsecutive:' + role, any(b-a > 1 for a, b in zip(seq, seq[1:])))
                flag('blank page wording:' + role, OTHER.search(text))
                flag('rights wording:' + role, UNAVAILABLE.search(text))
                key = image_path(q['content'].get(field))
                image = images.get(key)
                if key[0] and not image:
                    flag('missing:' + role)
                if not image:
                    continue
                sha, dims = image
                sources.append(sha)
                w, h = dims['width'], dims['height']
                ink = dims['ink']
                l, t, right, b = dims['edges']
                flag('low ink:' + role, ink < 200 or ink < w*h*.00055)
                flag('very tall:' + role, h > w*3)
                flag('side edge:' + role, max(l, right) > 6)
                flag('line edge:' + role, any(4 <= end < w*.58 for end in (t, b)))
                flag('text and ink edge:' + role, any(7 <= (t if edge == 'top' else b) < w*.42
                                                     for _, _, edge in cuts))
                flag('small:' + role, h < 26 or w < 150)
                prior = fingerprints.get((role, sha))
                if prior and prior != uid:
                    flag('shared bytes:' + role)
                fingerprints[role, sha] = uid
            if len(sources) == 2 and len(set(sources)) == 1:
                flag('question equals scheme')
            flag('missing context candidate', NEEDS.search(task) and not (setup or depends or ctx.get('figures')
                 or ctx.get('intros') or ctx.get('stem_image_url') or ctx.get('official_resources') or ctx.get('booklet_image_url')))
            flag('continuation cue', TURN.search(task))
            flag('diagram task', SPACE.search(task))
            flag('alternative scheme', ALTERNATE.search(scheme))
            flag('levels', LEVELS.search(scheme))
            flag('follow through', FT.search(scheme))
            flag('first', not i)
            flag('last', i+1 == len(qs))
            flag('historical dependency', any(x not in positions for x in depends))
            flag('forward dependency', any(positions.get(x, -1) >= i for x in depends))
            flag('unreconciled marks', v.get('printed_tariffs') and all(isinstance(x, int) for x in v['printed_tariffs'])
                 and sum(v['printed_tariffs']) != q['marks'])
            flag('inline source unavailable', ctx.get('required_stimulus_unavailable'))
            flag('group', len(group) > 1)
            flag('group missing dependency', any(x not in group for x in depends))
            flag('supplied statement', PRINTED.search(setup))
            flag('paper outside practice', status['state'] != 'selectable')
            flag('partial response', q.get('part_label') and q.get('scheme_scope') != 'part')
            flag('deferred material', ctx.get('lead_in_image_url') or ctx.get('intros'))
            candidate = WORK.search(task)
            optional = OPTIONAL.search(task)
            earlier = PREVIOUS.search(task)
            if depends:
                kind = 'linked'
            elif optional and (candidate or earlier or FT.search(scheme)):
                kind = 'alternative route'
            elif candidate:
                kind = 'explicit earlier work cue'
            elif earlier:
                kind = 'earlier work cue'
            elif PRINTED.search(setup):
                kind = 'printed statement'
            elif FT.search(scheme):
                kind = 'scheme follow-through cue only'
            elif task:
                kind = 'no explicit cue'
            else:
                kind = 'text unavailable'
            flag('review explicit', bool(candidate and not optional and separate))
            result[uid] = [kind, signals]
            totals.update(['class:' + kind, *signals])
        totals['papers'] = 1
        totals['units'] = len(qs)
        with report:
            report.execute('insert or replace into papers values (?,?,?,?)',
                           (pid, stamp, json.dumps(totals), zlib.compress(encoded(result), 3)))
        counts.update(totals)
    print(json.dumps(counts, indent=2))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for field in ['run', 'receipts', 'out']:
        cli.add_argument(field, type=protected)
    args = cli.parse_args()
    scan(args.run, args.receipts, args.out)
