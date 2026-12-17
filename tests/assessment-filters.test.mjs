import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import { createStudyFilters } from '../js/engine/study-filters.js';
import { createSpecIndex } from '../js/engine/spec-index.js';
import { filterQuestions } from '../js/engine/filter-engine.js';
import { paperQuestionSelection, paperSittingOptions } from '../js/engine/paper-choice.js';

const read = path => JSON.parse(readFileSync('data/' + path + '.json'));
const index = read('packs/index').packs;
const fixture = code => {
  const subject = read('subjects').find(s => s.subject_id.endsWith('_' + code));
  const sid = subject.subject_id;
  const packs = index.filter(r => r.subject_id === sid && r.enabled !== false)
    .map(r => read('packs/' + r.file.slice(0, -5)));
  const papers = new Map(packs.flatMap(a => a.papers).map(p => [p.paper_id, p]));
  const qs = packs.flatMap(a => a.questions).filter(q => !q.historical_only && q.include_in_custom_pool);
  const specIndex = createSpecIndex();
  specIndex.add(read('specs/' + sid));
  const study = createStudyFilters(qs, papers, specIndex, subject);
  const options = (key, values, pool) => study.controls(values, pool).find(f => f.key === key)?.options || [];
  function check(criteria, keep) {
    const result = filterQuestions(qs, {learnedOnly:false, ...criteria}, {specIndex, papersById: papers, study});
    const ids = rows => rows.map(q => q.question_id).sort();
    const expected = qs.filter(q => keep(q, papers.get(q.paper_id)));
    assert.ok(expected.length && expected.length < qs.length, code + ' must have positive and negative controls');
    assert.deepEqual(ids(result.matches), ids(expected));
  }
  return {qs, papers, study, options, check, specIndex};
};

test('OCR Twenty First Century includes the mixed-science papers at both tiers', () => {
  const mixed = fixture('J260');
  for (const [tier, code] of [['Foundation', '04'], ['Higher', '08']]) {
    mixed.check({study:{science:'Combined science'},tiers:[tier]}, (q,p) => p.paper_code === code);
  }
  mixed.check({study:{science:'Biology'}}, (q,p) => ['01','05'].includes(p.paper_code));
});

test('calculator choice and printed paper numbers work across years without leaking tiers', () => {
  for (const code of ['1MA1', '8300', 'J560', '8365']) {
    const {check, options} = fixture(code);
    assert.equal(options('calculator').length, 2, code);
    const non = (q, p) => code === 'J560' ? ['02','05'].includes(p.paper_code) : p.paper_code.startsWith('1');
    check({study:{calculator:'no'}}, non);
    check({study:{calculator:'yes'}}, (q,p) => !non(q,p));
    if (code === '1MA1') {
      assert.equal(options('family').length, 3);
      check({study:{family:'1MA1/1'},tiers:['Higher']}, (q,p) => p.paper_code === '1H');
    }
  }
});

test('specific works, part skills and earlier resit texts remain discoverable', () => {
  const {check, options, qs, study} = fixture('8702');
  check({study:{work:'Macbeth'}}, q => q.study_option === 'Macbeth');
  check({search:'Macbeth'}, q => q.study_option === 'Macbeth');
  const onlyMacbeth = qs.filter(q => q.study_option === 'Macbeth');
  assert.equal(options('work',{},onlyMacbeth).length,0);
  assert.ok(options('work',{work:'Macbeth'},[]).some(o => o.value === 'Macbeth'));
  assert.deepEqual(study.change({work:'Macbeth'},'work',''),{});
  const ocr = fixture('J352');
  ocr.check({study:{task:'Compare extracts'}}, q => q.assessment_section === 'Compare extracts');
  const eduqas = fixture('A720QS');
  eduqas.check({study:{eligibility:'ordinary'}}, q => !q.resit_only);
  eduqas.check({study:{eligibility:'resit'}}, q => q.resit_only);
});

test('history sources, interpretations and essays are different searches', () => {
  const {check,options} = fixture('7042');
  check({study:{task:'Sources'}}, q => q.section === 'Section A' && q.option.startsWith('2'));
  check({study:{task:'Interpretations'}}, q => q.section === 'Section A' && q.option.startsWith('1'));
  check({study:{task:'Essays'}}, q => q.section === 'Section B');
  assert.ok(options('family').some(o => o.label.includes('Crusades')));
  const edx = fixture('1HI0');
  const opt = edx.options('route').find(o => o.label.includes('Whitechapel'));
  assert.ok(opt);
  edx.check({study:{route:opt.value}}, q => q.primary_spec_points.some(id => edx.specIndex.lineage(id).at(-1)?.title.includes('Whitechapel')));
});

