import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';
import {assessmentResourceLinks,practiceFormulaeLinks,practiceReferencePanel} from '../js/ui/assessment-resources.js';
import {prepareTestPdf} from '../js/engine/test-pdf-content.js';
import {paperReferenceSheets} from '../js/engine/question-resources.js';

const read = file => JSON.parse(readFileSync(new URL('../' + file,import.meta.url)));
const pages = new Map();
for (const {file,enabled} of read('data/packs/index.json').packs) {
  if (enabled === false) continue;
  const name = file.split('/').at(-1).slice(0,-5);
  pages.set(name,file);
}
const load = id => read('data/packs/' + pages.get(id)).papers[0];

test('Every bound booklet reaches its own paper and practice once and stays off the marking menu', () => {
  const {documents,embedded} = read('tools/boards/common/reference-sheets.json');
  const ids = new Set();
  function verify(id,kind,label,url,page) {
    assert.ok(!ids.has(id),id);
    ids.add(id);
    const p = load(id);
    assert.equal(p.paper_id,id);
    const expected = page ? url + '#page=' + page : url;
    const sheet = paperReferenceSheets(p).find(r => r.url === expected);
    assert.ok(sheet?.kind === kind && sheet.label.startsWith(label),id);
    for (const links of [assessmentResourceLinks(p),practiceFormulaeLinks([p,p])]) {
      assert.equal(String(links).split('href="' + expected + '"').length,2,id);
    }
    assert.doesNotMatch(String(assessmentResourceLinks(p,{review:true})),/data-sheet|formulae-sheet/);
  }
  for (const entry of documents) for (const id of entry.papers) verify(id,entry.kind,entry.label,entry.url,entry.page);
  for (const [id,[kind,label,sha,page,filename]] of Object.entries(embedded)) {
    const p = load(id);
    const url = p.full_paper_pdf_url.split('#')[0];
    assert.ok(url.endsWith('/' + filename) && /^[a-f0-9]{64}$/.test(sha),id);
    assert.deepEqual(paperReferenceSheets({...p,full_paper_pdf_url:url+'.changed'}),[]);
    verify(id,kind,label,url,page);
  }
});

