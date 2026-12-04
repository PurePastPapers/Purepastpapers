import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { validateBundle } from '../../js/data/schema.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';
import { linkGroups } from '../../js/engine/linked-parts.js';
import { aiMarkingEvidenceGap } from '../../js/data/ai-marking-evidence.js';
import { loadOfficialImages, resolvePackQuestion } from '../../supabase/functions/ai-marking/official.ts';

const read = file => JSON.parse(readFileSync(new URL('../../data/'+file,import.meta.url)));
const source = 'imports/aqa-applied-scored/';
const { subjects,packs,reports } = read(source+'registry-fragment.json');
const inventory = read(source+'sources.json');
const coverage = read(source+'coverage.json');
const index = createSpecIndex();
let units = 0, marks = 0, imageCount = 0;
const evidenceChecks = [];
const evidenceBySpec = {};
const itemEPages = {
  AQA_8132_2022_JUNE_01:18,AQA_8132_2022_JUNE_02:20,
  AQA_8132_2023_JUNE_01:20,AQA_8132_2023_JUNE_02:21,
  AQA_8132_2024_JUNE_01:20,AQA_8132_2024_JUNE_02:21,
  AQA_8132_2025_JUNE_01:20,AQA_8132_2025_JUNE_02:21,
};
const inspectedRows = {
  AQA_8132_2022_JUNE_01:{part:'02.2',field:'context_regions',page:7,top:.08,bottom:.19},
  AQA_8132_2022_JUNE_02:{part:'01.11',field:'context_regions',page:5,top:.27,bottom:.50},
  AQA_8585_2022_JUNE_W:{part:'04.5',field:'source_regions',page:21,top:.08,bottom:.74},
  AQA_8585_2025_JUNE_W:{part:'02.1',field:'source_regions',page:8,top:.19,bottom:.84},
};
const exemplar = new Set(['AQA_8132_2025_JUNE_01_Q01_8','AQA_8582_2025_JUNE_01_Q07','AQA_8585_2025_JUNE_W_Q01_2']);

for (const subject of subjects) {
  const sid = subject.subject_id;
  const evidence = { bundleVerified: 0, additionalResourceHold: 0, linked: 0 };
  evidenceBySpec[subject.spec_code] = evidence;
  index.add(read('specs/'+sid+'.json'));
  const papers = read('papers/'+sid+'.json');
  const all = new Map();
  for (const entry of packs.filter(pack => pack.subject_id===sid)) {
    const pack = read('packs/'+entry.file);
    const [paper] = pack.papers;
    const pid = paper.paper_id;
    const row = inventory[subject.spec_code].papers.find(p => p.paper_id===pid);
    const [slug,file] = entry.file.split('/');
    const assetFile = slug+'-assets/'+file;
    const assets = read(assetFile).assets;
    const localFetch = async url => {
      assert.equal(url,'https://purepastpapers.com/data/'+assetFile);
      return new Response(readFileSync(new URL('../../data/'+assetFile,import.meta.url)));
    };
    const simulatedReview = pack.questions.map(q=>({...q,provenance:{...q.provenance,review_status:'model_reviewed'}}));
    const simulatedById = new Map(simulatedReview.map(q=>[q.question_id,q]));
    assert.equal(paper.question_source_sha256,row.documents.question_paper.sha256);
    assert.equal(paper.scheme_source_sha256,row.documents.mark_scheme.sha256);
    assert.equal(paper.full_paper_pdf_url,row.documents.question_paper.url);
    assert.equal(paper.full_mark_scheme_pdf_url,row.documents.mark_scheme.url);
    assert.deepEqual(paper.question_ids,pack.questions.map(q=>q.question_id));
    if (itemEPages[pid]) {
      const lastQuestion = pack.questions.at(-1);
      const item = lastQuestion.provenance.case_regions.E;
      assert.equal(item[0].page,itemEPages[pid]);
      assert(lastQuestion.context.official_resources.some(r=>r.label==='Official case study Item E (PDF)'
        && r.url===paper.full_paper_pdf_url+'#page='+itemEPages[pid]));
      for (const q of pack.questions.slice(0,-1)) {
        assert(!q.provenance.case_regions.E);
        for (const region of q.provenance.source_regions) {
          assert(item.every(i=>i.page!==region.page || region.bbox[3]<=i.bbox[1] || region.bbox[1]>=i.bbox[3]));
        }
      }
    }
    if (inspectedRows[pid]) {
      const {part,field,page,top,bottom} = inspectedRows[pid];
      const q = pack.questions.find(q=>q.scheme_question_number===part);
      assert(q.provenance[field].some(r=>r.page===page && r.bbox[1]<=top && r.bbox[3]>=bottom),q.question_id);
    }
    const ledger = coverage[subject.spec_code].rows.find(p => p.paper_id===pid);
    const activeMarks = pack.questions.reduce((sum,q) => sum+q.marks,0);
    const heldMarks = ledger.excluded_questions.reduce((sum,q) => sum+q.marks,0);
    assert.equal(ledger.marks,activeMarks);
    assert.equal(ledger.units,pack.questions.length);
    assert.equal(paper.total_marks,activeMarks+heldMarks);
    if (heldMarks) {
      assert.equal(paper.coverage_status,'partial');
      assert.equal(paper.available_marks,activeMarks);
      assert(ledger.excluded_questions.every(held=>!pack.questions.some(q=>q.scheme_question_number===held.label)));
    }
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
      const inspected = simulatedById.get(q.question_id);
      const gap = aiMarkingEvidenceGap(inspected);
      const resolved = resolvePackQuestion(inspected,simulatedReview,slug,subject.category_group==='humanities');
      if (gap) {
        assert.equal(gap,'additional source or scheme resource needed');
        assert.equal(subject.spec_code,'8132');
        assert(q.context.official_resources.some(resource=>resource.kind==='source_booklet'));
        assert.equal(resolved,null);
        evidence.additionalResourceHold++;
      } else {
        assert(resolved,q.question_id);
        assert.equal(resolved.maxMarks,q.marks);
        const names = resolved.references.map(ref=>ref.name);
        assert.equal(new Set(names).size,names.length);
        assert.equal(names.at(-2),q.content.question_image_url.split('/').at(-1));
        assert.equal(names.at(-1),q.content.mark_scheme_image_url.split('/').at(-1));
        if (q.context.stem_image_url) assert(names.slice(0,-2).includes(q.context.stem_image_url.split('/').at(-1)));
        if (q.depends_on_question_ids.length) {
          for (const id of q.depends_on_question_ids) {
            assert(names.slice(0,-2).includes(simulatedById.get(id).content.question_image_url.split('/').at(-1)));
          }
          evidence.linked++;
        }
        // Pin the inspected bytes locally and exercise the server's digest and size checks.
        for (const ref of resolved.references) {
          assert(assets[ref.name],q.question_id);
          ref.sha256 = assets[ref.name].sha256;
        }
        const images = await loadOfficialImages(resolved,localFetch);
        assert.equal(images?.length,names.length,q.question_id);
        evidence.bundleVerified++;
        if (exemplar.has(q.question_id)) {
          assert.equal(names.length,2);
          evidenceChecks.push(q.question_id);
        }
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
console.log(`${packs.length} candidate papers, ${units} scored parts, ${marks} marks, ${imageCount} source assets. All records stayed outside live AI eligibility.`);
console.log('Offline resolver after simulated review '+JSON.stringify(evidenceBySpec));
