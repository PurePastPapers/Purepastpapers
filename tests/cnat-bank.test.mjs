import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import test from 'node:test';
import { GRADE_SCHEMES } from '../js/config/app.config.js';
import { isCompletePaper } from '../js/engine/analytics.js';
import { linkGroups } from '../js/engine/linked-parts.js';
import { paperSessionQuestionIds } from '../js/engine/paper-choice.js';
import { testPool } from '../js/engine/practice-modes.js';

const bytes = path => readFileSync(new URL(`../${path}`, import.meta.url));
const json = path => JSON.parse(bytes(path));
const SUBJECTS = {
  OCR_GCSE_SPORT_J829: { slug: 'cnatsportst', prefix: 'OCR_CNSPST_TA', unit: 'R184', papers: 5, questions: 133 },
  OCR_GCSE_SPORT_J828: { slug: 'cnatsportsci', prefix: 'OCR_CNSPSC_TA', unit: 'R180', papers: 5, questions: 124 },
};
const index = json('data/packs/index.json').packs;
const inventory = json('data/imports/cnat/inventory.json');

for (const [subjectId, meta] of Object.entries(SUBJECTS)) {
  const entries = index.filter(entry => entry.subject_id === subjectId);
  const packs = entries.map(entry => json(`data/packs/${entry.file}`));
  const papers = packs.flatMap(pack => pack.papers);
  const parts = packs.flatMap(pack => pack.questions);
  const papersById = new Map(papers.map(paper => [paper.paper_id, paper]));
  const questionsById = new Map(parts.map(part => [part.question_id, part]));
  linkGroups(questionsById, papersById);
  const spec = json(`data/specs/${subjectId}.json`);
  const leaves = new Set(spec.sections.flatMap(section => section.topics.flatMap(topic => topic.points.map(point => point.id))));
  const subject = json('data/subjects.json').find(record => record.subject_id === subjectId);

  test(`${subjectId}: the sample and every public series Jan 2024-Jun 2025 is indexed once and reconciles to 70 marks`, () => {
    assert.equal(subject.has_catalogue, true);
    assert.equal(subject.grade_scheme, 'cnat');
    assert.equal(entries.length, meta.papers);
    assert.equal(new Set(entries.map(entry => entry.file)).size, meta.papers);
    assert.deepEqual(json(`data/questions/${subjectId}.json`), []);
    assert.deepEqual(json(`data/papers/${subjectId}.json`), []);
    assert.equal(papers.filter(paper => paper.is_official_sample).length, 1);
    for (const pack of packs) {
      const [paper] = pack.papers;
      assert.equal(paper.paper_code, meta.unit);
      assert.equal(paper.total_marks, 70);
      assert.equal(paper.duration_minutes, 75);
      assert.equal(pack.questions.reduce((sum, part) => sum + part.marks, 0), 70);
      assert(isCompletePaper(paper));
      assert.deepEqual(paperSessionQuestionIds(paper, paper.question_ids, questionsById), paper.question_ids);
      assert.equal(testPool(pack.questions, papersById).length, pack.questions.length);
      assert.match(paper.title, new RegExp(`^((January|June) 20\\d\\d|Official sample) · ${meta.unit}: `));
      const source = inventory.papers.find(row => row.paper_id === paper.paper_id);
      assert.equal(paper.full_paper_pdf_url, source.documents.question_paper.url);
      assert.match(paper.full_paper_pdf_url, /^https:\/\/www\.ocr\.org\.uk\/Images\//);
    }
    assert.equal(parts.length, meta.questions);
    assert.equal(questionsById.size, meta.questions);
  });

  test(`${subjectId}: parts are model-reviewed, tagged to the unit's topic areas and have their own crops`, () => {
    for (const part of parts) {
      assert.equal(part.provenance.reviewer_type, 'model');
      assert.equal(part.provenance.review_status, 'model_reviewed');
      assert(part.primary_spec_points.length >= 1);
      assert(part.primary_spec_points.every(point => leaves.has(point) && point.startsWith(meta.prefix)));
      assert(part.crossover_spec_points.every(point => leaves.has(point) && !part.primary_spec_points.includes(point)));
      assert.match(part.content.question_image_url, new RegExp(`^assets/${meta.slug}/${part.paper_id}/Q\\d\\d[a-z_]*\\.webp$`));
      assert.match(part.content.mark_scheme_image_url, /_scheme\.webp$/);
      assert.equal(part.scheme_scope, 'part');
    }
    const tagged = new Set(parts.flatMap(part => part.primary_spec_points));
    assert.deepEqual([...leaves].filter(leaf => !tagged.has(leaf)), []);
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

test('the legacy R051 paper on OCR\'s January 2024 page is not used', () => {
  assert(inventory.papers.every(paper => ['R184', 'R180'].includes(paper.unit)));
  assert(inventory.not_used.some(line => /R051/.test(line)));
});

test('Cambridge National grade scheme is registered', () => {
  assert.equal(GRADE_SCHEMES.cnat.bands[0][0], 'L2 D*');
});

test('local source crops stay out of git', () => {
  const ignore = String(bytes('.gitignore'));
  assert.match(ignore, /^assets\/cnatsportst\/$/m);
  assert.match(ignore, /^assets\/cnatsportsci\/$/m);
  assert(existsSync(new URL('../tools/cnat/build.py', import.meta.url)));
});
