import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFileSync} from 'node:fs';
import {validatePaper} from '../js/data/schema.js';

const read = (path) => JSON.parse(readFileSync(new URL(`../${path}`, import.meta.url), 'utf8'));
const qualifications = read('tools/ocrhum/qualifications.json');
const packIndex = read('data/packs/index.json');
const indexed = new Set((packIndex.packs || packIndex).map((p) => p.file));

for (const [code, config] of Object.entries(qualifications).filter(([, c]) => c.component_codes)) {
  test(`OCR ${code} ${config.subject}: verified archive and scored practice packs`, () => {
    const root = `data/imports/${config.slug}`;
    const archive = read(`${root}/archive-fragment.json`);
    const {packs} = read(`${root}/pack-index-fragment.json`);
    const coverage = read(`${root}/practice-coverage.json`);
    assert.ok(archive.length > 0 && packs.length > 0, 'archive and practice packs exist');
    assert.equal(coverage.papers_built, packs.length);
    assert.deepEqual(read(`data/papers/${config.id}.json`), archive);
    const ids = new Set(archive.map((p) => p.paper_id));
    for (const paper of archive) {
      assert.equal(paper.qualification_code, code);
      assert.deepEqual(validatePaper(paper, {subjectId: config.id, questionsById: new Map()}), []);
    }
    for (const entry of packs) {
      assert.ok(indexed.has(entry.file), `${entry.file} is in the pack index`);
      const pack = read(`data/packs/${entry.file}`);
      const [paper] = pack.papers;
      assert.ok(ids.has(paper.paper_id), `${paper.paper_id} is an archived paper`);
      const questionsById = new Map(pack.questions.map((q) => [q.question_id, q]));
      const issues = validatePaper(paper, {subjectId: config.id, questionsById});
      assert.deepEqual(issues.filter((i) => i.level !== 'info'), [], `${paper.paper_id}`);
      const catalogue = read(`data/${config.slug}-assets/${paper.paper_id}.json`).assets;
      for (const q of pack.questions) {
        assert.ok(q.marks > 0 && q.primary_spec_points.length === 1);
        for (const url of [q.content.question_image_url, q.content.mark_scheme_image_url,
          ...(q.context.figures || []).map((f) => f.image_url)]) {
          assert.ok(catalogue[url.split('/').pop()], `${q.question_id}: ${url}`);
        }
      }
    }
    const spec = read(`data/specs/${config.id}.json`);
    const nodeIds = spec.sections.flatMap((s) => [s.id, ...s.topics.flatMap((t) => [t.id, ...t.points.map((p) => p.id)])]);
    assert.equal(new Set(nodeIds).size, nodeIds.length, 'spec node ids are unique (a shared id makes lineage loop)');
  });
}