test('practice mode, audio, practical and named texts use the relevant evidence', () => {
  const {check,options} = fixture('9FR0');
  const text = options('work').find(o => /Intouchables/.test(o.label));
  assert.ok(text);
  check({study:{work:text.value}}, q => q.work?.title === text.label);
  const spanish = fixture('9SP0');
  spanish.check({study:{format:'audio'}}, q => q.context.official_resources?.some(r => r.kind === 'audio'));
  const science = fixture('1SC0');
  science.check({study:{format:'practical'},tiers:['Higher']}, q => q.tier === 'Higher' &&
    q.primary_spec_points.some(id => science.specIndex.lineage(id).some(n => /core practical/i.test(n.title))));
  const physics = fixture('9PH0');
  physics.check({study:{format:'choice'}}, q => q.question_type === 'multiple_choice');
});

test('semantic paper searches keep AS and A level separate and do not confuse different numbers', () => {
  const {check,options} = fixture('9ET0');
  assert.ok(options('family').some(o => o.value === '8ET0/01' && /AS/.test(o.label)));
  assert.ok(options('family').some(o => o.value === '9ET0/01' && /A-Level/i.test(o.label)));
  check({study:{family:'8ET0/01'}}, (q,p) => p.spec_code === '8ET0' && p.paper_code === '01');
  const eng = fixture('1EN0');
  eng.check({search:'Paper 1 Question 2'}, (q,p) => Number(p.paper_code) === 1 && Number.parseInt(q.question_number,10) === 2);
});

test('named poems are the ones in the task, not everything in a printed list', () => {
  for (const [code,poem,ref] of [
    ['8702','Kamikaze',q => q.named_poems?.includes('Kamikaze')],
    ['J352','The Orange',q => q.named_poems?.includes('The Orange')],
    ['1ET0','My Father Would Not Show Us',q => q.preview_text?.includes('Re-read My Father Would Not Show Us')],
    ['A720QS','The Apparition',q => q.preview_text?.includes('Re-read The Apparition on page')],
  ]) {
    const {check,options} = fixture(code);
    assert.ok(options('poem').some(o => o.value === poem));
    check({study:{poem}},ref);
  }
  const p = fixture('9ET0');
  p.check({study:{poem:'Genetics (Sinéad Morrissey)'}}, q => q.primary_spec_points.includes('EDX_ENGLIT_MODERN_PD.15'));
});

test('separate religions from papers and combine old and current component labels', () => {
  const {options,check,specIndex} = fixture('1RA0');
  assert.equal(options('family').length,4);
  check({study:{route:'Islam'}}, q => q.primary_spec_points.some(id => specIndex.lineage(id).at(-1)?.title.endsWith(' · Islam')));
  const fm = fixture('9FM0');
  fm.check({study:{family:'9FM0/4B'}}, (q,p) => p.spec_code === '9FM0' && ['P4B','4E'].includes(p.paper_code));
  const politics = fixture('7152');
  const labels = politics.options('section').map(o => o.label.toLowerCase().replaceAll('–','-'));
  assert.equal(new Set(labels).size,labels.length);
});

test('History task types follow the separate exam structures', () => {
  const ocr = fixture('H505');
  ocr.check({study:{task:'Sources'}}, (q,p) => p.paper_code.startsWith('Y1') && q.section === 'A');
  ocr.check({study:{task:'Interpretations'}}, (q,p) => p.paper_code.startsWith('Y3') && q.section === 'A');
  const edx = fixture('9HI0');
  edx.check({study:{task:'Sources'}}, q => /\bsources?\b/i.test(q.preview_text));
  edx.check({study:{task:'Interpretations'}}, q => /\b(?:extracts?|historians?|interpretations?)\b/i.test(q.preview_text));
  const ig = fixture('4HI1');
  ig.check({study:{task:'Author’s impression'}}, q => /^what impression/i.test(q.preview_text));
});

test('printed choice sections can be found even when answers can be handwritten', () => {
  for (const [code,paper,expected] of [
    ['7408','AQA_7408_2017_JUNE_01',Array.from({length:25},(_,i)=>i+8)],
    ['J250','OCR_J250_2018_JUNE_01',Array.from({length:10},(_,i)=>i+1)],
  ]) {
    const {qs,study,papers,specIndex} = fixture(code);
    const candidates = qs.filter(q => q.paper_id === paper);
    const {matches} = filterQuestions(candidates, {learnedOnly:false,study:{format:'choice'}}, {specIndex,papersById:papers,study});
    assert.deepEqual(matches.map(q => Number(q.question_number)),expected);
    assert.ok(matches.every(q => q.marks === 1));
  }
});

