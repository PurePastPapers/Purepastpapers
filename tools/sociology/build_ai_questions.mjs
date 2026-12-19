#!/usr/bin/env node
/**
 * Build the AQA A-level Sociology (7192) AI specification questions pack.
 *
 * Inputs (reviewed markdown in tools/sociology/ai/; edit them, not the pack):
 *   grids.md
 *   p1-questions.md, p1-schemes.md
 *   p2-questions.md, p2-schemes.md
 *   p3-questions.md, p3-schemes.md
 *
 * Output:
 *   data/packs/sociology-ai/AQA_7192_AI_SPEC.json (source_type ai_spec_question, no paper)
 *
 * Usage: node tools/sociology/build_ai_questions.mjs [--check]
 */
import { mkdirSync, readFileSync, existsSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const SRC = resolve(ROOT, 'tools/sociology/ai');
const OUT = resolve(ROOT, 'data/packs/sociology-ai/AQA_7192_AI_SPEC.json');
const SPEC_PATH = resolve(ROOT, 'data/specs/AQA_ALEVEL_SOC_7192.json');

const PACK_ID = 'aqa_7192_ai_spec';
const EXPECTED_COUNT = 90;
const EXPECTED_ITEMS = 50;
const AI_LABEL = 'AI-written practice question. Not an official AQA question.';
const FILES = [
  ['p1-questions.md', 'p1-schemes.md'],
  ['p2-questions.md', 'p2-schemes.md'],
  ['p3-questions.md', 'p3-schemes.md'],
];

const IN_ROUTE_PREFIXES = ['4.1.1', '4.1.2', '4.1.3', '4.2.2', '4.2.5', '4.3.1'];
const OUT_OF_ROUTE_PREFIXES = ['4.2.1', '4.2.3', '4.2.4', '4.2.6', '4.2.7', '4.2.8'];

function fail(msg) {
  console.error(`build_ai_questions (sociology): ${msg}`);
  process.exit(1);
}

function esc(text) {
  return String(text)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}

function inline(text) {
  let out = esc(text);
  out = out.replace(/\*\*(.+?)\*\*/g, '<b>$1</b>');
  out = out.replace(/(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])/g, '<i>$1</i>');
  out = out.replace(/`(.+?)`/g, '$1');
  return out;
}

function mdToHtml(lines) {
  const out = [];
  let para = [];
  let items = [];
  let table = [];

  function flush() {
    if (para.length) {
      out.push(`<p>${inline(para.join(' '))}</p>`);
      para = [];
    }
    if (items.length) {
      out.push('<ul>' + items.map((i) => `<li>${inline(i)}</li>`).join('') + '</ul>');
      items = [];
    }
    if (table.length) {
      const rows = table.filter((r) => !/^\|\s*[:-]+/.test(r));
      const cells = (r) => r.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map((c) => c.trim());
      const [head, ...body] = rows;
      out.push(
        '<table class="xms-table xms-levels"><thead><tr>' +
          cells(head).map((c) => `<th>${inline(c)}</th>`).join('') +
          '</tr></thead><tbody>' +
          body.map((r) => '<tr>' + cells(r).map((c) => `<td>${inline(c)}</td>`).join('') + '</tr>').join('') +
          '</tbody></table>',
      );
      table = [];
    }
  }

  for (const raw of lines) {
    const s = raw.trim();
    if (!s || s === '---') {
      flush();
    } else if (s.startsWith('|')) {
      if (para.length || items.length) flush();
      table.push(s);
    } else if (s.startsWith('- ') || s.startsWith('* ')) {
      if (para.length || table.length) flush();
      items.push(s.slice(2).trim());
    } else if (s.startsWith('#')) {
      flush();
      out.push(`<div class="xms-h">${inline(s.replace(/^#+\s*/, ''))}</div>`);
    } else {
      if (table.length) flush();
      if (items.length && !para.length) flush();
      para.push(s);
    }
  }
  flush();
  return out.join('');
}

