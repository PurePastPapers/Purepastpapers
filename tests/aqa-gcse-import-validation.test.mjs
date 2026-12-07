import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

import { validateImport } from '../tools/aqa-gcse-source-audit/validate-import.mjs';
import { collapseLinked, linkGroups } from '../js/engine/linked-parts.js';

const evidenceBase = new URL('../docs/audits/gcse-aqa-stem/', import.meta.url);
const read = (path) => JSON.parse(readFileSync(new URL(path, evidenceBase), 'utf8'));
const { qualifications } = read('release-holds.json');
const fingerprint = (digit) => digit.repeat(64);

function fixture() {
  return { specs: [], packs: [], documents: [], reviews: [] };
}

function addForm(input, specification, component, { referenceKind = 'formulae_sheet', edition = 'synthetic-1', series = '2025-06', variant = 'standard' } = {}) {
  const subject = `SYNTHETIC_${specification}`;
  if (!input.specs.some((spec) => spec.subject_id === subject)) {
    input.specs.push({ subject_id: subject, sections: [{
      id: `${subject}_SECTION`, topics: [{ id: `${subject}_TOPIC`, points: [{ id: `${subject}_POINT` }] }],
    }] });
  }
  const id = `${subject}_${series}_${component}_${edition}_${variant}`;
  const form = { specification, series, component, edition, variant };
  const referenceId = `${id}_REFERENCE`;
  const makeDocument = (suffix, kind, hash) => ({
    id: `${id}_${suffix}`, kind, page_count: 10, forms: [form], sha256: fingerprint(hash),
    url: `https://resources.example/${encodeURIComponent(id)}/${suffix}.pdf`,
  });
  const prompt = makeDocument('QUESTION', 'question_paper', 'a');
  const scheme = makeDocument('SCHEME', 'mark_scheme', 'b');
  const report = makeDocument('REPORT', 'examiner_report', 'c');
  const resource = referenceKind && makeDocument('REFERENCE', referenceKind, 'd');
  const resourceLink = resource ? [{ kind: referenceKind, label: 'Synthetic resource', url: resource.url }] : [];
  const tier = component.endsWith('F') ? 'Foundation' : component.endsWith('H') ? 'Higher' : undefined;
  const questions = [2, 1, 1].map((marks, index) => ({
    question_id: `${id}_Q${index + 1}`, parent_question_id: `${id}_Q`, question_number: '1',
    part_label: `1.${index + 1}`, subject_id: subject, paper_id: id, qualification_code: specification, tier,
    marks, source_type: 'real_past_paper', difficulty: 'easy', include_in_custom_pool: true,
    primary_spec_points: [`${subject}_POINT`], content: { question_html: '<p>Original synthetic prompt.</p>', mark_scheme_html: '<p>Original synthetic response criteria.</p>' },
    context: { official_resources: resourceLink, shared_stem_html: '<p>Original synthetic context.</p>' },
    provenance: {
      question_source_url: `${prompt.url}#page=3`, question_source_sha256: prompt.sha256, source_regions: [{ page: 3 }],
      scheme_source_url: `${scheme.url}#page=5`, scheme_source_sha256: scheme.sha256, scheme_regions: [{ page: 5 }],
      context_regions: [{ page: 2 }],
    },
  }));
  questions[2].depends_on_question_ids = [questions[0].question_id];
  const paper = {
    paper_id: id, subject_id: subject, board: 'AQA', level: 'GCSE', spec_code: specification, qualification_code: specification,
    paper_code: component, series, tier, paper_type: 'real_past_paper', title: 'Synthetic validation paper',
    duration_minutes: 5, total_marks: 4, question_ids: questions.map((question) => question.question_id),
    full_paper_pdf_url: prompt.url, full_mark_scheme_pdf_url: scheme.url, assessment_resources: resourceLink,
  };
  const review = {
    paper_id: id, form, printed_marks: 4, question_document: prompt.id, scheme_document: scheme.id,
    required_resources: resource ? [{ kind: referenceKind, document: referenceId }] : [],
    units: questions.map((question) => ({
      question_id: question.question_id, label: question.part_label, marks: question.marks, pages: [3],
      scheme: { label: question.part_label, marks: question.marks, pages: [5] },
      context_pages: [2], dependencies: question.depends_on_question_ids,
      report: { document: report.id, pages: [4], scope: 'part', label: question.part_label, url: `${report.url}#page=4` },
    })),
  };
  input.packs.push({ papers: [paper], questions });
  input.documents.push(prompt, scheme, report, ...(resource ? [resource] : []));
  input.reviews.push(review);
  return { paper, review, questions, scheme, report, resource };
}

const issues = (input) => validateImport(input, qualifications).filter(({ level }) => level === 'error');
const fails = (input, message) => assert.ok(issues(input).some(({ message: actual }) => message.test(actual)));

test('public source inventory excludes access-denied links and preserves edition and form attribution', () => {
  const inventory = read('official-resources.json').qualifications;
  const rows = Object.values(inventory).flatMap(({ resources }) => resources);
  assert.ok(rows.every(({ url }) => !new URL(url).pathname.startsWith('/files/aam.')));
  const periodic = rows.filter(({ filename }) => filename.toLowerCase() === 'aqa-8462-8464-8465-ins-pt.pdf');
  assert.equal(periodic.length, 3);
  assert.ok(periodic.every(({ sharedSpecs }) => sharedSpecs.join('/') === '8462/8464/8465'));
  const specimens = inventory['8525'].resources.filter(({ component, series }) => component === '2' && series === 'sample-1');
  for (const edition of ['through-2026', 'from-2027']) {
    assert.deepEqual(specimens.filter(({ assessmentEdition }) => assessmentEdition === edition).map(({ kind }) => kind),
      ['mark_scheme', 'question_paper']);
  }
  const formulae = inventory['8300'].resources.filter(({ kind, series }) => kind === 'formulae_sheet' && ['2026', '2027'].includes(series));
  assert.deepEqual(formulae.map(({ series, applicableTiers }) => [series, applicableTiers]), [
    ['2026', ['Foundation']], ['2026', ['Higher']], ['2027', ['Foundation']], ['2027', ['Higher']],
  ]);
});

