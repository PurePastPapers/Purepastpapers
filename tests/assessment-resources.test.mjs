import assert from 'node:assert/strict';
import { test } from 'node:test';
import { assessmentResourceLinks, practiceFormulaeLinks } from '../js/ui/assessment-resources.js';

test('separately indexed official resources are available while sitting, with transcripts reserved for review', () => {
  const paper = {
    insert_pdf_url: 'https://exam.example/insert.pdf#page=12',
    resource_booklet_pdf_url: 'https://exam.example/booklet.pdf',
    data_sheet_url: 'https://exam.example/data.pdf',
    assessment_resources: [
      { kind: 'insert', url: 'https://exam.example/insert.pdf#page=12', label: 'Pre-release insert' },
      { kind: 'transcript', url: 'https://exam.example/transcript.pdf', label: 'Transcript' },
      { kind: 'audio', url: 'javascript:invalid', label: 'Unsafe URL' },
    ],
  };
  const sitting = assessmentResourceLinks(paper).map(String);
  assert.equal(sitting.length, 3);
  assert.match(sitting[0], /insert\.pdf#page=12.*Pre-release insert/);
  assert.match(sitting[1], /booklet\.pdf.*Official resource booklet/);
  assert.match(sitting[2], /data\.pdf.*Official data sheet/);
  const marking = assessmentResourceLinks(paper, { review: true }).map(String);
  assert.equal(marking.length, 1);
  assert.match(marking[0], /transcript\.pdf.*Transcript/);
});

test('UK Edexcel AS and A-level Maths and Further Maths link one shared official formula booklet', () => {
  const url = 'https://qualifications.pearson.com/content/dam/pdf/A%20Level/Mathematics/2017/specification-and-sample-assesment/pearson-edexcel-a-level-gce-in-mathematics-formulae-book.pdf';
  const papers = ['8MA0', '9MA0', '8FM0', '9FM0'].map(spec_code => ({
    spec_code,
    subject_id: spec_code.includes('FM') ? 'EDX_ALEVEL_FMATH_9FM0' : 'EDX_ALEVEL_MATH_9MA0',
  }));
  const check = markup => {
    assert.equal(String(markup).split(url).length, 2);
    const anchor = String(markup).split('<a ').find(link => link.split('>')[0].includes(url));
    assert.match(anchor, /btn--wrap-label/);
    assert.match(String(markup), /target="_blank" rel="noopener">Mathematical formulae and statistical tables/);
  };
  for (const paper of papers) {
    check(assessmentResourceLinks(paper));
    check(practiceFormulaeLinks([paper]));
  }
  const indexed = { ...papers[0], assessment_resources: [{ kind: 'formulae_sheet', url, label: 'Duplicate' }] };
  check(assessmentResourceLinks(indexed));
  check(practiceFormulaeLinks([undefined, ...papers, ...papers, indexed]));
  const aqaOption = { subject_id: 'AQA_ALEVEL_FMATH_7367', paper_code: '3S', total_marks: 50, duration_minutes: 120 };
  assert.match(String(practiceFormulaeLinks([aqaOption])), /FMFB16/);
  assert.equal(practiceFormulaeLinks([aqaOption], { marking: true }), '');
  for (const paper of [
    { ...papers[0], spec_code: '9FM0' }, { ...papers[1], spec_code: '1MA1' },
    { ...papers[2], subject_id: 'AQA_ALEVEL_FMATH_7367' }, { spec_code: '9MA0' },
    { subject_id: 'EDX_IAL_MATH', spec_code: 'WMA11' }, { subject_id: 'EDX_IGCSE_MATH', spec_code: '4MA1' },
  ]) {
    assert.equal(practiceFormulaeLinks([paper]), '');
    assert.deepEqual(assessmentResourceLinks(paper), []);
  }
});

test('Edexcel Mechanics gives the numerical g rule once, retaining question-specific exceptions', () => {
  const make = (spec_code, paper_code) => ({ subject_id: 'EDX_ALEVEL_MATH_9MA0', spec_code, paper_code });
  const papers = [make('9MA0', '32'), make('8MA0', '22'), make('9MA0', '03'), make('8MA0', '02')];
  for (const paper of papers) {
    for (const html of [assessmentResourceLinks(paper), practiceFormulaeLinks([paper]), practiceFormulaeLinks([paper], { marking: true })]) {
      assert.match(String(html), /9\.8 m s⁻² and give your answer to 2 or 3 significant figures unless otherwise stated/);
    }
    assert.doesNotMatch(String(assessmentResourceLinks(paper, { review: true })), /data-mechanics-instruction/);
  }
  assert.equal(String(practiceFormulaeLinks(papers)).match(/data-mechanics-instruction/g).length, 1);
  for (const other of [make('9MA0', '02'), make('8MA0', '21'), make('9MA0', '31'), make('9FM0', '32'),
    { ...papers[0], subject_id: 'AQA_ALEVEL_MATHS_7357' }]) {
    assert.doesNotMatch(String(practiceFormulaeLinks([other])), /data-mechanics-instruction/);
  }
});

test('Eduqas Geography paper references identify each paper and avoid duplicate part links', async () => {
  const { practiceReferencePanel } = await import('../js/ui/assessment-resources.js');
  const resource = { kind: 'insert', label: 'Resource material (PDF)', url: 'https://exam.example/insert.pdf' };
  const paper = { subject_id: 'EDUQAS_GCSE_GEOG_C111QS', paper_id: 'p1', subject: 'Geography A', title: 'Summer 2024 · Component 3', assessment_resources: [resource, { kind: 'transcript', label: 'Transcript', url: 'https://exam.example/transcript.pdf' }] };
  const other = { ...paper, paper_id: 'p2', title: 'Summer 2025 · Component 3', assessment_resources: [{ ...resource, url: 'https://exam.example/other.pdf' }] };
  const markup = String(practiceReferencePanel([paper, paper, other]));
  assert.equal(markup.split(resource.url).length, 2);
  assert.match(markup, /Geography A · Summer 2024 · Component 3/);
  assert.match(markup, /Summer 2025 · Component 3/);
  assert.doesNotMatch(markup, /transcript/);
  assert.equal(practiceReferencePanel([paper], { questions: [{ paper_id: 'p1', context: { official_resources: [resource] } }] }), '');
  assert.match(String(practiceReferencePanel([paper], { questions: [{ paper_id: 'p1', context: { official_resources: [resource] } }, { paper_id: 'p1' }] })), /insert.pdf/);
  assert.equal(practiceReferencePanel([{ ...paper, subject_id: 'OTHER' }]), '');
});
