import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { validatePaper } from '../js/data/schema.js';

const read = path => JSON.parse(readFileSync(new URL(`../${path}`, import.meta.url), 'utf8'));
const qualifications = read('tools/ocrhum/qualifications.json');

for (const [code, config] of Object.entries(qualifications).filter(([, c]) => !c.component_codes)) {
  test(`OCR ${code} archive retains official qualification and sample identity`, () => {
    const root = `data/imports/${config.slug}`;
    const subject = read(`${root}/subject.json`);
    const inventory = read(`${root}/inventory.json`);
    const archive = read(`${root}/archive-fragment.json`);
    assert.equal(subject.subject_id, config.id);
    assert.equal(inventory.qualification, code);
    assert.equal(archive.length, config.first_exam === 2029 ? 3 : 18);
    assert.equal(new Set(archive.map(paper => paper.paper_id)).size, archive.length);
    assert.equal(archive.filter(paper => paper.is_official_sample).length, 3);

    for (const paper of archive) {
      const source = inventory.papers.find(row => row.paper_id === paper.paper_id);
      assert.deepEqual(validatePaper(paper, { subjectId: config.id, questionsById: new Map() }), []);
      assert.equal(paper.qualification_code, code);
      assert.equal(paper.spec_code, code);
      assert.equal(paper.resources_only, true);
      assert.equal(paper.is_sample, false);
      assert.deepEqual(paper.question_ids, []);
      assert.equal(paper.total_marks, source.max_marks);
      const question = source.documents.question_paper;
      const scheme = source.documents.mark_scheme;
      for (const doc of [question, scheme]) {
        assert.equal(doc.availability, 'verified_public_pdf');
        assert.match(doc.sha256, /^[a-f0-9]{64}$/);
        assert.match(doc.url, /^https:\/\/www\.ocr\.org\.uk\/Images\//);
        assert.ok(doc.pages >= doc.cover_page);
      }
      if (paper.is_official_sample) {
        assert.equal(paper.year, null);
        assert.equal(paper.examiner_report_url, undefined);
        assert.ok(question.cover_page < scheme.cover_page);
        assert.equal(paper.full_paper_pdf_url, `${question.url}#page=${question.cover_page}`);
        assert.equal(paper.full_mark_scheme_pdf_url, `${scheme.url}#page=${scheme.cover_page}`);
      }
    }
  });
}
