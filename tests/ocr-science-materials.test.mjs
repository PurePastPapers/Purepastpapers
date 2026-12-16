import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { assessmentResourceLinks, practiceFormulaeLinks } from '../js/ui/assessment-resources.js';

const read = file => JSON.parse(readFileSync(new URL('../' + file, import.meta.url)));
const subjects = { J248: 'CHEM', J249: 'PHYS', J250: 'COMBSCI', J258: 'CHEM', J259: 'PHYS', J260: 'COMBSCI' };
const papers = Object.keys(subjects).flatMap(code => read(`data/papers/OCR_GCSE_${subjects[code]}_${code}.json`));

test('OCR June 2025 J260/08 offers the verified enlarged paper without sending students to Chemistry', () => {
  const p = papers.find(p => p.paper_id === 'OCR_J260_2025_JUNE_08');
  assert.equal(p.resources_only, true);
  assert.equal(p.total_marks, 75);
  assert.ok(!p.full_paper_pdf_url);
  assert.match(p.full_mark_scheme_pdf_url, /753550-/);
  assert.match(p.examiner_report_url, /753127-/);
  const links = assessmentResourceLinks(p).join('');
  assert.match(links, /753531-modified-papers\.zip/);
  assert.match(links, /J260-08 QP A4 18pt Jun25\.pdf/);
  assert.match(links, /723899-data-and-equation/);
  assert.doesNotMatch(links, /753529-|J260-06/);
});

test('OCR science sheets follow their printed year, specification and components in both modes', () => {
  let seen = 0;
  for (const p of papers) {
    const code = p.spec_code;
    // The covers exclude Combined Science biology components.
    const needs = code === 'J250' ? ['03', '04', '05', '06', '09', '10', '11', '12'].includes(p.paper_code)
      : code === 'J260' ? !['01', '05'].includes(p.paper_code) : true;
    const items = (p.assessment_resources || []).filter(item => item.kind === 'science_sheet');
    assert.equal(items.length, Number(needs), p.paper_id);
    if (!needs) continue;
    seen++;
    const [item] = items;
    assert.match(item.label, new RegExp(p.series + ' ' + p.year));
    assert.match(item.url, /^https:\/\/www\.ocr\.org\.uk\/Images\/\d+-.+\.(pdf|zip)$/);
    assert.ok(assessmentResourceLinks(p).join('').includes(item.url));
    assert.equal(String(practiceFormulaeLinks([p, p])).split(item.url).length, 2, p.paper_id);
    if (p.year === 2022 && code === 'J248') assert.match(item.label, /J248-01-04 DS A3 18pt Jun22.pdf/);
  }
  assert.equal(seen, 240);
});

test('OCR June 2025 resource matches use the component numbers printed on each cover', () => {
  const groups = {
    J249: { '723894': ['01', '02', '03', '04'] },
    J250: { '723895': ['03', '04', '09', '10'], '723896': ['05', '06', '11', '12'] },
    J259: { '723897': ['01', '02', '03', '04'] },
    J260: { '723903': ['02', '06'], '723898': ['03', '07'], '723899': ['04', '08'] },
  };
  for (const [code, sources] of Object.entries(groups)) for (const [number, components] of Object.entries(sources)) {
    const match = papers.filter(p => p.year === 2025 && p.spec_code === code &&
      (p.assessment_resources || []).some(r => r.url.includes('/' + number + '-')));
    assert.deepEqual(match.map(p => p.paper_code), components, code + ' ' + number);
  }
});