test('printed choices can sit beside one-mark written responses in the same question', () => {
  for (const [code,paper,suffixes] of [
    ['8464','AQA_8464_2025_JUNE_B1F',['Q01_2','Q01_3','Q01_4','Q01_6','Q01_7']],
    ['1SC0','EDX_1SC0_2020_NOVEMBER_1BF',['Q01_U02','Q01_U03','Q01_U01']],
  ]) {
    const {qs,study,papers,specIndex} = fixture(code);
    const list = suffixes.map(k => qs.find(q => q.question_id === paper + '_' + k));
    assert.ok(list.every(q => q?.marks === 1));
    const {matches} = filterQuestions(list, {learnedOnly:false,study:{format:'choice'}}, {specIndex,papersById:papers,study});
    const ids = rows => rows.map(q => q.question_id).sort();
    assert.deepEqual(ids(matches),ids(list.slice(2)));
  }
});

test('AQA practical searches use the numbering of the chosen science course', () => {
  for (const [code, total, label, id] of [
    ['8461', 10, 'Microscopy', 'AQA_8461_2020_NOVEMBER_1F_Q01_5'],
    ['8462', 8, 'Making a soluble salt', 'AQA_8462_2025_JUNE_1F_Q07_2'],
    ['8463', 10, 'Specific heat capacity', 'AQA_8463_2025_JUNE_1F_Q09_1'],
    ['8464', 21, 'Microscopy', 'AQA_8464_2020_NOVEMBER_B1F_Q06_5'],
    ['8465', 21, 'Density', 'AQA_8465_2021_NOVEMBER_1F_Q09_8'],
  ]) {
    const {qs, study, options} = fixture(code);
    const choices = options('practical');
    assert.equal(choices.length, total, code);
    assert.equal(choices.find(x => x.value === '1').label, '1 · ' + label);
    const one = qs.find(q => q.question_id === id);
    assert.ok(study.compile({practical:'1',format:'practical'}).matches(one), id);
    assert.ok(!study.compile({practical:'4'}).matches(one), id);
  }
});

test('Synergy separates topic areas within a paper while keeping crossover tags', () => {
  const {qs, study, options} = fixture('8465');
  assert.equal(options('scienceTopic').length, 25);
  const match = study.compile({scienceTopic:'4.7.1'});
  assert.ok(match.matches(qs.find(q => q.question_id === 'AQA_8465_2024_JUNE_4H_Q04_3')));
  assert.ok(!match.matches(qs.find(q => q.question_id === 'AQA_8465_2021_NOVEMBER_1F_Q09_8')));
  const all = options('scienceTopic').map(o => study.compile({scienceTopic: o.value}));
  assert.ok(qs.every(q => all.some(filter => filter.matches(q))));
  const a = qs.find(q => q.question_id === 'AQA_8465_2024_JUNE_4H_Q04_3');
  for (const changed of [{...a, marks: 2}, {...a, provenance: {...a.provenance, scheme_source_sha256: '0'.repeat(64)}}]) {
    const rows = createStudyFilters(qs.map(q => q === a ? changed : q));
    assert.ok(!rows.compile({scienceTopic:'4.7.1'}).matches(changed));
  }
});

test('a practical number matches exactly and combines with the tier', () => {
  const {qs, study, check} = fixture('8464');
  const selected = study.compile({practical:'1'});
  const ten = study.compile({practical:'10'});
  const multiple = study.compile({practical:'3'});
  const fourth = study.compile({practical:'4'});
  const part = qs.find(q => q.question_id === 'AQA_8464_2022_JUNE_B1H_Q03_3');
  assert.ok(multiple.matches(part) && fourth.matches(part));
  assert.ok(qs.some(q => ten.matches(q) && !selected.matches(q)));
  for (const search of ['RPA1', 'RP 01', 'required practical 1']) {
    check({search,tiers:['Foundation']}, (q,p) => selected.matches(q) && p.tier === 'Foundation');
  }
});

test('Eduqas A Level Music offers one set work plus the symphony essay for the printed hour', () => {
  const {qs, papers, check, options} = fixture('A660QS');
  const tasks = ['Haydn · Symphony No. 104','Mendelssohn · Symphony No. 4','Symphony essay'];
  assert.deepEqual(options('work').map(o => o.label).sort(), tasks);
  tasks.forEach((work,i) => {
    check({study:{work}}, q => q.question_number === String(12 + i));
    if (i < 2) assert.ok(qs.filter(q => q.practice_work === work).every(q =>
      q.context.official_resources.some(r => r.label.startsWith(work + ' '))));
  });
  const byId = new Map(qs.map(q => [q.question_id,q]));
  for (const paper of papers.values()) {
    const {groups, interactive} = paperSittingOptions(paper,byId);
    assert.equal(interactive,false);
    assert.equal(groups.length,1);
    assert.equal(paperQuestionSelection(paper,groups,[[0,1]],byId),null);
    for (const i of [0,1]) {
      const ids = paperQuestionSelection(paper,groups,[[i]],byId);
      const route = qs.filter(q => q.paper_id === paper.paper_id && q.question_number !== String(13 - i));
      assert.deepEqual(ids,route.map(q => q.question_id));
      assert.equal(route.reduce((n,q) => n + q.marks,0),30);
      assert.equal(route.reduce((n,q) => n + q.estimated_minutes,0),60);
    }
    assert.equal(paper.total_marks,100);
    assert.match(paper.practice_coverage_note,/70 marks.*recording/i);
  }
});

