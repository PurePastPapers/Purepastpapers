// Examiner reports: matching report sections to questions and parts
// (js/engine/examiner-report.js), and the shape of any extracted report files
// (tools/reports/extract.py, docs/EXAMINER-REPORTS.md).
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { groupSections, normPart, pageLink, sectionsFor, unitParts } from '../js/engine/examiner-report.js';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const section = (id, ...targets) => ({ id, heading: id, targets: targets.map(([q, part = '']) => ({ q, part })), pages: [3], paras: [{ k: 'p', t: id }], figures: [] });
const unit = (question_number, part_label, original_parts) => ({ question_id: `Q${question_number}${part_label || ''}`, question_number, part_label, provenance: original_parts ? { original_parts } : {} });

test('part labels normalise like the extractor', () => {
  assert.equal(normPart('(a) (ii)'), '(a)(ii)');
  assert.equal(normPart('aii'), '(a)(ii)');
  assert.equal(normPart('a(ii)'), '(a)(ii)');
  assert.equal(normPart('(ii)'), '(ii)');
  assert.equal(normPart('ii'), '(ii)');
  assert.equal(normPart('17 (b)(ii)(1)'), '(b)(ii)(1)');
  assert.equal(normPart(''), '');
  assert.deepEqual(unitParts(unit('4', '(b)(i)–(ii)')), ['(b)(i)', '(b)(ii)']);
  assert.deepEqual(unitParts(unit('4', '(a)–(b)', ['(a)', '(b)'])), ['(a)', '(b)']);
  assert.deepEqual(unitParts(unit('4', null, [''])), []);
  assert.deepEqual(unitParts(unit('4', '(d)(iii) + (d)(iii)')), ['(d)(iii)']);
});

test('OCR numbered subparts only show the matching examiner comments', () => {
  const feedback = { sections: [
    section('first', ['17', '(b)(ii)(1)']),
    section('second', ['17', '(b)(ii)(2)']),
  ] };
  const question = unit('17', '(b)(ii)(1)', ['17(b)(ii)(1)']);
  assert.deepEqual(sectionsFor(question, feedback).matches.map(({ section }) => section.id), ['first']);
});

const report = {
  sections: [
    section('Q1', ['1']),
    section('Q2a', ['2', '(a)']),
    section('Q2bi', ['2', '(b)(i)']),
    section('Q2bii', ['2', '(b)(ii)']),
    section('Q3', ['3']),
    section('Q3b', ['3', '(b)']),
    section('Q4and5', ['4'], ['5']),
    section('Q6c', ['6', '(c)']),
    section('Q10', ['10']),
  ],
};
const ids = (result) => result.matches.map((match) => `${match.section.id}:${match.relation}`);

test('a part gets its own comments, sub-parts included', () => {
  assert.deepEqual(ids(sectionsFor(unit('2', '(a)'), report)), ['Q2a:own']);
  assert.deepEqual(ids(sectionsFor(unit('2', '(b)'), report)), ['Q2bi:own', 'Q2bii:own']);
  assert.equal(sectionsFor(unit('2', '(b)'), report).scope, 'part');
});

test('whole-question comments come first and the scope says what was found', () => {
  assert.deepEqual(ids(sectionsFor(unit('3', '(b)'), report)), ['Q3:whole', 'Q3b:own']);
  const a = sectionsFor(unit('3', '(a)'), report);
  assert.deepEqual(ids(a), ['Q3:whole']);
  assert.equal(a.scope, 'full_question');
});

test('a sub-part falls back to its parent part', () => {
  const result = sectionsFor(unit('6', '(c)(ii)'), report);
  assert.deepEqual(ids(result), ['Q6c:parent']);
  assert.equal(result.scope, 'parent_part');
});

test('a whole question owns all its comments; shared headings reach both questions', () => {
  assert.deepEqual(ids(sectionsFor(unit('2', null, ['']), report)), ['Q2a:own', 'Q2bi:own', 'Q2bii:own']);
  assert.deepEqual(ids(sectionsFor(unit('5', null), report)), ['Q4and5:whole']);
  assert.deepEqual(ids(sectionsFor(unit('01', null), report)), ['Q1:whole']); // "01" is question 1
  assert.deepEqual(ids(sectionsFor(unit('1', null), report)), ['Q1:whole']); // not Q10
});

