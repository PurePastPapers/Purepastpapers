import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { validateBundle } from '../js/data/schema.js';
import { sectionsFor } from '../js/engine/examiner-report.js';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../js/engine/paper-choice.js';
import { testEntries, testPool } from '../js/engine/practice-modes.js';
import { createSpecIndex } from '../js/engine/spec-index.js';

const read = (path) => JSON.parse(readFileSync(new URL('../data/' + path, import.meta.url)));
const subject = read('imports/edxdrama/subject.json');
const specIndex = createSpecIndex();
specIndex.add(read(`specs/${subject.subject_id}.json`));
const index = read('imports/edxdrama/pack-index.json');
const inventory = read('imports/edxdrama/inventory.json');
const reportIndex = read('imports/edxdrama/report-index.json');

test('Pearson Drama covers all released written sittings and the distinct official sample', () => {
  assert.equal(index.packs.length, 9);
  const publicRows = inventory.papers.filter(row => row.documents.question_paper.availability === 'verified_public_pdf');
  assert.deepEqual(index.packs.map(entry => read('packs/' + entry.file).papers[0].paper_id), publicRows.map(row => row.paper_id));
  assert.equal(publicRows.filter(row => row.is_official_sample).length, 1);
  assert.equal(inventory.papers.find(row => row.year === 2026).documents.question_paper.availability, 'restricted');
  assert.ok(Object.keys(reportIndex.unavailable).includes('EDX_9DR0_2021_NOVEMBER_03'));
});

for (const entry of index.packs) {
  const pack = read('packs/' + entry.file);
  const [paper] = pack.papers;
  const { paper_id: pid } = paper;
  const { questions } = pack;
  test(`${pid} has 216 legal four-answer routes of 80 marks and 32 independently selectable options`, () => {
    const questionsById = new Map(questions.map(q => [q.question_id, q]));
    const papersById = new Map([[pid, paper]]);
    assert.deepEqual(validateBundle({ subject, papers: [paper], questions, questionsById }, specIndex), []);
    assert.equal(questions.length, 32);
    assert.equal(questionsById.size, questions.length);
    assert.deepEqual([...new Set(questions.map(q => q.question_number))], ['1', '2', '3', '4', '5', '6']);
    const groups = paperChoiceGroups(paper);
    assert.deepEqual(groups.map(group => group.options.length), [2, 6, 18]);
    assert.deepEqual(paper.choice_option_labels.map(labels => new Set(labels).size), [2, 6, 18]);
    for (let a = 0; a < 2; a += 1) {
      for (let b = 0; b < 6; b += 1) {
        for (let c = 0; c < 18; c += 1) {
          const route = paperQuestionSelection(paper, groups, [[a], [b], [c]], questionsById);
          assert.equal(paperSessionQuestionIds(paper, route, questionsById).length, 4);
          const units = route.map(id => questionsById.get(id));
          assert.deepEqual(units.map(q => q.marks), [20, 18, 18, 24]);
          assert.equal(units[1].work.id, units[2].work.id);
          assert.notEqual(units[2].work.id, units[3].work.id);
        }
      }
    }
    const pool = testPool(questions, papersById);
    assert.equal(pool.length, 32);
    for (const unit of questions) {
      assert.deepEqual(testEntries([unit], pool, questionsById).map(q => q.question_id), [unit.question_id]);
      assert.equal(unit.depends_on_question_ids, undefined);
    }
  });

  test(`${pid} has matching official images, set-text references and scheme regions`, () => {
    const { assets } = read(`edxdrama-assets/${pid}.json`);
    const paths = new Set();
    for (const q of questions) {
      for (const ref of [q.content.question_image_url, q.context.stem_image_url, q.context.full_question_image_url].filter(Boolean)) paths.add(ref);
      for (const ref of q.content.mark_scheme_html.matchAll(/data-math-image="([^"]+)"/g)) paths.add(ref[1]);
      assert.ok(q.provenance.scheme_source_url.includes('#page='));
      assert.ok(q.provenance.scheme_regions.length >= 2);
      assert.ok(q.provenance.question_regions.every(({ bbox_points: [x0, y0, x1, y1] }) => x1 > x0 && y1 > y0));
      if (q.section === 'B') assert.match(q.context.official_resources[0].label, /Required source booklet extract/);
      if (q.section === 'C') {
        assert.ok(q.context.stem_image_url.endsWith(`named_${q.work.id}.webp`));
        assert.match(q.provenance.scheme_scope, /selected set text/);
        const citedWorkImages = [...q.content.mark_scheme_html.matchAll(/scheme_\d_([A-Z_]+)_\d+.webp/g)].map(match => match[1]);
        assert.deepEqual([...new Set(citedWorkImages)], [q.work.id]);
      }
    }
    assert.equal(paths.size, Object.keys(assets).length);
    for (const url of paths) {
      const asset = assets[url.split('/').at(-1)];
      assert.ok(asset, url);
      const bytes = Buffer.from(asset.base64, 'base64');
      assert.equal(bytes.subarray(8, 12).toString(), 'WEBP');
      assert.equal(createHash('sha256').update(bytes).digest('hex'), asset.sha256);
    }
  });

  if (reportIndex.papers[pid]) {
    test(`${pid} examiner feedback matches the printed prompt or labelled section`, () => {
      const report = read('reports/' + reportIndex.papers[pid].file);
      assert.equal(report.source_url, paper.examiner_report_url);
      for (const unit of questions) {
        const { scope, matches } = sectionsFor(unit, report);
        assert.ok(['full_question', 'section'].includes(scope), unit.question_id);
        for (const { section } of matches) {
          assert.ok(section.pages.every(page => page > 2 && page <= report.source_pages));
          assert.ok(section.targets.some(target => target.q === unit.question_number || target.section === unit.section));
        }
      }
    });
  }
}