test('Pearson Music offers one essay card when a printed work meets the selected area and learning', () => {
  const {qs,papers,specIndex,study,options,check} = fixture('9MU0');
  const ctx = {specIndex,papersById:papers,study};
  assert.equal(qs.length,4);
  assert.equal(options('work').length,14);
  const work = 'The Beatles · Revolver (Eleanor Rigby)';
  check({study:{work}},q => q.year === 2021);
  check({search:'Petals Saariaho'},q => [2021,2025].includes(q.year));
  check({focus:['EDX_9MU0_AOS5'],selectionMode:'strict'},q => [2022,2025].includes(q.year));
  const learned = new Set(['EDX_9MU0_AOS4']);
  const result = filterQuestions(qs,{study:{work}}, {...ctx,learned});
  assert.equal(result.matches.length,1);
  assert.equal(result.matches[0],qs.find(q => q.year === 2021));
  assert.equal(filterQuestions(qs,{study:{work},focus:['EDX_9MU0_AOS3']}, {...ctx,learned}).matches.length,0);
  const held = filterQuestions(qs,{study:{work}}, {...ctx,learned:new Set(['EDX_9MU0_AOS3'])});
  assert.equal(held.matches.length,0);
  assert.deepEqual(held.locked[0].missing,['EDX_9MU0_AOS4']);
  assert.equal(filterQuestions(qs,{}, {...ctx,learned}).matches.length,4);
  assert.equal(filterQuestions(qs,{search:'Elfman Saariaho',learnedOnly:false},ctx).matches.length,0);
  for (const q of qs) {
    assert.equal(q.marks,30);
    assert.equal(q.practice_work_options.length,q.year === 2020 ? 3 : 4);
    assert.deepEqual(q.provenance.source_regions.map(r => r.page),[14]);
    assert.equal(q.provenance.scheme_regions[0].page,q.year === 2020 ? 20 : 15);
    assert.match(papers.get(q.paper_id).practice_coverage_note,/recording/);
  }
});

test('AQA Music offers the printed score for each analysis task, tracks for both recorded sections and a 45-minute essay', () => {
  const {qs,papers,check,options,specIndex,study} = fixture('7272');
  const scores = {2020:[2,6,16], 2022:[2,6,12], 2023:[2,4,13], 2024:[3,4,8], 2025:[2,5,12]};
  const bach = 'Bach · Violin Concerto in A minor';
  assert.ok(options('work').some(o => o.label === bach));
  check({study:{work:bach}}, q => q.year <= 2022 && +q.question_number === 22);
  const excluded = filterQuestions(qs, {learnedOnly:false,study:{work:bach,section:'Section C'}}, {specIndex,papersById:papers,study});
  assert.equal(excluded.matches.length,0);
  for (const p of papers.values()) {
    assert.match(p.choice_note,/two.*22.*24.*one.*25.*30/);
    assert.equal(p.available_marks,p.year === 2025 ? 98 : 64);
    const tasks = qs.filter(q => q.paper_id === p.paper_id);
    for (const q of tasks) {
      const n = Number(q.question_number);
      const resources = q.context.official_resources;
      const score = resources.filter(r => r.kind === 'source_booklet');
      const tracks = resources.filter(r => r.kind === 'audio_archive');
      assert.equal(score.length, +(n >= 22 && n <= 24), q.question_id);
      assert.equal(tracks.length, +(p.year === 2025 && n <= 24), q.question_id);
      if (tracks.length) assert.ok(tracks[0].label.includes('Track ' + n + ' '));
      if (n >= 25) assert.equal(q.estimated_minutes,45);
      if (!score.length) continue;
      assert.equal(score[0].url,p.insert_pdf_url + '#page=' + scores[p.year][n-22]);
      assert.equal(score[0].label.includes('audio unavailable'),p.year !== 2025);
      assert.ok(q.practice_work);
      if (p.year === 2022) assert.match(score[0].url,/f2179961cf2f52b4631ca089d27891b7ce0e46b3\.pdf/);
    }
    if (p.year === 2025) assert.match(p.assessment_resources.find(r=>r.kind==='listening_audio').label,/A and B/);
    else assert.match(p.practice_coverage_note,/score/);
  }
});