test('no comment and no report are told apart', () => {
  assert.equal(sectionsFor(unit('7', '(a)'), report).scope, 'none');
  assert.equal(sectionsFor(unit('7', '(a)'), null).scope, 'none');
});

test('linked parts show whole-question comments once and say where a shared one is', () => {
  const parts = [unit('3', '(a)'), unit('3', '(b)')];
  const { whole, perPart } = groupSections(parts, report);
  assert.deepEqual(whole.map((s) => s.id), ['Q3']);
  assert.deepEqual(perPart.get(parts[1].question_id).matches.map((m) => m.section.id), ['Q3b']);
  const shared = { sections: [section('Q8b', ['8', '(b)'])] };
  const subs = [unit('8', '(b)(i)'), unit('8', '(b)(ii)')];
  const grouped = groupSections(subs, shared);
  assert.equal(grouped.perPart.get(subs[0].question_id).matches[0].firstShownWith, null);
  assert.equal(grouped.perPart.get(subs[1].question_id).matches[0].firstShownWith, subs[0].question_id);
});

test('literal decimals match only the right subpart, including zero padded labels', () => {
  const geography = { sections: [
    section('01.1', ['01', '01.1']),
    section('01.2', ['1', '1.2']),
    section('01.10', ['1', '1.10']),
    section('invalid', ['1', '4.']),
  ] };
  assert.deepEqual(ids(sectionsFor(unit('1', '1.1', ['1.1']), geography)), ['01.1:own']);
  assert.deepEqual(ids(sectionsFor(unit('1', '01.10'), geography)), ['01.10:own']);
  assert.deepEqual(unitParts(unit('3', '(a)(i)', ['3(a)(i)'])), ['(a)(i)']);
});

test('an unreadable part label does not pick up comments on a different part', () => {
  const split = { sections: [section('Q3', ['3']), section('Q3b', ['3', '(b)'])] };
  assert.deepEqual(ids(sectionsFor(unit('3', 'part 3?'), split)), ['Q3:whole']);
  assert.deepEqual(ids(sectionsFor(unit('3', '', ['unknown label']), split)), ['Q3:whole']);
  assert.deepEqual(ids(sectionsFor(unit('3', '', ['']), split)), ['Q3:whole', 'Q3b:own']);
});

test('a printed number on a report target must agree with its parent question', () => {
  const split = { sections: [
    section('right', ['3', '03(b)']),
    section('wrong prefix', ['3', '4(b)']),
    section('wrong decimal', ['3', '4.2']),
  ] };
  assert.deepEqual(ids(sectionsFor(unit('3', '(b)'), split)), ['right:own']);
  assert.deepEqual(ids(sectionsFor(unit('3'), split)), ['right:own']);
});

test('composite printed question IDs keep their explicitly targeted subparts', () => {
  const tasks = { sections: [
    section('same option', ['1.1–1.5', '1.2']),
    section('different option', ['2.1–2.5', '2.2']),
  ] };
  assert.deepEqual(ids(sectionsFor(unit('1.1–1.5', '1.2'), tasks)), ['same option:own']);
});

test('section, option, route and paper constrain matches independently', () => {
  const data = { paper_id: 'P1', sections: [
    { ...section('rightScope'), targets: [{ section: 'A', option: '2H.2', route: 'fieldwork' }] },
    { ...section('rightQuestion'), targets: [{ q: '2', section: 'A', option: '2H.2' }] },
    { ...section('wrongSection'), targets: [{ q: '2', section: 'B' }] },
    { ...section('wrongOption'), targets: [{ q: '2', option: '2H.1' }] },
    { ...section('wrongRoute'), targets: [{ section: 'A', route: 'coasts' }] },
    { ...section('invalidSection'), targets: [{ section: 'invalid' }] },
  ] };
  const question = { ...unit('2'), paper_id: 'P1', section: 'Section A – Fieldwork', option: '2H.2', route: 'fieldwork' };
  assert.deepEqual(ids(sectionsFor(question, data)), ['rightScope:section', 'rightQuestion:whole']);
  assert.equal(sectionsFor({ ...question, question_number: '1' }, data).scope, 'section');
  assert.equal(sectionsFor({ ...question, paper_id: 'P2' }, data).scope, 'none');
  assert.equal(sectionsFor({ ...question, section: 'Section C' }, data).scope, 'none');
});