test('both tiers keep their source identities and the existing learner grouping counts linked marks once', () => {
  const input = fixture();
  const foundation = addForm(input, '8300', '1F');
  const higher = addForm(input, '8300', '1H');
  for (const { review } of [foundation, higher]) {
    review.units[0].asset_group = 'same-authored-fixture';
    review.units[0].asset_digests = { prompt: fingerprint('1'), scheme: fingerprint('2'), context: fingerprint('3') };
  }
  assert.deepEqual(issues(input), []);
  assert.notEqual(foundation.questions[0].question_id, higher.questions[0].question_id);
  for (const { questions } of [foundation, higher]) {
    const entries = new Map(questions.map((question) => [question.question_id, question]));
    linkGroups(entries);
    const cards = collapseLinked([...entries.values()], entries);
    assert.equal(cards.length, 2);
    assert.equal(cards.reduce((sum, card) => sum + card.marks, 0), 4);
    assert.deepEqual(cards.find(({ part_ids }) => part_ids?.length === 2).part_ids, [questions[0].question_id, questions[2].question_id]);
  }
  higher.review.units[0].asset_digests.context = fingerprint('4');
  fails(input, /Shared scored assets/);
});

test('qualification-tier scheme, printed marks, report scope and ordered dependencies must all match', () => {
  const input = fixture();
  const { questions, review } = addForm(input, '8300', '1F');
  const higher = addForm(input, '8300', '1H');
  review.scheme_document = higher.scheme.id;
  review.units[1].scheme.marks = 2;
  review.units[0].report.scope = 'question';
  questions[2].depends_on_question_ids = [questions[1].question_id, questions[0].question_id];
  questions[0].context.shared_stem_html = '';
  fails(input, /mark_scheme form/);
  fails(input, /printed part and mark cap/);
  fails(input, /Report target/);
  fails(input, /earlier in printed order/);
  fails(input, /diagram pages/);
});

test('science question assets stay in their qualification and a linked held stimulus cannot be scored', () => {
  const input = fixture();
  const separate = addForm(input, '8462', '1F', { referenceKind: 'periodic_table' });
  const trilogy = addForm(input, '8464', 'C/1H', { referenceKind: 'periodic_table' });
  for (const { review } of [separate, trilogy]) {
    review.units[0].asset_group = 'invalid-shared-unit';
    review.units[0].asset_digests = { prompt: fingerprint('1'), scheme: fingerprint('2'), context: fingerprint('3') };
  }
  trilogy.paper.assessment_resources = separate.paper.assessment_resources;
  separate.questions[0].context.required_stimulus_unavailable = 'Synthetic held diagram';
  separate.questions[0].include_in_custom_pool = false;
  separate.paper.coverage_status = 'partial';
  separate.paper.available_marks = 2;
  separate.paper.practice_coverage_note = 'Synthetic held diagram';
  fails(input, /within one specification/);
  fails(input, /absent from the paper resources/);
  fails(input, /Prerequisite answers must match review, be available/);
  separate.questions[2].include_in_custom_pool = false;
  separate.paper.available_marks = 1;
  assert.ok(!issues(input).some(({ id }) => id === separate.paper.paper_id || id === separate.questions[2].question_id));
});

test('shared Computer Science guidance preserves language forms and rejects a cross-edition specimen scheme', () => {
  const input = fixture();
  const csharp = addForm(input, '8525', '1A', { referenceKind: 'reference' });
  const python = addForm(input, '8525', '1B', { referenceKind: 'reference' });
  const visualBasic = addForm(input, '8525', '1C', { referenceKind: 'reference' });
  const original = addForm(input, '8525', '2', { series: 'sample-1', edition: 'through-2026', referenceKind: null });
  const revised = addForm(input, '8525', '2', { series: 'sample-1', edition: 'from-2027', referenceKind: null });
  for (const target of [python, visualBasic]) {
    csharp.scheme.forms.push(target.review.form);
    target.review.scheme_document = csharp.scheme.id;
    target.paper.full_mark_scheme_pdf_url = csharp.scheme.url;
    for (const question of target.questions) question.provenance.scheme_source_url = `${csharp.scheme.url}#page=5`;
  }
  assert.deepEqual(issues(input), []);
  original.review.scheme_document = revised.scheme.id;
  fails(input, /mark_scheme form/);
});

test('an explicitly shared reference can be linked in both science forms without sharing scored documents', () => {
  const input = fixture();
  const separate = addForm(input, '8463', '2H', { referenceKind: 'equations_sheet' });
  const trilogy = addForm(input, '8464', 'P/2H', { referenceKind: 'equations_sheet' });
  const form = trilogy.review.form;
  separate.resource.forms.push(form);
  trilogy.review.required_resources[0].document = separate.resource.id;
  trilogy.paper.assessment_resources = separate.paper.assessment_resources;
  for (const unit of trilogy.questions) unit.context.official_resources = separate.paper.assessment_resources;
  assert.deepEqual(issues(input), []);
  const separateDocument = input.documents.find(({ id }) => id === separate.review.question_document);
  separateDocument.forms.push(form);
  trilogy.review.question_document = separateDocument.id;
  fails(input, /Only explicit common 8525 Paper 1/);
});
