import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import test from 'node:test';
import { LEGACY_SPEC_IDS } from '../js/config/spec-id-migrations.js';
import { isCompletePaper } from '../js/engine/analytics.js';
import { expandLinkedIds, linkGroups, runnerItems } from '../js/engine/linked-parts.js';
import { filterQuestionCards } from '../js/engine/filter-engine.js';
import { createSpecIndex } from '../js/engine/spec-index.js';
import { paperPracticeEntries, paperSessionQuestionIds } from '../js/engine/paper-choice.js';
import { testEntries, testPool } from '../js/engine/practice-modes.js';

const bytes = path => readFileSync(new URL(`../${path}`, import.meta.url));
const json = path => JSON.parse(bytes(path));
const SUBJECTS = {
  OCR_L3_BUS_CTEC: { slug: 'ctecbus', prefix: 'OCR_L3BUS', units: { U1: 90, U2: 60 }, papers: 18, questions: 427 },
  OCR_L3_SPORT_CTEC: { slug: 'ctecsport', prefix: 'OCR_L3SPORT', units: { U1: 70, U3: 60 }, papers: 18, questions: 400 },
};
const index = json('data/packs/index.json').packs;
const inventory = json('data/imports/ctec/inventory.json');

for (const [subjectId, meta] of Object.entries(SUBJECTS)) {
  const entries = index.filter(entry => entry.subject_id === subjectId);
  const packs = entries.map(entry => json(`data/packs/${entry.file}`));
  const papers = packs.flatMap(pack => pack.papers);
  const parts = packs.flatMap(pack => pack.questions);
  const papersById = new Map(papers.map(paper => [paper.paper_id, paper]));
  const questionsById = new Map(parts.map(part => [part.question_id, part]));
  linkGroups(questionsById, papersById);
  const spec = json(`data/specs/${subjectId}.json`);
  const subject = json('data/subjects.json').find(record => record.subject_id === subjectId);

  test(`${subjectId}: every public series Jan 2021-Jun 2025 is indexed once and reconciles to the cover`, () => {
    assert.equal(subject.has_catalogue, true);
    assert.equal(entries.length, meta.papers);
    assert.equal(new Set(entries.map(entry => entry.file)).size, meta.papers);
    assert.deepEqual(json(`data/questions/${subjectId}.json`), []);
    assert.deepEqual(json(`data/papers/${subjectId}.json`), []);
    for (const pack of packs) {
      const [paper] = pack.papers;
      assert.equal(paper.total_marks, meta.units[paper.paper_code]);
      const excluded = (paper.excluded_questions || []).reduce((sum, row) => sum + row.marks, 0);
      assert.equal(pack.questions.reduce((sum, part) => sum + part.marks, 0) + excluded, paper.total_marks);
      assert.equal(paper.available_marks, paper.total_marks - excluded);
      assert.equal(isCompletePaper(paper), !excluded);
      // A paper with parts withheld by OCR is practised by question, not as a timed paper.
      const held = pack.questions.filter(part => part.context.required_stimulus_unavailable);
      // Business Unit 1 Section B (pre-release) is held out, so that paper is sat from its PDF.
      if (!excluded && !held.length) assert.deepEqual(paperSessionQuestionIds(paper, paper.question_ids, questionsById), paper.question_ids);
      if (held.length) assert.deepEqual(paperSessionQuestionIds(paper, paper.question_ids, questionsById), []);
      assert.equal(testPool(pack.questions, papersById).length, pack.questions.length - held.length);
      assert.match(paper.title, /^(January|June) 20\d\d · Unit \d: /);
      assert.match(paper.full_paper_pdf_url, /^https:\/\/www\.ocr\.org\.uk\/Images\//);
      const source = inventory.papers.find(row => row.paper_id === paper.paper_id);
      assert.equal(paper.full_paper_pdf_url, source.documents.question_paper.url);
    }
    assert.equal(parts.length, meta.questions);
    assert.equal(questionsById.size, meta.questions);
  });

  test(`${subjectId}: parts are model-reviewed, tagged to the unit's learning outcomes and have their own crops`, () => {
    const leaves = new Set(spec.point_order);
    for (const part of parts) {
      assert.equal(part.provenance.reviewer_type, 'model');
      assert.equal(part.provenance.review_status, 'model_reviewed');
      assert(part.primary_spec_points.length >= 1);
      assert(part.primary_spec_points.every(point => leaves.has(point) && point.startsWith(`${meta.prefix}_${part.component}_LO`)));
      assert(part.crossover_spec_points.every(point => leaves.has(point) && !part.primary_spec_points.includes(point)));
      assert.match(part.content.question_image_url, new RegExp(`^assets/${meta.slug}/${part.paper_id}/Q\\d\\d[a-z_]*\\.webp$`));
      assert.match(part.content.mark_scheme_image_url, /_scheme\.webp$/);
      assert(['part', 'parent_part'].includes(part.scheme_scope));
    }
    for (const [id, targets] of Object.entries(spec.legacy_ids || {})) {
      assert.deepEqual(LEGACY_SPEC_IDS[id], targets);
      assert(targets.every(point => leaves.has(point)));
    }
  });

  test(`${subjectId}: every crop is in its paper's catalogue with a matching checksum`, () => {
    for (const pack of packs) {
      const [paper] = pack.papers;
      const catalogue = json(`data/${meta.slug}-assets/${paper.paper_id}.json`).assets;
      const urls = pack.questions.flatMap(part => [part.content.question_image_url, part.content.mark_scheme_image_url,
        ...(part.context.intros || []).map(item => item.image_url), ...(part.context.figures || []).map(item => item.image_url)]);
      for (const url of new Set(urls)) {
        const asset = catalogue[url.split('/').pop()];
        assert(asset, url);
        const data = Buffer.from(asset.base64, 'base64');
        assert(data.length > 200, url);
        assert.equal(createHash('sha256').update(data).digest('hex'), asset.sha256);
      }
    }
  });
}

test('Business context: Unit 1 scenario and research brief, Unit 2 passages; no Unit 3', () => {
  const pack = id => json(`data/packs/ctecbus/${id}.json`);
  const unit = (id, label) => pack(id).questions.find(part => part.question_number + (part.part_label || '') === label);
  const scenario = unit('OCR_CTECBUS_2022_JUNE_U1', '31');
  assert.deepEqual(scenario.context.intros.map(item => item.label), ['Business scenario: Bunton Bears']);
  assert.match(unit('OCR_CTECBUS_2022_JUNE_U1', '28').context.figures[0].label, /organisation chart/);
  assert.match(unit('OCR_CTECBUS_2022_JUNE_U1', '22').context.figures[0].label, /research brief/);
  assert.equal(unit('OCR_CTECBUS_2022_JUNE_U1', '5').context.intros, undefined);
  // OCR's public June 2025 insert is the June 2024 brief, so it is not attached.
  assert.equal(unit('OCR_CTECBUS_2025_JUNE_U1', '22').context.figures, undefined);
  assert.deepEqual(unit('OCR_CTECBUS_2022_JUNE_U2', '3').context.intros.map(item => item.label), ['Text 3']);
  assert(!index.some(entry => /OCR_CTECBUS_\d{4}_\w+_U3/.test(entry.file)), 'Business Unit 3 is not sat at the school');
});

test('Business Unit 1 Section B (built on the yearly pre-release) is out of Practice and paper lists', () => {
  const entries = index.filter(entry => /^ctecbus\//.test(entry.file));
  let held = 0;
  for (const entry of entries) {
    const pack = json(`data/packs/${entry.file}`);
    const [paper] = pack.papers;
    for (const part of pack.questions) {
      const sectionB = paper.paper_code === 'U1' && ['21', '22', '23', '24', '25'].includes(part.question_number);
      assert.equal(Boolean(part.context.required_stimulus_unavailable), sectionB, part.question_id);
      if (sectionB) {
        held += 1;
        assert.match(part.context.required_stimulus_unavailable, /pre-release/);
        assert.match(part.context.intros[0].label, /Section B/);
      }
    }
    const papersById = new Map([[paper.paper_id, paper]]);
    const questionsById = new Map(pack.questions.map(part => [part.question_id, part]));
    const listed = paperPracticeEntries(pack.questions, questionsById).flatMap(entry => entry.parts || [entry]);
    assert(listed.every(part => !part.context.required_stimulus_unavailable));
    assert(testPool(pack.questions, papersById).every(part => !part.context.required_stimulus_unavailable));
  }
  assert.equal(held, 45);
});

test('Sport: a figure printed under a part stays in that part, not in the next question', () => {
  const pack = json('data/packs/ctecsport/OCR_CTECSPORT_2023_JUNE_U3.json');
  const part = label => pack.questions.find(item => item.question_number + (item.part_label || '') === label);
  assert.deepEqual(part('3(a)').context.intros.map(item => item.label), ['Question 3']);
  assert(!part('3(a)').context.intros[0].image_url.endsWith('_P.webp'));
  assert(part('2(d)').provenance.source_regions[0].bbox[3] > 0.68);
  assert.equal(json('data/packs/ctecsport/OCR_CTECSPORT_2024_JUNE_U1.json').questions
    .find(item => item.question_number === '21').provenance.scheme_fallback !== undefined, true);
});

test('local source crops stay out of git', () => {
  const ignore = String(bytes('.gitignore'));
  assert.match(ignore, /^assets\/ctecbus\/$/m);
  assert.match(ignore, /^assets\/ctecsport\/$/m);
  assert(existsSync(new URL('../tools/ctec/build.py', import.meta.url)));
});


test('Sport: genuine answer prerequisites stay together in Practice, Build a Test and paper sitting', () => {
  const expected = new Map([
    ['OCR_CTECSPORT_2021_JANUARY_U1_Q20_b', 'OCR_CTECSPORT_2021_JANUARY_U1_Q20_a'],
    ['OCR_CTECSPORT_2022_JANUARY_U1_Q20_b', 'OCR_CTECSPORT_2022_JANUARY_U1_Q20_a'],
    ['OCR_CTECSPORT_2024_JUNE_U3_Q01_d_ii', 'OCR_CTECSPORT_2024_JUNE_U3_Q01_d_i'],
  ]);
  const sport = index.filter(entry => entry.subject_id === 'OCR_L3_SPORT_CTEC')
    .map(entry => json(`data/packs/${entry.file}`));
  const parts = sport.flatMap(pack => pack.questions);
  assert.deepEqual(new Map(parts.filter(part => part.depends_on_question_ids?.length)
    .map(part => [part.question_id, part.depends_on_question_ids])), new Map([...expected]
    .map(([following, earlier]) => [following, [earlier]])));
  const papersById = new Map(sport.flatMap(pack => pack.papers).map(paper => [paper.paper_id, paper]));
  const questionsById = new Map(parts.map(part => [part.question_id, part]));
  const specIndex = createSpecIndex();
  specIndex.add(json('data/specs/OCR_L3_SPORT_CTEC.json'));
  linkGroups(questionsById, papersById);
  const pool = testPool([...questionsById.values()], papersById);
  for (const [following, earlier] of expected) {
    const prerequisite = questionsById.get(earlier);
    const dependent = questionsById.get(following);
    const ids = [earlier, following];
    const marks = prerequisite.marks + dependent.marks;
    assert.deepEqual(expandLinkedIds([following, earlier], questionsById), ids);
    const picked = filterQuestionCards([dependent], {learnedOnly: false}, {
      specIndex, papersById,
    }, questionsById);
    assert.deepEqual(picked.matches.map(entry => entry.part_ids), [ids]);
    assert.equal(picked.matches[0].marks, marks);
    const test = testEntries([dependent], pool, questionsById);
    assert.deepEqual(test.map(entry => entry.part_ids), [ids]);
    assert.equal(test[0].marks, marks);
    assert.deepEqual(testEntries([dependent], pool.filter(part => part.question_id !== earlier), questionsById), []);
    const paper = papersById.get(dependent.paper_id);
    const timed = paperSessionQuestionIds(paper, paper.question_ids, questionsById);
    assert.deepEqual(timed, paper.question_ids);
    assert.deepEqual(runnerItems(timed.map(id => questionsById.get(id)))
      .find(item => item.questions.some(part => part.question_id === following)).questions
      .map(part => part.question_id), ids);
  }
});

test('Sport: printed context does not force pupils to answer an unrelated preceding question', () => {
  const practice = json('data/packs/ctecsport/OCR_CTECSPORT_2023_JUNE_U1.json').questions;
  const earlier = practice.find(part => part.scheme_question_number === '12(a)');
  const following = practice.find(part => part.scheme_question_number === '12(b)');
  const questionsById = new Map(practice.map(part => [part.question_id, part]));
  linkGroups(questionsById);
  assert.deepEqual(expandLinkedIds([following.question_id], questionsById), [following.question_id]);
  for (const given of ['articular cartilage', 'ligaments', 'synovial membrane']) {
    assert(following.context.shared_stem_html.toLowerCase().includes(given));
    assert(earlier.preview_text.toLowerCase().includes(given));
  }
});

test('Sport: January 2022 Q20(a) includes the full printed energy continuum', () => {
  const id = 'OCR_CTECSPORT_2022_JANUARY_U1';
  const part = json(`data/packs/ctecsport/${id}.json`).questions.find(question => question.scheme_question_number === '20(a)');
  assert.equal(part.provenance.source_regions.length, 1);
  const [source] = part.provenance.source_regions;
  assert.equal(source.page, 11);
  assert(source.bbox[1] < 0.32 && source.bbox[3] > 0.53, 'includes the diagram between the text blocks');
});