test('Official exam references follow the paper, tier and AS or A level through Practice and PDF export', async () => {
  for (const [id,link] of [
    ['OCR_H432_2025_JUNE_01',/667281-data-booklet/], ['OCR_H433_2025_JUNE_01',/667286-data-booklet/],
    ['EDX_9CH0_2025_JUNE_01',/chemistry-data-booklet-9ch0/], ['EDX_9ST0_2025_JUNE_01',/Statistical-formulae-and-tables/],
    ['EDX_9MA0_2025_JUNE_01',/mathematics-formulae-book\.pdf/],
    ['EDX_9PH0_2025_JUNE_01',/a-level-physics-data/], ['EDX_8PH0_2025_JUNE_01',/8PH0\.pdf/],
    ['OCR_J560_2025_JUNE_01',/723900-foundation/], ['OCR_J560_2025_JUNE_04',/723901-higher/],
    ['OCR_6993_2022_JUNE_01',/638455-formulae/], ['AQA_7357_2024_JUNE_01',/AQA-AS-A-MATHS-FORMULAE/],
    ['AQA_7367_2024_JUNE_01',/AQA-AS-A-FMATHS-FORMULAE/],
    ['EDX_1PH0_2025_JUNE_1F',/#page=37$/], ['EDX_1SC0_2025_JUNE_1PF',/#page=25$/],
    ['EDX_1CH0_2025_JUNE_1F',/#page=34$/], ['EDX_4MA1_2022_JANUARY_2HR',/#page=2$/],
  ]) {
    const paper = load(id);
    const urls = markup => [...String(markup).matchAll(/href="([^"]+)"/g)].map(r=>r[1]).filter(url=>link.test(url));
    const found = urls(assessmentResourceLinks(paper));
    assert.equal(found.length,1,id);
    assert.deepEqual(urls(practiceFormulaeLinks([paper,paper])),found,id);
    assert.deepEqual(urls(assessmentResourceLinks(paper,{review:true})),[],id);
    const parts = ['a','b'].map(id => ({id,reference:id,maxMarks:1}));
    const items = new Map(parts.map(({id})=>[id,{paper,question:{paper_id:paper.paper_id,
      question_id:id,question_number:id,content:{question_html:'<p>Prompt</p>'}}}]));
    const out = await prepareTestPdf({version:1,groups:[{number:1,reference:'test',parts}]},items);
    assert.equal(out.canExportQuestions,true,id);
    assert.deepEqual(out.question.groups[0].blocks.filter(b=>b.type==='link' && link.test(b.url)).map(b=>b.url),found,id);
  }
});

test('Keep an earlier paper’s own data sheet and leave pre-aid sittings unchanged', () => {
  const paper = load('OCR_H432_2018_JUNE_01');
  assert.ok(String(practiceFormulaeLinks([paper])).includes(paper.data_sheet_url));
  assert.doesNotMatch(String(practiceFormulaeLinks([paper])),/667281/);
  for (const id of ['OCR_J560_2019_JUNE_01','EDX_1MA1_2019_JUNE_1F','EDX_1SC0_2025_JUNE_1BF']) {
    assert.equal(practiceFormulaeLinks([load(id)]),'',id);
  }
  assert.match(String(practiceFormulaeLinks([load('EDX_1MA1_2023_JUNE_1H')])),/Higher.*June 2025 practice reference/);
});

test('Mixed tests distinguish identically labelled embedded sheets by the selected paper', () => {
  const ps = ['EDX_4MA1_2024_JUNE_1H','EDX_4MA1_2025_JUNE_1H'].map(load);
  const html = String(practiceFormulaeLinks([...ps,...ps]));
  assert.equal((html.match(/href=/g)||[]).length,2);
  const visible = html.replace(/<[^>]+>/g,' ');
  for (const p of ps) assert.ok(visible.includes(p.title), p.paper_id);
});

test('Eduqas maps inside a question PDF open on the map, including for an individual practice task', async () => {
  for (const [id,page] of [['EDUQAS_C111QS_2023_SUMMER_2',34],['EDUQAS_C112QS_2023_SUMMER_1',26]]) {
    const paper = load(id);
    const map = paper.assessment_resources?.find(r=>r.kind==='resource_booklet');
    assert.equal(map?.url,paper.full_paper_pdf_url+'#page='+page);
    assert.match(map.label,/OS map/);
    assert.ok(String(assessmentResourceLinks(paper)).includes(map.url),id);
    const question = {paper_id:id,question_id:'a',question_number:'1',content:{question_html:'<p>Use the map</p>'},
      context:{official_resources:[{kind:'question_paper',url:paper.full_paper_pdf_url,label:'Full paper'}]}};
    assert.ok(String(practiceReferencePanel([paper],{questions:[question]})).includes(map.url),id);
    const parts = [{id:'a',reference:'1',maxMarks:1}];
    const out = await prepareTestPdf({version:1,groups:[{number:1,reference:'test',parts}]},new Map([['a',{paper,question}]]));
    assert.equal(out.question.groups[0].blocks.filter(b=>b.type==='link' && b.url===map.url).length,1,id);
  }
});

test('Eduqas embedded resource folders and literal plus signs in scheme filenames survive catalogue refresh', () => {
  const bindings = read('tools/boards/eduqas/embedded-booklets.json');
  const sources = ['GCSE_LATIN_C990QS','ALEVEL_GEOG_A110QS','GCSE_GEOG_C111QS','GCSE_GEOG_C112QS',
    'ALEVEL_ENGLANGLIT_A710QS','GCSE_DT_C600QS'].flatMap(course=>read('data/papers/EDUQAS_'+course+'.json'));
  const byId = new Map(sources.map(p=>[p.paper_id,p]));
  for (const [id,{page,file}] of Object.entries(bindings)) {
    const p=byId.get(id);
    assert.ok(p.full_paper_pdf_url.endsWith('/'+file));
    assert.ok(p.assessment_resources?.some(r=>r.url===p.full_paper_pdf_url+'#page='+page),id);
  }
  for (const id of ['A710QS_2019_SUMMER_1','A710QS_2019_SUMMER_2','A710QS_2019_SUMMER_3','C600QS_2019_SUMMER_1']) {
    const link = byId.get('EDUQAS_'+id).full_mark_scheme_pdf_url;
    assert.match(link,/%2B/);
    assert.doesNotMatch(link,/[+ ]|%252B/);
  }
});
