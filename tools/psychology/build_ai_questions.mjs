#!/usr/bin/env node
/**
 * Build the AQA A-level Psychology (7182, Version 1.4 / June 2027) AI specification questions pack.
 *
 * Inputs (reviewed markdown in tools/psychology/ai/; edit them, not the pack):
 *   grids.md
 *   p1-questions.md, p1-schemes.md
 *   p2ab-questions.md, p2ab-schemes.md
 *   p2c-questions.md, p2c-schemes.md
 *   p3-questions.md, p3-schemes.md
 *
 * Output:
 *   data/packs/psychology-ai/AQA_7182_AI_SPEC.json (source_type ai_spec_question, no paper)
 *
 * Usage: node tools/psychology/build_ai_questions.mjs [--check]
 */
import { mkdirSync, readFileSync, existsSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const SRC = resolve(ROOT, 'tools/psychology/ai');
const OUT = resolve(ROOT, 'data/packs/psychology-ai/AQA_7182_AI_SPEC.json');
const SPEC_PATH = resolve(ROOT, 'data/specs/AQA_ALEVEL_PSYCH_7182.json');

const PACK_ID = 'aqa_7182_ai_spec';
const EXPECTED_COUNT = 112;
const EXPECTED_LEAVES = 84;
const AI_LABEL = 'AI-written practice question. Not an official AQA question.';

const FILES = [
  { prefix: 'P1', component: '01', setLabel: 'Paper 1', qfile: 'p1-questions.md', sfile: 'p1-schemes.md', expected: 28 },
  { prefix: 'P2AB', component: '02', setLabel: 'Paper 2 (Sections A & B)', qfile: 'p2ab-questions.md', sfile: 'p2ab-schemes.md', expected: 20 },
  { prefix: 'P2C', component: '02', setLabel: 'Paper 2 (Section C: Research methods)', qfile: 'p2c-questions.md', sfile: 'p2c-schemes.md', expected: 36 },
  { prefix: 'P3', component: '03', setLabel: 'Paper 3', qfile: 'p3-questions.md', sfile: 'p3-schemes.md', expected: 28 },
];

const OUT_OF_ROUTE_P3 = ['4.3.2', '4.3.3', '4.3.6', '4.3.7', '4.3.8', '4.3.10', '4.3.11'];
const V14_FORBIDDEN =
  /Zimbardo|Stanford Prison|episodic memory|semantic memory|procedural memory|Schaffer'?s stages|interactional synchrony|Psychopathology|biological rhythms|circadian|infradian|ultradian|token econom|Lombroso|atavistic|inadequate superego|thematic analysis|confounding variable|reliability and validity in the diagnosis|top-down|bottom-up|epigenetics/i;

function fail(msg) {
  console.error(`build_ai_questions (psychology): ${msg}`);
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
  let ordered = [];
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
    if (ordered.length) {
      out.push('<ol>' + ordered.map((i) => `<li>${inline(i)}</li>`).join('') + '</ol>');
      ordered = [];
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
      if (para.length || items.length || ordered.length) flush();
      table.push(s);
    } else if (s.startsWith('- ') || s.startsWith('* ')) {
      if (para.length || table.length || ordered.length) flush();
      items.push(s.slice(2).trim());
    } else if (/^\d+\.\s+/.test(s)) {
      if (para.length || table.length || items.length) flush();
      ordered.push(s.replace(/^\d+\.\s+/, '').trim());
    } else if (s.startsWith('#')) {
      flush();
      out.push(`<div class="xms-h">${inline(s.replace(/^#+\s*/, ''))}</div>`);
    } else {
      if (table.length) flush();
      if ((items.length || ordered.length) && !para.length) flush();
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
  const blocks = text.replace(/\r\n/g, '\n').split(/^## Grid:\s*/m).slice(1);
  for (const block of blocks) {
    const lines = block.split('\n');
    const key = lines[0].trim();
    let title = null;
    let type = 'levels';
    const tableLines = [];
    const notes = [];
    for (const raw of lines.slice(1)) {
      const s = raw.trim();
      if (!s) continue;
      if (s.startsWith('Title:')) title = s.slice('Title:'.length).trim();
      else if (s.startsWith('Type:')) type = s.slice('Type:'.length).trim();
      else if (s.startsWith('|')) tableLines.push(s);
      else notes.push(s);
    }
    if (!title) fail(`grid ${key} missing Title:`);
    if (type !== 'points' && !tableLines.length) fail(`grid ${key} missing level table`);
    grids[key] = {
      title,
      type,
      tableHtml: tableLines.length ? mdToHtml(tableLines) : '',
      notesHtml: type === 'levels' && notes.length ? mdToHtml(notes) : '',
    };
  }
  return grids;
}

function parseQuestionFile(filePath, prefix, expectedCount) {
  const rawText = readFileSync(filePath, 'utf8').replace(/\r\n/g, '\n');
  const sepIdx = rawText.indexOf('\n---\n');
  if (sepIdx < 0) fail(`${filePath}: missing --- separator`);
  const body = rawText.slice(sepIdx + 5);
  const lines = body.split('\n');

  const questions = [];
  let section = null;
  let i = 0;

  while (i < lines.length) {
    const s = lines[i].trim();
    if (s.startsWith('## Section ')) {
      section = s.replace(/^##\s*/, '').trim();
      i += 1;
      continue;
    }
    const m = s.match(/^## Q(\d+) \[(\d+) marks\]$/);
    if (!m) {
      i += 1;
      continue;
    }
    const n = Number(m[1]);
    const padded = m[1].padStart(2, '0');
    const marks = Number(m[2]);
    const ctx = `${prefix} Q${padded}`;
    const block = [];
    i += 1;
    while (i < lines.length && !/^## (?:Q\d+ |Section )/.test(lines[i].trim()) && lines[i].trim() !== '---') {
      block.push(lines[i]);
      i += 1;
    }

    let j = 0;
    while (j < block.length && !block[j].trim()) j += 1;
    const specLine = (block[j] || '').trim();
    const sm = specLine.match(/^\*Spec:\s*(AQA_PSYCH_[\w.]+)(?:\s*\(crossover\s+([^)]+)\))?\*$/);
    if (!sm) fail(`${ctx}: bad spec line: ${specLine}`);
    const primary = sm[1];
    const crossovers = sm[2] ? sm[2].split(',').map((x) => x.trim()).filter(Boolean) : [];
    const contentLines = block.slice(j + 1);

    // Verify trailing **[N marks]** on last non-empty line
    let lastIdx = contentLines.length - 1;
    while (lastIdx >= 0 && !contentLines[lastIdx].trim()) lastIdx -= 1;
    if (lastIdx < 0) fail(`${ctx}: empty question body`);
    const mm = contentLines[lastIdx].trim().match(/^(.*?)\s*\*\*\[(\d+) marks\]\*\*$/);
    if (!mm) fail(`${ctx}: last line missing **[N marks]**: ${contentLines[lastIdx].slice(0, 80)}`);
    if (Number(mm[2]) !== marks) fail(`${ctx}: heading marks ${marks} != body marks ${mm[2]}`);
    contentLines[lastIdx] = mm[1].trim();

    questions.push({
      n,
      padded,
      marks,
      section: section || 'Psychology',
      primary,
      crossovers,
      lines: contentLines,
    });
  }

  if (questions.length !== expectedCount) fail(`${prefix}: expected ${expectedCount} questions, got ${questions.length}`);
  return questions;
}

function parseSchemeFile(filePath) {
  const rawText = readFileSync(filePath, 'utf8').replace(/\r\n/g, '\n');
  const sepIdx = rawText.indexOf('\n---\n');
  if (sepIdx < 0) fail(`${filePath}: missing --- separator`);
  const lines = rawText.slice(sepIdx + 5).split('\n');

  const schemes = new Map();
  let cur = null;
  for (const raw of lines) {
    const s = raw.trim();
    const m = s.match(/^## Q(\d+) \[(\d+) marks\] \| grid:\s*([a-z0-9_]+)(?:\s*\|\s*(.+))?$/);
    if (m) {
      cur = {
        n: Number(m[1]),
        marks: Number(m[2]),
        grid: m[3],
        ao: m[4] ? m[4].trim() : '',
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

function questionHtml(q) {
  // Parse lines into blocks: para, bullet, table
  const blocks = [];
  let para = [];
  let table = [];

  function flushPara() {
    if (para.length) {
      blocks.push({ type: 'para', text: para.join(' ') });
      para = [];
    }
  }
  function flushTable() {
    if (table.length) {
      blocks.push({ type: 'table', rows: table });
      table = [];
    }
  }

  for (const raw of q.lines) {
    const s = raw.trim();
    if (!s) {
      flushPara();
      flushTable();
    } else if (s.startsWith('|')) {
      flushPara();
      table.push(s);
    } else if (s.startsWith('- ')) {
      flushPara();
      flushTable();
      blocks.push({ type: 'bullet', text: s.slice(2).trim() });
    } else {
      flushTable();
      para.push(s);
    }
  }
  flushPara();
  flushTable();

  const out = [`<div class="xq xq--numbered"><span class="xq-num">${q.padded}</span>`];
  blocks.forEach((b, idx) => {
    const gap = idx === 0 ? '' : ' xq-gap';
    const isLast = idx === blocks.length - 1;
    if (b.type === 'para') {
      const inner = isLast ? `<b>${inline(b.text)}</b>` : inline(b.text);
      out.push(`<div class="xq-row${gap}">${inner}</div>`);
    } else if (b.type === 'bullet') {
      const prevBullet = idx > 0 && blocks[idx - 1].type === 'bullet';
      out.push(`<div class="xq-row${prevBullet ? '' : gap} xq-bullet"><span class="xq-bul">•</span>${inline(b.text)}</div>`);
    } else if (b.type === 'table') {
      const rows = b.rows.filter((r) => !/^\|\s*[:-]+/.test(r));
      const cells = (r) => r.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map((c) => c.trim());
      const [head, ...body] = rows;
      out.push(
        '<div class="xq-tablewrap"><table class="xq-table"><thead><tr>' +
          cells(head).map((c) => `<th>${inline(c)}</th>`).join('') +
          '</tr></thead><tbody>' +
          body.map((r) => '<tr>' + cells(r).map((c) => `<td>${inline(c)}</td>`).join('') + '</tr>').join('') +
          '</tbody></table></div>',
      );
    }
  });
  out.push(`<div class="xq-marks">[${q.marks} marks]</div></div>`);
  return out.join('');
}

function schemeHtml(sch, grids) {
  const grid = grids[sch.grid];
  if (!grid) fail(`unknown grid ${sch.grid} (must exist as ## Grid: ${sch.grid} in grids.md)`);
  if (grid.type === 'points') {
    const heading = sch.ao ? `${grid.title} — ${sch.ao}` : grid.title;
    return (
      `<div class="xms xms--essay">` +
      `<div class="xms-h">${esc(heading)}</div>` +
      `<p class="xms-note">AI-written mark scheme, not an official AQA mark scheme. Credit any valid psychological point not listed.</p>` +
      `<div class="xms-guide">${mdToHtml(sch.lines)}</div>` +
      `</div>`
    );
  }
  return (
    `<div class="xms xms--essay">` +
    `<div class="xms-h">${esc(grid.title)}</div>` +
    `<p class="xms-note">Level descriptors written in our own words to match the structure of AQA's published schemes. ` +
    `The indicative content is AI-written, not AQA's. Credit any valid point that is not listed.</p>` +
    `${grid.tableHtml}` +
    `${grid.notesHtml}` +
    `<div class="xms-h xms-ic">Indicative content</div>` +
    `<div class="xms-guide">${mdToHtml(sch.lines)}</div>` +
    `</div>`
  );
}

function previewText(q) {
  const nonEmpty = q.lines.map((l) => l.trim()).filter((l) => l && !l.startsWith('|') && !l.startsWith('- '));
  const raw = nonEmpty.length ? nonEmpty[nonEmpty.length - 1] : q.lines.join(' ');
  const clean = raw.replace(/\*\*/g, '').replace(/\*/g, '').replace(/\s+/g, ' ').trim().replace(/[?.]$/, '');
  return clean.length <= 140 ? clean : clean.slice(0, 137).trimEnd() + '…';
}

function build() {
  const specJson = JSON.parse(readFileSync(SPEC_PATH, 'utf8'));
  const { allIds, leaves } = collectSpecLeaves(specJson);
  const inRouteLeaves = new Set(
    leaves.filter((id) => !OUT_OF_ROUTE_P3.some((p) => id.startsWith(`AQA_PSYCH_${p}`))),
  );
  if (inRouteLeaves.size !== EXPECTED_LEAVES) {
    fail(`expected ${EXPECTED_LEAVES} Reach Free spec leaves, found ${inRouteLeaves.size}`);
  }

  const grids = parseGrids(readFileSync(resolve(SRC, 'grids.md'), 'utf8'));
  const records = [];
  const seenIds = new Set();
  const coveredPrimary = new Set();

  for (const cfg of FILES) {
    const qs = parseQuestionFile(resolve(SRC, cfg.qfile), cfg.prefix, cfg.expected);
    const schemes = parseSchemeFile(resolve(SRC, cfg.sfile));

    for (const q of qs) {
      const qid = `AQA_7182_AI_${cfg.prefix}_Q${q.padded}`;
      if (seenIds.has(qid)) fail(`duplicate question_id: ${qid}`);
      seenIds.add(qid);

      const sch = schemes.get(q.n);
      if (!sch) fail(`${qid}: missing mark scheme`);
      if (sch.marks !== q.marks) fail(`${qid}: scheme marks ${sch.marks} != question marks ${q.marks}`);
      if (!grids[sch.grid]) fail(`${qid}: grid ${sch.grid} missing from grids.md`);

      const allPoints = [q.primary, ...q.crossovers];
      for (const id of allPoints) {
        if (!allIds.has(id)) fail(`${qid}: unknown spec id ${id}`);
        if (OUT_OF_ROUTE_P3.some((p) => id.startsWith(`AQA_PSYCH_${p}`))) {
          fail(`${qid}: out-of-route Paper 3 option id ${id}`);
        }
      }
      coveredPrimary.add(q.primary);

      const qHtml = questionHtml(q);
      const msHtml = schemeHtml(sch, grids);
      const allHtml = qHtml + msHtml;

      if (/\*\*|`/.test(allHtml)) fail(`${qid}: leaked markdown in HTML`);
      if (/https?:\/\//i.test(allHtml)) fail(`${qid}: leaked URL in HTML`);
      if (/\$/.test(allHtml)) fail(`${qid}: raw $ in HTML`);
      const badV14 = allHtml.match(V14_FORBIDDEN);
      if (badV14) fail(`${qid}: Version 1.4 forbidden content matched: ${badV14[0]}`);
      if (!msHtml.includes('class="xms-note"')) fail(`${qid}: missing .xms-note AI disclaimer`);
      if (sch.grid === '6m_ao2' && !/No explicit application to the scenario:.*maximum 1 mark/i.test(msHtml)) {
        fail(`${qid}: 6m_ao2 scheme missing "No explicit application to the scenario: maximum 1 mark" cap`);
      }
      if (q.marks === 4 && /Distinguish between/i.test(qHtml) && !/Descriptions with no explicit difference:.*maximum 1 mark/i.test(msHtml)) {
        fail(`${qid}: 4m Distinguish scheme missing "Descriptions with no explicit difference: maximum 1 mark" cap`);
      }

      const officialCode = q.primary.replace(/^AQA_PSYCH_/, '');
      records.push({
        question_id: qid,
        source_type: 'ai_spec_question',
        is_sample: false,
        paper_id: null,
        subject_id: 'AQA_ALEVEL_PSYCH_7182',
        board: 'AQA',
        level: 'A-Level',
        subject: 'Psychology',
        spec_code: '7182',
        qualification_code: '7182',
        is_as: false,
        is_official_sample: false,
        subject_category: 'Humanities / Mixed',
        component: cfg.component,
        question_number: String(q.n),
        marks: q.marks,
        estimated_minutes: Math.round(q.marks * 1.25),
        difficulty: q.marks <= 4 ? 'easy' : q.marks <= 8 ? 'medium' : 'hard',
        section: q.section,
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
        context: {},
        provenance: {
          review_status: 'ai_generated',
          reviewer_type: 'automated_checks',
          generator: 'AI-written Psychology practice questions (Version 1.4)',
          practice_set: cfg.setLabel,
          checks: 'Fact-checked and checked against the Version 1.4 specification and past papers by a separate AI review pass; not reviewed by AQA or a teacher.',
          ai_label: AI_LABEL,
        },
      });
    }
  }

  if (records.length !== EXPECTED_COUNT) fail(`expected ${EXPECTED_COUNT} questions, got ${records.length}`);
  const missing = [...inRouteLeaves].filter((id) => !coveredPrimary.has(id));
  if (missing.length) fail(`uncovered Reach Free spec leaves: ${missing.join(', ')}`);

  return { pack_id: PACK_ID, papers: [], questions: records };
}

const pack = build();
const outputText = JSON.stringify(pack, null, 2) + '\n';

if (process.argv.includes('--check')) {
  if (!existsSync(OUT) || readFileSync(OUT, 'utf8') !== outputText) {
    fail('data/packs/psychology-ai/AQA_7182_AI_SPEC.json is out of date; run without --check');
  }
  console.log('ok');
} else {
  mkdirSync(dirname(OUT), { recursive: true });
  writeFileSync(OUT, outputText, 'utf8');
  console.log(`wrote data/packs/psychology-ai/AQA_7182_AI_SPEC.json: ${pack.questions.length} questions`);
}