function collectSpecLeaves(specJson) {
  const allIds = new Set();
  const leaves = [];
  function walk(node) {
    if (Array.isArray(node)) {
      node.forEach(walk);
    } else if (node && typeof node === 'object') {
      if (node.id) allIds.add(node.id);
      const kids = node.children || node.topics || node.points;
      if (Array.isArray(kids) && kids.length) {
        kids.forEach(walk);
      } else if (node.id) {
        leaves.push(node.id);
      }
    }
  }
  walk(specJson.sections);
  return { allIds, leaves };
}

function parseGrids(text) {
  const grids = {};
  const blocks = text.split(/^## Grid:\s*/m).slice(1);
  for (const block of blocks) {
    const lines = block.replace(/\r\n/g, '\n').split('\n');
    const key = lines[0].trim();
    let title = null;
    const tableLines = [];
    for (const raw of lines.slice(1)) {
      const s = raw.trim();
      if (s.startsWith('Title:')) title = s.slice('Title:'.length).trim();
      else if (s.startsWith('|')) tableLines.push(s);
    }
    if (!title || !tableLines.length) fail(`bad grid definition: ${key}`);
    grids[key] = { title, tableHtml: mdToHtml(tableLines) };
  }
  return grids;
}

function splitPapers(text) {
  const papers = new Map();
  let key = null;
  for (const raw of text.replace(/\r\n/g, '\n').split('\n')) {
    const m = raw.match(/^# Practice Paper ([123]), set (\d+)\b/);
    if (m) {
      key = `${m[1]}_${m[2]}`;
      papers.set(key, { paper: Number(m[1]), set: Number(m[2]), lines: [] });
    } else if (raw.startsWith('# ')) {
      key = null;
    } else if (key) {
      papers.get(key).lines.push(raw);
    }
  }
  return papers;
}

function parseItemBlock(quoteLines, ctx) {
  const stripped = quoteLines.map((l) => l.replace(/^>\s?/, '').trim()).filter((l) => l.length > 0);
  if (!stripped.length) fail(`${ctx}: empty item blockquote`);
  const labelMatch = stripped[0].match(/^\*\*(Item [A-Z])\*\*$/);
  if (!labelMatch) fail(`${ctx}: first item line must be **Item X**, got ${stripped[0]}`);
  const label = labelMatch[1];
  let idx = 1;
  let heading = null;
  if (idx < stripped.length && /^\*\*[^*].*\*\*$/.test(stripped[idx])) {
    heading = stripped[idx].slice(2, -2).trim();
    idx += 1;
  }
  const paras = [];
  let note = null;
  for (; idx < stripped.length; idx += 1) {
    const s = stripped[idx];
    if (s.startsWith('*(') && s.endsWith(')*')) {
      note = s.slice(2, -2).trim();
    } else {
      paras.push(s);
    }
  }
  if (!paras.length) fail(`${ctx}: item has no body paragraphs`);
  if (!note || !/AI-written practice item/i.test(note)) fail(`${ctx}: item missing AI disclaimer note`);
  return { label, heading, paras, note };
}

function parseQuestions(paper, set, lines) {
  const questions = [];
  let i = 0;
  while (i < lines.length) {
    const m = lines[i].trim().match(/^## Q(\d+) \[(\d+) marks\]$/);
    if (!m) {
      i += 1;
      continue;
    }
    const n = Number(m[1]);
    const padded = m[1].padStart(2, '0');
    const marks = Number(m[2]);
    const ctx = `P${paper} S${set} Q${padded}`;
    const block = [];
    i += 1;
    while (i < lines.length && !/^## Q\d+ /.test(lines[i].trim()) && lines[i].trim() !== '---') {
      block.push(lines[i]);
      i += 1;
    }

    let j = 0;
    while (j < block.length && !block[j].trim()) j += 1;
    const specLine = (block[j] || '').trim();
    const sm = specLine.match(/^\*Spec:\s*(AQA_SOC_[\w.]+)(?:\s*\(crossover\s+([^)]+)\))?\*$/);
    if (!sm) fail(`${ctx}: bad spec line: ${specLine}`);
    const primary = sm[1];
    const crossovers = sm[2] ? sm[2].split(',').map((s) => s.trim()).filter(Boolean) : [];
    j += 1;

    const quoteLines = [];
    const stemLines = [];
    for (; j < block.length; j += 1) {
      const s = block[j].trim();
      if (!s) continue;
      if (/^Read \*\*Item [A-Z]\*\* below and answer the question that follows\.$/.test(s)) continue;
      if (s.startsWith('>')) quoteLines.push(s);
      else stemLines.push(s);
    }

    const item = quoteLines.length ? parseItemBlock(quoteLines, ctx) : null;
    const fullStem = stemLines.join(' ').trim();
    const stemMatch = fullStem.match(/^(.*?)\s*\*\*\[(\d+) marks\]\*\*$/);
    if (!stemMatch) fail(`${ctx}: stem missing trailing **[N marks]**: ${fullStem.slice(0, 80)}`);
    if (Number(stemMatch[2]) !== marks) fail(`${ctx}: heading marks ${marks} != stem marks ${stemMatch[2]}`);

    questions.push({
      paper,
      set,
      n,
      padded,
      marks,
      primary,
      crossovers,
      item,
      stem: stemMatch[1].trim(),
    });
  }
  if (questions.length !== 6) fail(`P${paper} S${set}: expected 6 questions, got ${questions.length}`);
  return questions;
}

function parseSchemes(paper, set, lines) {
  const schemes = new Map();
  let cur = null;
  for (const raw of lines) {
    const s = raw.trim();
    const m = s.match(/^## Q(\d+) \[(\d+) marks\] \| grid:\s*([a-z0-9_]+)$/);
    if (m) {
      cur = {
        n: Number(m[1]),
        marks: Number(m[2]),
        grid: m[3],
        lines: [],
      };
      schemes.set(cur.n, cur);
    } else if (s === '---') {
      cur = null;
    } else if (cur) {
      cur.lines.push(raw);
    }
  }
  return schemes;
}

function itemHtml(item) {
  const parts = [
    '<div class="xq xq--sources">',
    `<div class="xq-row xq-srctitle"><b>${esc(item.label)}</b></div>`,
    `<div class="xq-row xq-srcai">Read ${esc(item.label)} below and answer the question that follows.</div>`,
    '<div class="xq-src">',
  ];
  if (item.heading) {
    parts.push(`<div class="xq-srchead"><b>${inline(item.heading)}</b></div>`);
  }
  for (const p of item.paras) {
    parts.push(`<div class="xq-row xq-gap">${inline(p)}</div>`);
  }
  parts.push(`<div class="xq-srcnote">${inline(item.note)}</div>`);
  parts.push('</div></div>');
  return parts.join('');
}

function questionHtml(q) {
  return (
    `<div class="xq xq--numbered">` +
    `<span class="xq-num">${q.padded}</span>` +
    `<div class="xq-row"><b>${inline(q.stem)}</b></div>` +
    `<div class="xq-marks">[${q.marks} marks]</div>` +
    `</div>`
  );
}

function schemeHtml(sch, grids) {
  if (sch.grid === 'points_4' || sch.grid === 'points_6') {
    return (
      `<div class="xms xms--essay">` +
      `<div class="xms-h">Points-marked (${sch.marks} marks)</div>` +
      `<p class="xms-note">AI-written mark scheme, not an official AQA mark scheme. Credit any valid sociological point not listed.</p>` +
      `<div class="xms-guide">${mdToHtml(sch.lines)}</div>` +
      `</div>`
    );
  }
  const grid = grids[sch.grid];
  if (!grid) fail(`unknown grid: ${sch.grid}`);

  const bodyLines = [...sch.lines];
  let icTitle = 'Indicative content';
  const firstNonEmpty = bodyLines.findIndex((l) => l.trim().length > 0);
  if (firstNonEmpty >= 0) {
    const fm = bodyLines[firstNonEmpty].trim().match(/^\*\*(Indicative content[^*]*?):?\*\*$/);
    if (fm) {
      icTitle = fm[1].replace(/:$/, '').trim();
      bodyLines.splice(firstNonEmpty, 1);
    }
  }

  return (
    `<div class="xms xms--essay">` +
    `<div class="xms-h">${esc(grid.title)}</div>` +
    `<p class="xms-note">Level descriptors written in our own words to match the structure of AQA's published schemes. ` +
    `The indicative content is AI-written, not AQA's. Credit any valid point that is not listed.</p>` +
    `${grid.tableHtml}` +
    `<div class="xms-h xms-ic">${esc(icTitle)}</div>` +
    `<div class="xms-guide">${mdToHtml(bodyLines)}</div>` +
    `</div>`
  );
}

function sectionOf(paper, n) {
  if (paper === 1) return 'Education with Theory and Methods';
  if (paper === 2) return n <= 6 ? 'Families and Households' : 'Beliefs in Society';
  return 'Crime and Deviance with Theory and Methods';
}

function previewText(q) {
  const clean = q.stem.replace(/\*\*/g, '').replace(/\*/g, '').replace(/\s+/g, ' ').trim().replace(/[?.]$/, '');
  return clean.length <= 140 ? clean : clean.slice(0, 137).trimEnd() + '…';
}

function build() {
  const specJson = JSON.parse(readFileSync(SPEC_PATH, 'utf8'));
  const { allIds, leaves } = collectSpecLeaves(specJson);
  const inRouteLeaves = new Set(
    leaves.filter((id) => IN_ROUTE_PREFIXES.some((p) => id.startsWith(`AQA_SOC_${p}`))),
  );
  if (inRouteLeaves.size !== 30) fail(`expected 30 Reach Free spec leaves, found ${inRouteLeaves.size}`);

  const grids = parseGrids(readFileSync(resolve(SRC, 'grids.md'), 'utf8'));
  const records = [];
  const seenIds = new Set();
  const coveredPrimary = new Set();
  let itemCount = 0;

  for (const [qfile, sfile] of FILES) {
    const qpapers = splitPapers(readFileSync(resolve(SRC, qfile), 'utf8'));
    const spapers = splitPapers(readFileSync(resolve(SRC, sfile), 'utf8'));
    if (qpapers.size !== spapers.size) fail(`${qfile}/${sfile}: paper set counts differ`);

    for (const [key, { paper, set, lines }] of qpapers.entries()) {
      const sp = spapers.get(key);
      if (!sp) fail(`${sfile}: missing Paper ${paper}, set ${set}`);
      const schemes = parseSchemes(paper, set, sp.lines);
      const qs = parseQuestions(paper, set, lines);

      for (const q of qs) {
        const qid = `AQA_7192_AI_P${paper}_S${set}_Q${q.padded}`;
        if (seenIds.has(qid)) fail(`duplicate question_id: ${qid}`);
        seenIds.add(qid);

        const sch = schemes.get(q.n);
        if (!sch) fail(`${qid}: missing mark scheme`);
        if (sch.marks !== q.marks) fail(`${qid}: scheme marks ${sch.marks} != question marks ${q.marks}`);

        const allPoints = [q.primary, ...q.crossovers];
        for (const id of allPoints) {
          if (!allIds.has(id)) fail(`${qid}: unknown spec id ${id}`);
          if (OUT_OF_ROUTE_PREFIXES.some((p) => id.startsWith(`AQA_SOC_${p}`))) {
            fail(`${qid}: out-of-route option spec id ${id}`);
          }
        }
        coveredPrimary.add(q.primary);

        const qHtml = questionHtml(q);
        const msHtml = schemeHtml(sch, grids);
        const stemHtml = q.item ? itemHtml(q.item) : null;
        if (stemHtml) itemCount += 1;

        const allHtml = qHtml + msHtml + (stemHtml || '');
        if (/\*\*|`/.test(allHtml)) fail(`${qid}: leaked markdown in HTML`);
        if (/https?:\/\//i.test(allHtml)) fail(`${qid}: leaked URL in HTML`);
        if (/\$/.test(allHtml)) fail(`${qid}: raw $ character in HTML`);
        if (/\(active\)|;\s*active/i.test(allHtml)) fail(`${qid}: template leftover "(active)" in HTML`);
        if ((sch.grid === '20m_essay' || sch.grid === '30m_essay') && q.item) {
          const itemWords = q.item.paras.join(' ').split(/\s+/).filter((t) => t && !/^[\u2013\u2014-]+$/.test(t)).length;
          if (itemWords < 65 || itemWords > 85) fail(`${qid}: essay Item word count ${itemWords}w outside 65-85w`);
        }
        if ((sch.grid === '20m_essay' || sch.grid === '30m_essay') && !/expected to reach a judgement/i.test(msHtml)) {
          fail(`${qid}: essay scheme missing judgement line`);
        }

        const officialCode = q.primary.replace(/^AQA_SOC_/, '');
        records.push({
          question_id: qid,
          source_type: 'ai_spec_question',
          is_sample: false,
          paper_id: null,
          subject_id: 'AQA_ALEVEL_SOC_7192',
          board: 'AQA',
          level: 'A-Level',
          subject: 'Sociology',
          spec_code: '7192',
          qualification_code: '7192',
          is_as: false,
          is_official_sample: false,
          subject_category: 'Humanities / Mixed',
          component: `0${paper}`,
          question_number: String(q.n),
          marks: q.marks,
          estimated_minutes: Math.round(q.marks * 1.5),
          difficulty: q.marks <= 6 ? 'easy' : q.marks === 10 ? 'medium' : 'hard',
          section: sectionOf(paper, q.n),
          official_sections: [officialCode],
          primary_spec_points: [q.primary],
          crossover_spec_points: q.crossovers,
          preview_text: previewText(q),
          include_in_custom_pool: true,
          content: {
            question_html: qHtml,
            question_image_url: null,
            mark_scheme_html: msHtml,
            mark_scheme_image_url: null,
          },
          scheme_scope: 'full_question',
          scheme_question_number: String(q.n),
          context: stemHtml ? { shared_stem_html: stemHtml } : {},
          provenance: {
            review_status: 'ai_generated',
            reviewer_type: 'automated_checks',
            generator: 'AI-written Sociology practice questions',
            practice_set: `Paper ${paper}, set ${set}`,
            checks: 'Fact-checked and checked against the specification and past papers by a separate AI review pass; not reviewed by AQA or a teacher.',
            ai_label: AI_LABEL,
          },
        });
      }
    }
  }

  if (records.length !== EXPECTED_COUNT) fail(`expected ${EXPECTED_COUNT} questions, got ${records.length}`);
  if (itemCount !== EXPECTED_ITEMS) fail(`expected ${EXPECTED_ITEMS} Item questions, got ${itemCount}`);
  const missing = [...inRouteLeaves].filter((id) => !coveredPrimary.has(id));
  if (missing.length) fail(`uncovered Reach Free spec leaves: ${missing.join(', ')}`);

  return { pack_id: PACK_ID, papers: [], questions: records };
}

const pack = build();
const outputText = JSON.stringify(pack, null, 2) + '\n';

if (process.argv.includes('--check')) {
  if (!existsSync(OUT) || readFileSync(OUT, 'utf8') !== outputText) {
    fail('data/packs/sociology-ai/AQA_7192_AI_SPEC.json is out of date; run without --check');
  }
  console.log('ok');
} else {
  mkdirSync(dirname(OUT), { recursive: true });
  writeFileSync(OUT, outputText, 'utf8');
  console.log(`wrote data/packs/sociology-ai/AQA_7192_AI_SPEC.json: ${pack.questions.length} questions`);
}
