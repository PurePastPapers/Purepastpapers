import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { validateBundle } from '../../js/data/schema.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';
import { linkGroups } from '../../js/engine/linked-parts.js';
import { aiMarkingEvidenceGap } from '../../js/data/ai-marking-evidence.js';
import { resolvePackQuestion } from '../../supabase/functions/ai-marking/official.ts';

const read = file => JSON.parse(readFileSync(new URL('../../data/'+file,import.meta.url)));
const source = 'imports/aqa-applied-scored/';
const { subjects,packs,reports } = read(source+'registry-fragment.json');
const inventory = read(source+'sources.json');
const index = createSpecIndex();
let units = 0, marks = 0, imageCount = 0;
const evidenceChecks = [];
const exemplar = new Set(['AQA_8132_2025_JUNE_01_Q01_8','AQA_8582_2025_JUNE_01_Q07','AQA_8585_2025_JUNE_W_Q01_2']);

for (const subject of subjects) {
  const sid = subject.subject_id;
  index.add(read('specs/'+sid+'.json'));
  const papers = read('papers/'+sid+'.json');
  const all = new Map();
  for (const entry of packs.filter(pack => pack.subject_id===sid)) {
    const pack = read('packs/'+entry.file);
    const [paper] = pack.papers;
    const pid = paper.paper_id;
    const row = inventory[subject.spec_code].papers.find(p => p.paper_id===pid);
    const [slug,file] = entry.file.split('/');
    const assets = read(slug+'-assets/'+file).assets;
    assert.equal(paper.question_source_sha256,row.documents.question_paper.sha256);
    assert.equal(paper.scheme_source_sha256,row.documents.mark_scheme.sha256);
    assert.equal(paper.full_paper_pdf_url,row.documents.question_paper.url);
    assert.equal(paper.full_mark_scheme_pdf_url,row.documents.mark_scheme.url);
    assert.deepEqual(paper.question_ids,pack.questions.map(q=>q.question_id));
    assert.equal(paper.total_marks,pack.questions.reduce((sum,q) => sum+q.marks,0));
    for (const a of Object.values(assets)) {
      const raw = Buffer.from(a.base64,'base64');
      assert.equal(raw.subarray(8,12).toString(),'WEBP');
      assert.equal(createHash('sha256').update(raw).digest('hex'),a.sha256);
      imageCount++;
    }
    const seen = new Set();
    for (const q of pack.questions) {
      assert.equal(q.paper_id,pid);
      assert.equal(q.subject_id,sid);
      assert.deepEqual(q.provenance.printed_tariffs,[q.marks]);
      assert(q.depends_on_question_ids.every(id=>seen.has(id)),q.question_id);
      for (const path of [q.content.question_image_url,q.content.mark_scheme_image_url,q.context.stem_image_url].filter(Boolean)) {
        assert(assets[path.split('/').at(-1)],path);
      }
      assert.equal(aiMarkingEvidenceGap(q),'source review, provenance or tariff incomplete');
      if (exemplar.has(q.question_id)) {
        const testQuestion = {...q,provenance:{...q.provenance,review_status:'model_reviewed'}};
        const resolved = resolvePackQuestion(testQuestion,[testQuestion],slug,subject.category_group==='humanities');
        assert(resolved,q.question_id);
        assert.equal(resolved.maxMarks,q.marks);
        assert.equal(resolved.references.length,2);
        assert(resolved.references.every(ref=>assets[ref.name]),q.question_id);
        evidenceChecks.push(q.question_id);
      }
      all.set(q.question_id,q);
      seen.add(q.question_id);
      units++; marks+=q.marks;
    }
    if (reports[pid]) {
      const r = read(source+'reports/'+reports[pid].file);
      assert.equal(r.source_sha256,row.documents.examiner_report.sha256);
      assert(r.sections.every(s=>!s.paras.length && s.pages.every(p=>p<=r.source_pages)));
    }
  }
  const issues = validateBundle({subject,papers,questions:[...all.values()],questionsById:all},index);
  assert.deepEqual(issues.filter(issue=>issue.level==='error'),[]);
  linkGroups(all);
  for (const q of all.values()) {
    if (q.linked_group) assert(q.linked_group.question_ids.every(id=>all.get(id)?.paper_id===q.paper_id));
  }
}
assert.deepEqual(new Set(evidenceChecks),exemplar);
console.log(`${packs.length} candidate papers, ${units} scored parts, ${marks} marks, ${imageCount} source assets. Three exact AI evidence fixtures resolved offline. Live AI remains held for source review.`);