test('page links only go to https PDFs', () => {
  assert.equal(pageLink('https://x.test/r.pdf', 7), 'https://x.test/r.pdf#page=7');
  assert.equal(pageLink('javascript:alert(1)', 2), null);
});

// Every A-level Maths, Physics and Biology unit has a part list the matcher can read, so a
// report that comments on it reaches it.
test('every Maths, Physics and Biology unit has readable parts', () => {
  for (const slug of ['maths', 'physics', 'biology']) {
    for (const file of readdirSync(path.join(root, 'data/packs', slug))) {
      const pack = JSON.parse(readFileSync(path.join(root, 'data/packs', slug, file), 'utf8'));
      for (const question of pack.questions) {
        const parts = unitParts(question);
        for (const part of parts) assert.match(part, /^(\([a-z]+\))+$/, `${question.question_id}: ${part}`);
        if (question.part_label) assert.ok(parts.length, `${question.question_id} has a label but no parts`);
        // A report that comments on each of the unit's parts reaches it as its own.
        const own = { sections: parts.map((part, index) => section(`s${index}`, [question.question_number, part])) };
        if (parts.length) assert.equal(sectionsFor(question, own).scope, 'part', question.question_id);
      }
    }
  }
});

test('extracted report files are well formed and indexed', () => {
  const dir = path.join(root, 'data/reports');
  if (!existsSync(dir)) return;
  const index = JSON.parse(readFileSync(path.join(dir, 'index.json'), 'utf8'));
  assert.equal(index.format, 'examiner-report-index-v1');
  const files = readdirSync(dir, { withFileTypes: true }).filter((entry) => entry.isDirectory())
    .flatMap((entry) => readdirSync(path.join(dir, entry.name)).filter((name) => name.endsWith('.json')).map((name) => `${entry.name}/${name}`));
  assert.equal(Object.keys(index.papers).length, files.length, 'index.json lists every report file');
  const printedLabel = /^\d+(?:\.\d+|(?:\([a-z]+\))+)?(?:–\d+(?:\.\d+|(?:\([a-z]+\))+)?)*$/;
  const historyPaper2 = /^EDX_4HI1_\d{4}_[A-Z]+_(?:02R?|2[AB]R?)$/;
  const historyPaper2Question = /^(?:A[1-5]|B[1-8])$/;
  for (const file of files) {
    const data = JSON.parse(readFileSync(path.join(dir, file), 'utf8'));
    assert.equal(data.format, 'examiner-report-text-v1', file);
    const indexed = index.papers[data.paper_id];
    assert.equal(indexed?.file, file);
    assert.equal(indexed.sections, data.sections.length, file);
    if (indexed.source_url) assert.equal(indexed.source_url, data.source_url, file);
    assert.equal(indexed.source_kind, data.source_kind, file);
    assert.ok(!index.unavailable?.[data.paper_id], file);
    const sources = new Map();
    for (const source of [data, ...(data.sources || [])]) {
      assert.match(source.source_url, /^https:\/\//, file);
      assert.match(source.source_sha256, /^[0-9a-f]{64}$/, file);
      assert.ok(Number.isInteger(source.source_pages) && source.source_pages > 0, file);
      assert.ok(!sources.has(source.source_url), file);
      sources.set(source.source_url, source.source_pages);
    }
    assert.ok(Array.isArray(data.sections));
    const validQuestion = (label) => printedLabel.test(label)
      || (historyPaper2.test(data.paper_id) && historyPaper2Question.test(label));
    for (const entry of data.sections) {
      assert.ok(entry.targets.length && entry.targets.every((target) =>
        (target.q ? validQuestion(target.q) : /^[A-Z]$/.test(target.section)) &&
        (!target.part || normPart(target.part))), `${file} ${entry.heading}`);
      const lastPage = sources.get(entry.source_url || data.source_url);
      assert.ok(lastPage, `${file} ${entry.heading} has a declared source`);
      assert.ok(entry.pages.length && entry.pages.every((page) => Number.isInteger(page) && page >= 1 && page <= lastPage), `${file} ${entry.heading}`);
      assert.ok(entry.paras.every((para) => ['p', 'li', 'h', 'ex', 'tip'].includes(para.k) && typeof para.t === 'string'));
      if (data.coverage_status === 'page_only') assert.ok(!entry.paras.length && !entry.img?.length, `${file} contains a reproduced excerpt`);
    }
  }
});
