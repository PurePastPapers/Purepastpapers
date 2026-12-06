import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';

const root = new URL('../', import.meta.url);
const json = (path) => JSON.parse(readFileSync(new URL(path, root), 'utf8'));
const configs = readdirSync(new URL('tools/ocralevel/', root)).filter((name) => name.endsWith('.json'))
  .map((name) => json(`tools/ocralevel/${name}`));
const subjects = new Map(json('data/subjects.json').map((subject) => [subject.subject_id, subject]));
const index = json('data/packs/index.json').packs;

test('OCR A-level banks built by tools/ocralevel are registered with practice questions', () => {
  assert.ok(configs.length >= 10);
  for (const config of configs) {
    const subject = subjects.get(config.subject_id);
    assert.ok(subject, config.subject_id);
    assert.equal(subject.board, 'OCR');
    assert.equal(subject.spec_code, config.qualification_code);
    const packs = index.filter((entry) => entry.file.startsWith(`${config.slug}/`));
    assert.ok(packs.length >= 5, `${config.subject_id} has question packs`);
    assert.ok(packs.every((entry) => entry.subject_id === config.subject_id));
  }
});

test('each OCR A-level pack reconciles printed marks, crops and topic tags', () => {
  for (const config of configs) {
    const spec = json(`data/specs/${config.subject_id}.json`);
    // The spec tree UI reads topic.points; an empty list makes the topic itself selectable.
    assert.ok(spec.sections.every((section) => section.topics.every((topic) => Array.isArray(topic.points))), config.subject_id);
    const topics = new Set(spec.sections.flatMap((section) => section.topics.map((topic) => topic.id)));
    for (const entry of index.filter((item) => item.file.startsWith(`${config.slug}/`))) {
      const pack = json(`data/packs/${entry.file}`);
      const [paper] = pack.papers;
      const marks = pack.questions.reduce((sum, question) => sum + question.marks, 0);
      assert.equal(marks, paper.total_marks, paper.paper_id);
      assert.deepEqual(paper.question_ids, pack.questions.map((question) => question.question_id));
      const assets = json(`data/${config.slug}-assets/${paper.paper_id}.json`).assets;
      for (const question of pack.questions) {
        for (const url of [question.content.question_image_url, question.content.mark_scheme_image_url]) {
          assert.ok(assets[url.split('/').pop()], `${question.question_id} ${url}`);
        }
        assert.ok(question.primary_spec_points.length === 1 && topics.has(question.primary_spec_points[0]), question.question_id);
        assert.ok(question.crossover_spec_points.every((id) => topics.has(id)), question.question_id);
      }
    }
  }
});
