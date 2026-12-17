import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { practicePool } from '../js/ui/student.js';
import { enabledSourceTypes } from '../js/config/phases.js';

// AI practice papers are built from the ExamKI shadow questions by tools/examki/publish/build.py.
// These checks hold for every published pack: always labelled as AI, never mistaken for an
// official paper, every figure present in its catalogue, and nothing left in raw text maths.

const root = new URL('../', import.meta.url);
const read = (path) => JSON.parse(readFileSync(new URL(path, root), 'utf8'));
const entries = read('data/packs/index.json').packs.filter((entry) => entry.file.startsWith('examki-ai/'));
const packs = entries.map((entry) => ({ entry, pack: read(`data/packs/${entry.file}`) }));
const catalogues = new Map();
const catalogue = (paper) => {
  if (!catalogues.has(paper)) {
    const path = `data/examki-assets/${paper}.json`;
    catalogues.set(paper, existsSync(new URL(path, root)) ? read(path) : null);
  }
  return catalogues.get(paper);
};
const text = (htmlString) => htmlString.replace(/<[^>]+>/g, ' ');

test('AI practice packs are listed under their subject', () => {
  assert.ok(packs.length > 0, 'no AI practice packs in data/packs/index.json');
  for (const { entry, pack } of packs) {
    const subjects = new Set([...pack.papers, ...pack.questions].map((record) => record.subject_id));
    assert.deepEqual([...subjects], [entry.subject_id], entry.file);
  }
});

test('AI practice papers are labelled as AI and point at the official paper they mirror', () => {
  for (const { pack } of packs) {
    const ids = new Set(pack.questions.map((question) => question.question_id));
    for (const paper of pack.papers) {
      assert.equal(paper.paper_type, 'ai_past_paper', paper.paper_id);
      assert.match(paper.title, /^AI version [A-Z] · /, paper.paper_id);
      assert.match(paper.paper_id, /_AI_[A-Z]$/);
      assert.ok(paper.shadow_of_paper && paper.shadow_of_title, paper.paper_id);
      assert.equal(paper.provenance?.review_status, 'ai_generated', paper.paper_id);
      assert.equal(paper.full_paper_pdf_url, null, `${paper.paper_id} must not link an official PDF`);
      assert.equal(paper.full_mark_scheme_pdf_url, null, `${paper.paper_id} must not link an official mark scheme`);
      assert.ok(paper.question_ids.length > 0, paper.paper_id);
      for (const id of paper.question_ids) assert.ok(ids.has(id), `${paper.paper_id} lists missing ${id}`);
      const marks = pack.questions.filter((question) => question.paper_id === paper.paper_id).reduce((sum, question) => sum + question.marks, 0);
      assert.equal(paper.total_marks, marks, `${paper.paper_id} total marks`);
    }
  }
});

test('AI practice questions carry their label, mark scheme and figures', () => {
  for (const { pack } of packs) {
    for (const question of pack.questions) {
      const where = question.question_id;
      assert.equal(question.source_type, 'ai_past_paper', where);
      assert.equal(question.provenance?.review_status, 'ai_generated', where);
      assert.ok(question.provenance?.modelled_on, `${where} names the official question it is modelled on`);
      assert.ok(question.content?.question_html?.includes('class="xq'), `${where} question`);
      assert.ok(question.content?.mark_scheme_html?.includes('xms'), `${where} mark scheme`);
      for (const field of ['question_html', 'mark_scheme_html']) {
        assert.doesNotMatch(text(question.content[field]), /[\\^$]/, `${where} ${field} has raw maths markup`);
      }
      // a later part may not repeat an earlier part's answer (the build drops such repeated lines)
      assert.doesNotMatch(text(question.content.question_html), /\(Answer:/, `${where} question shows an answer`);
      const stem = question.context?.shared_stem_html || '';
      const htmlAll = question.content.question_html + stem;
      for (const [, path] of htmlAll.matchAll(/data-math-image="([^"]+)"/g)) {
        const [, paper, name] = path.match(/^assets\/examki\/([^/]+)\/([^/]+)$/) || [];
        assert.ok(paper, `${where} image path ${path}`);
        const asset = catalogue(paper)?.assets?.[name];
        assert.ok(asset, `${where} figure ${path} is not in data/examki-assets/${paper}.json`);
        const digest = createHash('sha256').update(Buffer.from(asset.base64, 'base64')).digest('hex');
        assert.equal(digest, asset.sha256, `${path} checksum`);
      }
    }
  }
});

test('practice pools keep AI questions out unless the student asks for them', () => {
  const official = { question_id: 'REAL_Q1', source_type: 'real_past_paper', include_in_custom_pool: true };
  const ai = { question_id: 'AI_Q1', source_type: 'ai_past_paper', include_in_custom_pool: true, provenance: { review_status: 'ai_generated' } };
  const bundle = { questions: [official, ai] };
  assert.deepEqual(practicePool(bundle).map((question) => question.question_id), ['REAL_Q1']);
  const expected = enabledSourceTypes().includes('ai_past_paper') ? ['REAL_Q1', 'AI_Q1'] : ['REAL_Q1'];
  assert.deepEqual(practicePool(bundle, { includeAi: true }).map((question) => question.question_id), expected);
});
