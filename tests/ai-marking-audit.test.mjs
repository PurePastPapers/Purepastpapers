import test from 'node:test';
import assert from 'node:assert/strict';
import { auditEvidenceReason } from '../tools/ai-marking-audit.mjs';
import { aiMarkingEvidenceGap, aiMarkingCandidate } from '../js/data/ai-marking-evidence.js';

const source = {
  full_paper_pdf_url: 'https://publisher.example/official-question.pdf',
  full_mark_scheme_pdf_url: 'https://publisher.example/official-scheme.pdf',
};
const question = {
  question_id: 'OCR_J560_2024_JUNE_01_Q01_U01',
  marks: 1,
  source_type: 'real_past_paper',
  scheme_scope: 'part',
  content: {question_image_url: 'q.webp', mark_scheme_image_url: 's.webp'},
  provenance: {
    review_status: 'source_verified',
    question_source_url: source.full_paper_pdf_url + '#page=2',
    scheme_source_url: source.full_mark_scheme_pdf_url + '#page=9',
    question_source_sha256: 'a'.repeat(64),
    scheme_source_sha256: 'b'.repeat(64),
  },
};
const classify = (q, paper = source, route = () => true) => auditEvidenceReason(q, paper, aiMarkingEvidenceGap(q), route);

test('the audit isolates an otherwise routable review flag without granting eligibility', () => {
  assert.equal(classify(question), 'review flag only; source pair declared and matched');
  assert.equal(aiMarkingCandidate(question), false);
  assert.equal(classify(question, source, () => false), 'pack route, crop path or prerequisite incomplete');
  assert.equal(classify(question, {}), 'review flag missing; source pair unconfirmed');
});

test('the audit separates mismatches, missing hashes and an unresolved resource', () => {
  assert.equal(classify(question, {...source, full_mark_scheme_pdf_url: 'https://publisher.example/another.pdf'}),
    'question or scheme provenance conflicts with catalogue');
  assert.equal(classify({...question, provenance: {...question.provenance, scheme_source_sha256: undefined}}),
    'source hashes missing; both paper links recorded');
  assert.equal(classify({...question, context: {official_resources: [{kind: 'data_sheet'}]}}),
    'additional source or scheme resource needed');
});

test('scope gaps and exact holds keep their independent categories', () => {
  assert.equal(classify({...question, part_label: '(a)', scheme_scope: 'full_question'}),
    'part scheme missing or scope unverified');
  assert.equal(classify({...question, part_label: '(a)', scheme_scope: 'full_question',
    provenance: {...question.provenance, context_basis: 'grouped_dependency'}}),
  'grouped dependency with unverified combined rubric');
  assert.equal(classify({...question, question_id: 'AQA_7405_2019_JUNE_02_Q02_3'}), 'specific source defect');
});

test('stimulus notices keep rights restrictions separate from missing media', () => {
  const withNotice = required_stimulus_unavailable => ({...question, context: {required_stimulus_unavailable}});
  assert.equal(classify(withNotice('The public insert removes this extract for copyright restrictions.')),
    'required stimulus redacted or permission unconfirmed');
  assert.equal(classify(withNotice('This question needs the listening recording, which is not public.')),
    'required audio restricted to centres');
  assert.equal(classify(withNotice('The original audio is unavailable here.')), 'required audio unavailable');
  assert.equal(classify(withNotice('The video extract is unavailable here.')), 'required video unavailable');
  assert.equal(classify(withNotice(true)), 'required stimulus unavailable; reason unspecified');
});

test('staged Pearson specimen IDs stay out of marking until reviewed independently', () => {
  const staged = {
    question_id: 'EDX_9MA0_SAMPLE_02_Q16_U03',
    source_type: 'real_past_paper',
    depends_on_question_ids: ['EDX_9MA0_SAMPLE_02_Q16_U02'],
  };
  assert.equal(aiMarkingEvidenceGap(staged), 'learner prerequisite answer unavailable for reviewed follow-through');
  assert.equal(
    aiMarkingEvidenceGap({ ...staged, question_id: 'EDX_9MA0_SAMPLE_02_Q16_U02', depends_on_question_ids: [] }),
    'specimen provider use and rubric pending verification',
  );
  assert.notEqual(
    aiMarkingEvidenceGap({ ...staged, question_id: 'EDX_9MA0_SAMPLE_02_Q16_U01' }),
    'learner prerequisite answer unavailable for reviewed follow-through',
  );
});
