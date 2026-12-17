import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

const load = file => JSON.parse(readFileSync(new URL('../data/' + file, import.meta.url)));

function checkPaper(bank, paper, file, expectations) {
  const { questions } = load('packs/' + bank + '/' + paper + '.json');
  const { assets } = load(bank + '-assets/' + paper + '.json');
  const reviews = load('imports/' + bank + '/' + file);
  for (const [suffix, marks, field, expectedPages] of expectations) {
    const id = paper + '_' + suffix;
    const question = questions.find(item => item.question_id === id);
    const review = reviews[id];
    assert.ok(review, id);
    assert.equal(question.marks, marks, id);
    assert.equal(question.provenance.scheme_source_sha256, review.scheme_source_sha256, id);
    const regions = field === 'full_scheme_regions' ? 'scheme_regions' : 'part_scheme_regions';
    assert.deepEqual(question.provenance[regions], review[field], id);
    assert.deepEqual(review[field].map(region => region.page), expectedPages, id);
    const url = field === 'full_scheme_regions'
      ? question.context?.full_scheme_image_url || question.content.mark_scheme_image_url
      : question.content.mark_scheme_image_url;
    const name = url.split('/').at(-1);
    const { sha256, base64 } = assets[name];
    assert.equal(createHash('sha256').update(Buffer.from(base64, 'base64')).digest('hex'), sha256, id);
  }
}

test('Pearson separates the two integration methods from the preceding iteration and retains the early subrows', () => {
  checkPaper('maths', 'EDX_9MA0_2020_OCTOBER_02', 'part-display-overrides.json', [
    ['Q07_U01', 4, 'full_scheme_regions', [14, 15]],
    ['Q08_U01', 6, 'full_scheme_regions', [15, 16, 17]],
  ]);
  const parts = load('packs/maths/EDX_9MA0_2021_NOVEMBER_31.json').questions;
  const event = parts.find(q => q.question_id.endsWith('_Q04_U02'));
  assert.equal(event.marks, 10);
  assert.ok(event.provenance.part_scheme_regions[0].bbox[1] < .13);
  assert.ok(event.provenance.part_scheme_regions[1].bbox[1] < .49);
});

test('Further Maths retains the worked decision table above the notes and separates packing from sorting', () => {
  for (const year of [2023, 2024]) {
    checkPaper('fmaths', 'EDX_9FM0_' + year + '_JUNE_P3D', 'part-display-overrides.json', [
      ['Q01_U01', 1, 'scheme_regions', [6, 7]],
    ]);
  }
  checkPaper('fmaths', 'EDX_9FM0_2025_JUNE_P3D', 'part-display-overrides.json', [
    ['Q01_U01', 3, 'full_scheme_regions', [6]],
    ['Q02_U01', 4, 'full_scheme_regions', [7, 8, 9, 10]],
  ]);
  checkPaper('fmaths', 'EDX_9FM0_2024_JUNE_P2', 'part-display-overrides.json', [
    ['Q05_U01', 4, 'scheme_regions', [13, 13, 14]],
  ]);
});

test('Further Pure marks include the printed alternatives, worked plots and independent second problem', () => {
  const paper = stem => load('packs/edxigfpm/EDX_4PM1_' + stem + '.json').questions;
  const pages = (stem, suffix, full = false) => {
    const p = paper(stem).find(q => q.question_id.endsWith('_' + suffix)).provenance;
    return (full ? p.scheme_regions : p.part_scheme_regions || p.scheme_regions).map(r => r.page);
  };
  assert.deepEqual(pages('2023_JUNE_02', 'Q03_U01'), [10, 11, 12]);
  assert.deepEqual(pages('2023_JUNE_02', 'Q04_U01', true), [13, 14]);
  assert.deepEqual(pages('2025_JUNE_02', 'Q04_U01', true), [11]);
  assert.ok(pages('2025_JUNE_02', 'Q09_U02').includes(23));
  assert.ok(pages('2022_JANUARY_01R', 'Q09_U02').includes(21));
  assert.ok(pages('2022_JUNE_01', 'Q06_U02').includes(19));
  assert.ok(pages('2023_JANUARY_01', 'Q07_U02').includes(21));
  const independent = paper('2025_NOVEMBER_02').filter(q => q.question_number === '6');
  assert.deepEqual(independent.map(q => q.part_label), ['(i)(a)', '(i)(b)', '(ii)']);
  assert.ok(!independent[2].context.stem_image_url);
  assert.ok(independent[1].provenance.part_scheme_regions.at(-1).bbox[3] <= .454);
  const graph = paper('2025_JUNE_02').find(q => q.question_id.endsWith('Q07_U03'));
  assert.ok(graph.provenance.part_scheme_regions.some(r => r.page === 18 && r.bbox[3] > .55));
});

test('Physics 4(a)(i–ii) keep their own rows and exclude the following rubric', () => {
  checkPaper('gcsephys', 'EDX_1PH0_2023_JUNE_2F', 'scheme-display-overrides.json', [
    ['Q04_U01', 2, 'scheme_regions', [12]],
    ['Q04_U02', 1, 'scheme_regions', [12]],
  ]);
});

test('Further Maths schemes retain the missing awards and exclude adjacent parts', () => {
  checkPaper('fmaths', 'EDX_8FM0_2018_JUNE_23', 'part-display-overrides.json', [
    ['Q03_U01', 1, 'scheme_regions', [7, 8]],
    ['Q03_U02', 5, 'scheme_regions', [7, 7, 8]],
    ['Q03_U03', 6, 'scheme_regions', [7, 7, 8]],
  ]);
  checkPaper('fmaths', 'EDX_8FM0_2022_JUNE_28', 'part-display-overrides.json', [
    ['Q01_U01', 1, 'scheme_regions', [6, 7]],
    ['Q01_U02', 6, 'scheme_regions', [6, 6, 7, 7]],
  ]);
});

test('Further Pure Q6 and A-level Maths Q3 stop before the next heading or rubric', () => {
  checkPaper('edxigfpm', 'EDX_4PM1_2023_JUNE_02', 'part-display-overrides.json', [
    ['Q06_U02', 5, 'scheme_regions', [17, 17, 17]],
    ['Q06_U02', 5, 'full_scheme_regions', [17]],
  ]);
  checkPaper('maths', 'EDX_9MA0_2019_JUNE_01', 'part-display-overrides.json', [
    ['Q03_U01', 5, 'full_scheme_regions', [8, 9]],
  ]);
});

test('International GCSE Maths keeps alternatives with the right question and shows the whole marking row', () => {
  const bank = 'edxigmaths';
  const file = 'part-display-overrides.json';
  checkPaper(bank, 'EDX_4MA1_2018_JUNE_2FR', file, [['Q21_U04', 2, 'scheme_regions', [13, 13]]]);
  checkPaper(bank, 'EDX_4MA1_2019_JUNE_2H', file, [['Q03_U03', 2, 'scheme_regions', [6, 7]]]);
  checkPaper(bank, 'EDX_4MA1_2022_JUNE_2H', file, [
    ['Q22_U01', 7, 'full_scheme_regions', [25, 26, 27]],
    ['Q23_U01', 1, 'full_scheme_regions', [27]],
  ]);
  const paper = load('packs/edxigmaths/EDX_4MA1_2021_NOVEMBER_1F.json');
  const [first, second] = paper.questions.filter(q => q.question_number === '21');
  assert.deepEqual(second.depends_on_question_ids, [first.question_id]);
  assert.deepEqual([first.marks, second.marks], [3, 2]);
  for (const part of [first, second]) {
    assert.match(part.scheme_source_note, /5 marks/);
    assert.deepEqual(part.provenance.scheme_regions.map(region => region.page), [18]);
  }
});

test('GCSE Maths part schemes retain the alternative method and final explanation across a page turn', () => {
  const reviews = load('imports/gcsemaths/display-reviews.json');
  for (const [code, number, page, end] of [['2H', '20', 19, .49], ['3H', '8', 12, .18]]) {
    const id = 'EDX_1MA1_2019_JUNE_' + code;
    const unit = load('packs/gcsemaths/' + id + '.json').questions.find(
      q => q.question_number === number && q.part_label === '(b)');
    const last = unit.provenance.part_scheme_regions.at(-1);
    assert.equal(last.page, page);
    assert.ok(last.bbox[3] >= end);
    const name = unit.content.mark_scheme_image_url.split('/').at(-1);
    assert.deepEqual(reviews[id].assets[name].regions, unit.provenance.part_scheme_regions);
  }
});

test('Repeated inequalities require the earlier solution on Higher, and scheme misprints keep paper marks', () => {
  const paper = name => load('packs/edxigmaths/EDX_4MA1_' + name + '.json').questions;
  const inequality = paper('2021_NOVEMBER_1H').filter(q => q.question_number === '9');
  assert.deepEqual(inequality[1].depends_on_question_ids, [inequality[0].question_id]);
  for (const [name, number, marks] of [
    ['2018_JUNE_1FR', '20', 3], ['2019_JUNE_1F', '9', 7], ['2020_NOVEMBER_2HR', '12', 2],
    ['2022_JUNE_1FR', '7', 6], ['2025_JUNE_1F', '6', 3], ['2025_JUNE_1H', '14', 4],
  ]) {
    const parts = paper(name).filter(q => q.question_number === number);
    assert.equal(parts.reduce((sum, q) => sum + q.marks, 0), marks);
    assert.match(parts.at(-1).scheme_source_note, new RegExp(marks + ' marks'));
  }
});

test('Further Maths standalone practice supplies the printed mean and identifies the distance under review', () => {
  const unit = (paper, id) => load('packs/fmaths/EDX_' + paper + '.json').questions.find(q => q.question_id.endsWith(id));
  const mean = unit('9FM0_SAMPLE_01', 'Q06_U03');
  assert.ok(!mean.depends_on_question_ids?.length);
  assert.ok(mean.provenance.context_regions.some(({ page, bbox }) => page === 12 && bbox[1] <= .227 && bbox[3] >= .292));
  assert.match(unit('8FM0_2025_JUNE_01', 'Q09_U02').context.shared_stem_html, /shortest distance/);
});

test('Biology keeps the next answer out of the preceding scheme and includes it in its own first row', () => {
  const paper = id => load('packs/biology/EDX_' + id + '.json').questions;
  for (const [name, number, page, top] of [
    ['9BN0_2024_JUNE_01', '5', 11, .622], ['9BN0_2024_JUNE_01', '10', 24, .182],
    ['8BN0_2022_JUNE_01', '3', null, .15],
  ]) {
    const parts = paper(name);
    const q = parts.find(q => q.question_number === number);
    const prev = parts.find(q => +q.question_number === +number - 1);
    for (const [first] of [q.provenance.scheme_regions, q.provenance.part_scheme_regions]) {
      if (page) assert.equal(first.page, page);
      assert.ok(first.bbox[1] < top);
      const last = prev.provenance.scheme_regions.at(-1);
      assert.ok(last.page < first.page || (last.page === first.page && last.bbox[3] <= first.bbox[1]));
    }
  }
  for (const paperId of ['8BN0_SAMPLE_01', '8BN0_SAMPLE_02', '9BN0_SAMPLE_01', '9BN0_SAMPLE_02', '9BN0_SAMPLE_03']) {
    const parts = paper(paperId);
    for (const [i, part] of parts.entries()) {
      if (i && parts[i-1].question_number !== part.question_number) {
        assert.ok(parts[i-1].provenance.scheme_regions.at(-1).page < part.provenance.scheme_regions[0].page, part.question_id);
      }
    }
  }
});

test('Physics answers do not show the next multiple-choice key or administrative instructions', () => {
  const read = id => load('packs/physics/EDX_' + id + '.json').questions;
  for (const [id, count] of [['8PH0_2016_JUNE_01', 8], ['9PH0_2022_JUNE_01', 10], ['8PH0_SAMPLE_01', 8], ['9PH0_SAMPLE_02', 10]]) {
    const rows = read(id).slice(0, count);
    for (const [i, q] of rows.entries()) {
      assert.equal(q.marks, 1);
      if (!i) continue;
      const last = rows[i - 1].provenance.scheme_regions.at(-1);
      const first = q.provenance.scheme_regions[0];
      assert.ok(last.page < first.page || (last.page === first.page && last.bbox[3] <= first.bbox[1]), q.question_id);
    }
  }
  const graph = read('8PH0_2016_JUNE_01')[2];
  assert.ok(graph.provenance.scheme_regions[0].bbox[1] <= .315);
  for (const [id, start] of [['9PH0_2021_OCTOBER_03', 6], ['9PH0_2022_JUNE_01', 6], ['9PH0_2022_JUNE_03', 6], ['9PH0_2023_JUNE_03', 7]]) {
    assert.equal(read(id)[0].provenance.scheme_regions[0].page, start);
  }
});

test('Pearson Maths keeps tall notation on the correct part and shares the calculator condition', () => {
  const units = paper => load('packs/maths/EDX_' + paper + '.json').questions;
  const composition = units('9MA0_2020_OCTOBER_01').filter(q => q.question_number === '4');
  const [first,second] = composition.map(q => q.provenance.source_regions[0].bbox);
  assert.ok(first[3] < .215 && second[1] < .215 && first[3] <= second[1]);
  for (const q of units('9MA0_2018_JUNE_01').filter(q => q.question_number === '7')) {
    assert.ok(q.provenance.source_regions[0].bbox[1] < (q.part_label === '(a)' ? .127 : .173));
  }
  const mechanics = units('8MA0_2020_OCTOBER_22').filter(q => q.question_number === '3');
  assert.equal(mechanics.length, 2);
  for (const q of mechanics) {
    assert.ok(q.provenance.context_regions.some(x => x.page === 10 && x.bbox[1] <= .258 && x.bbox[3] >= .274));
  }
});

test('Further Maths includes high numerators, the printed Taylor expansion and complete initial conditions', () => {
  const read = (pid,part) => load('packs/fmaths/EDX_' + pid + '.json').questions.find(q => q.question_id.endsWith('_' + part));
  const taylor = read('9FM0_2020_AUTUMN_P3A','Q04_U01');
  assert.ok(taylor.provenance.source_regions.at(-1).bbox[3] > .335);
  const energy = read('9FM0_SAMPLE_3C','Q08_U02');
  assert.ok(energy.provenance.source_regions[0].bbox[1] < .305);
  const conditions = read('9FM0_2025_JUNE_P3A','Q02_U02');
  assert.ok(conditions.provenance.lead_in_regions?.some(r => r.page === 4 && r.bbox[1] <= .386 && r.bbox[3] >= .414));
  assert.deepEqual(conditions.depends_on_question_ids,['EDX_9FM0_2025_JUNE_P3A_Q02_U01']);
});

test('a shared Further Maths introduction cannot leave a sibling on stale source coordinates', () => {
  const {questions} = load('packs/fmaths/EDX_8FM0_2019_JUNE_27.json');
  const [a,b] = questions.filter(q => q.question_number === '2');
  assert.ok(a.context.stem_image_url);
  assert.equal(a.context.stem_image_url,b.context.stem_image_url);
  assert.deepEqual(a.provenance.context_regions_refined,b.provenance.context_regions_refined);
  assert.deepEqual(a.provenance.context_regions,b.provenance.context_regions);
});

test('International GCSE shape naming and counting each show all their scored rows and the shape diagram', () => {
  const [a,b,c] = load('packs/edxigmaths/EDX_4MA1_2021_JANUARY_2FR.json').questions.filter(q => q.question_number === '4');
  assert.deepEqual([a,b,c].map(q => [q.part_label,q.marks]), [['(a)(i)–(iii)',3],['(b)(i)–(ii)',2],['(c)',2]]);
  const [names,counts] = [a,b].map(q => q.provenance.part_scheme_regions[0].bbox);
  assert.ok(names[1] < .362 && names[3] > .458);
  assert.ok(counts[1] <= .462 && counts[3] >= .512);
  assert.ok(b.provenance.context_regions.some(r => r.page === 6 && r.bbox[1] <= .13 && r.bbox[3] >= .28));
  assert.ok(b.provenance.source_regions[0].bbox[1] <= .348);
  assert.equal(c.scheme_question_number,'4(c)');
});

test('International Maths puts all scored Roman numerals in the task and leaves a single tariff intact', () => {
  const loadUnit = (pid,ref) => load('packs/edxigmaths/EDX_4MA1_' + pid + '.json').questions.find(q => q.question_id.endsWith(ref));
  const sets = loadUnit('2018_JUNE_1F','Q17_U01');
  assert.equal(sets.part_label,'(a)(i)–(ii)');
  assert.ok(sets.provenance.source_regions[0].bbox[1] <= .341);
  for (const [paper,id] of [['2022_JUNE_2F','Q18_U01'],['2022_JUNE_2H','Q02_U01'],['2024_NOVEMBER_2F','Q23_U01'],['2024_NOVEMBER_2H','Q07_U01']]) {
    const q = loadUnit(paper,id);
    assert.equal(q.part_label,'(a)(i)–(iii)');
    assert.equal(q.marks,3);
  }
});

test('Further Maths labels include every item sharing the print allocation', () => {
  for (const [bank,paper,part,label,marks] of [
    ['edxigfpm','4PM1_2019_JUNE_02R','Q02_U01','(i)–(iv)',4],
    ['edxigfpm','4PM1_2020_NOVEMBER_01','Q11_U01','(a)(i)–(iii)',5],
    ['edxigfpm','4PM1_2023_JUNE_01R','Q03_U01','(a) + (b)(i)–(ii)',5],
    ['fmaths','9FM0_2021_AUTUMN_P3C','Q04_U01','(i)–(ii)',8],
    ['fmaths','9FM0_2023_JUNE_P4C','Q01_U01','(i)–(ii)',6],
  ]) {
    const q = load('packs/' + bank + '/EDX_' + paper + '.json').questions.find(q => q.question_id.endsWith(part));
    assert.deepEqual([q.part_label,q.marks],[label,marks]);
    if (bank === 'fmaths') {
      assert.deepEqual(q.provenance.original_tariffs, [{ label, printed_labels: ['(i)', '(ii)'], marks }]);
    }
  }
});

const internationalPart = (paper, ref) => load('packs/edxigmaths/EDX_4MA1_' + paper + '.json')
  .questions.find(q => q.question_id.endsWith('_' + ref));

test('Scored subparts retain their printed Venn diagram, list, data table or common geometry', () => {
  for (const [paper,ref,page,top,end] of [
    ['2018_JUNE_1F','Q17_U01',18,.079,.32],
    ['2018_JUNE_1H','Q13_U02',16,.079,.37],
    ['2022_JANUARY_1FR','Q01_U01',3,.17,.22],
    ['2023_JUNE_1HR','Q14_U01',14,.079,.35],
    ['2024_NOVEMBER_2H','Q16_U03',17,.079,.34],
  ]) {
    const part = internationalPart(paper,ref);
    assert.ok(part.context.stem_image_url, part.question_id);
    assert.ok(part.provenance.context_regions.some(r => r.page === page && r.bbox[1] < top && r.bbox[3] > end), part.question_id);
  }
});

test('Later International Maths parts get the new diagram or list between printed mark allocations', () => {
  for (const [paper,ref,page,top,end] of [
    ['2018_JUNE_1FR','Q03_U02',5,.365,.5],
    ['2020_JANUARY_2FR','Q12_U02',13,.155,.176],
    ['2021_JUNE_2F','Q02_U02',4,.16,.38],
    ['2021_JUNE_2F','Q02_U03',4,.564,.74],
    ['2023_JANUARY_2FR','Q03_U03',5,.38,.54],
    ['2025_JUNE_1F','Q05_U03',6,.5,.64],
  ]) {
    const q = internationalPart(paper,ref);
    assert.ok(q.context.stem_image_url, q.question_id);
    assert.ok(q.provenance.context_regions.some(r => r.page === page && r.bbox[1] < top && r.bbox[3] > end), q.question_id);
  }
  for (const [paper,one,two] of [
    ['2025_JUNE_1F','Q01_U03','Q01_U04'],
    ['2025_JUNE_1F','Q03_U03','Q03_U04'],
    ['2025_JUNE_2FR','Q03_U03','Q03_U04'],
  ]) {
    const [a,b] = [one,two].map(id => internationalPart(paper,id));
    assert.ok(a.context.stem_image_url);
    assert.equal(a.context.stem_image_url,b.context.stem_image_url);
    assert.equal(b.depends_on_question_ids?.includes(a.question_id) ?? false,false);
  }
});

test('International Maths separates successive marks from numerators, vectors and answer boxes', () => {
  for (const [paper,first,second,min,max] of [
    ['2018_JUNE_1F','Q01_U01','Q01_U02',.28,.294],
    ['2018_JUNE_1FR','Q17_U01','Q17_U02',.64,.658],
    ['2024_JUNE_1HR','Q14_U01','Q14_U02',.423,.432],
    ['2024_NOVEMBER_2F','Q01_U02','Q01_U03',.31,.317],
  ]) {
    const a = internationalPart(paper,first).provenance.source_regions.at(-1).bbox[3];
    const b = internationalPart(paper,second).provenance.source_regions[0].bbox[1];
    assert.ok(a > min && a < max, paper + ' ' + first);
    assert.equal(b,a);
  }
  const q = internationalPart('2025_JUNE_1F','Q01_U01');
  assert.ok(q.provenance.source_regions[0].bbox[1] < .248);
});

test('The cumulative frequency graph belongs to the drawing task and supports both independent estimates', () => {
  const parts = ['Q11_U02','Q11_U03','Q11_U04'].map(id => internationalPart('2018_JUNE_2HR',id));
  assert.ok(parts[0].provenance.source_regions.some(r => r.page === 11 && r.bbox[3] > .57));
  for (const q of parts.slice(1)) assert.deepEqual(q.depends_on_question_ids,[parts[0].question_id]);
});

test('International Maths gives the cumulative frequency table, drawing grid and each selected estimate in order', () => {
  for (const [paper,number,page,end] of [
    ['2022_JUNE_2H','13',13,.677],
    ['2024_JUNE_2H','13',13,.61],
    ['2024_NOVEMBER_2H','13',15,.56],
  ]) {
    const [table,draw,one,two] = [1,2,3,4].map(i => internationalPart(paper,'Q' + number + '_U0' + i));
    assert.ok(draw.provenance.source_regions.some(r => r.page === page && r.bbox[1] < .07 && r.bbox[3] >= end));
    assert.deepEqual(draw.depends_on_question_ids,[table.question_id]);
    for (const q of [one,two]) assert.deepEqual(q.depends_on_question_ids,[draw.question_id]);
  }
  const d = internationalPart('2022_JUNE_2H','Q13_U04');
  assert.ok(d.context.lead_in_image_url);
  assert.ok(d.provenance.lead_in_regions.some(r => r.page === 13 && r.bbox[1] < .694 && r.bbox[3] > .728));
});

test('Page turns bring in the new grid, data, rule or condition even when the task already has a shared introduction', () => {
  for (const [paper,ref,page,end] of [
    ['2018_JUNE_1FR','Q17_U03',19,.66],
    ['2018_JUNE_1H','Q10_U02',13,.115],
    ['2020_JANUARY_2F','Q11_U04',11,.225],
    ['2023_JUNE_1H','Q04_U03',7,.55],
    ['2024_JUNE_2F','Q02_U05',5,.45],
    ['2025_JUNE_2HR','Q14_U03',15,.25],
  ]) {
    const q = internationalPart(paper,ref);
    const r = [...(q.provenance.lead_in_regions || []), ...(q.provenance.context_regions || [])];
    assert.ok(r.some(x => x.page === page && x.bbox[3] > end),q.question_id);
  }
});

test('A second printed grid stands alone without the previous transformation or another set of axes', () => {
  for (const [paper,ref,start,end] of [
    ['2019_JUNE_1F','Q11_U02',.516,.79],
    ['2020_NOVEMBER_2FR','Q13_U02',.399,.82],
    ['2025_JUNE_2H','Q02_U02',.48,.76],
  ]) {
    const q = internationalPart(paper,ref);
    const v = q.provenance;
    assert.equal(v.context_regions.length,1);
    assert.equal(v.context_includes_stem_image,undefined);
    const [,top,,bottom] = v.context_regions[0].bbox;
    assert.ok(top >= start && bottom >= end,q.question_id);
  }
  const v = internationalPart('2023_NOVEMBER_1H','Q12_U03').provenance;
  assert.ok(v.context_regions[0].bbox[3] > .558);
  assert.equal(v.context_regions[0].bbox[3],v.source_regions[0].bbox[1]);
});

const internationalFurther = (paper,ref) => load('packs/edxigfpm/EDX_4PM1_' + paper + '.json')
  .questions.find(q => q.question_id.endsWith('_' + ref));

test('International Further Maths gives every applicable task the original diagram, vector data or equation', () => {
  for (const [paper,question,parts,page,bottom] of [
    ['2019_JUNE_01R','07',[1,2],16,.12],
    ['2022_JUNE_01','10',[1,2,3],30,.45],
    ['2023_JUNE_01R','03',[1,2],6,.37],
    ['2023_JUNE_02','10',[1,2,3,4,5],30,.13],
    ['2025_NOVEMBER_02','11',[1,2],28,.57],
  ]) {
    for (const i of parts) {
      const q = internationalFurther(paper,'Q' + question + '_U0' + i);
      assert.ok(q.context.stem_image_url,q.question_id);
      assert.ok(q.provenance.context_regions.some(r => r.page === page && r.bbox[1] < .065 && r.bbox[3] > bottom),q.question_id);
    }
  }
});

test('An asymptote and intercept sketch needs both independent results and the axes where supplied', () => {
  for (const [paper,number] of [['2023_JUNE_02','10'],['2023_JUNE_02R','09']]) {
    const [a,b,c] = [1,2,3].map(i => internationalFurther(paper,'Q' + number + '_U0' + i));
    assert.deepEqual(c.depends_on_question_ids,[a.question_id,b.question_id]);
    assert.ok(!b.depends_on_question_ids?.includes(a.question_id));
    if (number === '09') assert.ok(c.provenance.source_regions.some(r => r.page === 25 && r.bbox[3] >= .7));
  }
});

test('Later Further Pure tasks get the middle-page figure or function without losing method conditions', () => {
  for (const [paper,ref,page,top,end] of [
    ['2020_NOVEMBER_02R','Q10_U03',28,.19,.74],
    ['2021_JUNE_01','Q11_U02',32,.11,.60],
    ['2022_JANUARY_02R','Q09_U02',22,.17,.54],
    ['2023_JUNE_01R','Q09_U02',26,.198,.239],
    ['2024_NOVEMBER_02','Q09_U03',24,.27,.83],
    ['2025_JUNE_01R','Q10_U02',26,.2,.62],
  ]) {
    const q = internationalFurther(paper,ref);
    assert.ok(q.context.stem_image_url, q.question_id);
    assert.ok(q.provenance.context_regions.some(r => r.page === page && r.bbox[1] < top && r.bbox[3] > end),q.question_id);
  }
});

test('Further Pure links computed results and keeps supplied identities available without forcing the proof', () => {
  for (const [paper,number,task,prior] of [
    ['2019_JUNE_02R','06',3,2],
    ['2020_JANUARY_01','09',2,1],
    ['2020_NOVEMBER_01R','05',2,1],
    ['2022_JANUARY_01','09',4,1],
    ['2023_JUNE_02','07',4,3],
  ]) {
    const q = internationalFurther(paper,'Q' + number + '_U0' + task);
    const before = internationalFurther(paper,'Q' + number + '_U0' + prior);
    assert.ok(q.depends_on_question_ids.includes(before.question_id), q.question_id);
  }
  const q = internationalFurther('2020_NOVEMBER_01','Q08_U02');
  assert.equal(q.depends_on_question_ids?.length ?? 0,0);
  assert.ok(q.provenance.source_regions[0].bbox[1] > .148);
  assert.ok(q.provenance.context_regions.some(r => r.page === 18 && r.bbox[3] > .145));
});

test('Further Pure graph tasks retain the whole table and give the labelled grid once in a linked estimate', () => {
  for (const [paper,no,page,edge] of [['2019_JUNE_01R','08',20,.21],['2021_JUNE_02','07',20,.23]]) {
    const table = internationalFurther(paper,'Q' + no + '_U01');
    const plot = internationalFurther(paper,'Q' + no + '_U02');
    const estimate = internationalFurther(paper,'Q' + no + '_U03');
    assert.ok(table.provenance.source_regions.some(r => r.page === page && r.bbox[3] > edge));
    assert.ok(!table.context.stem_image_url);
    assert.ok(plot.provenance.source_regions.at(-1).bbox[1] < .07);
    assert.equal(estimate.provenance.context_from_linked_part,plot.question_id);
    assert.deepEqual(estimate.provenance.source_regions.map(r => r.page),[page]);
  }
});
test('Asymptote tasks carry the complete denominator, intercepts and printed point into the correct parts', () => {
  const asymptote = internationalFurther('2020_JANUARY_02R','Q11_U04');
  assert.ok(asymptote.provenance.context_regions[0].bbox[3] > .109);
  for (const [paper,no,i] of [['2022_JANUARY_02','10',3],['2022_JUNE_02R','10',4],['2024_NOVEMBER_02','10',3],['2025_JUNE_02','10',3]]) {
    const get = n => internationalFurther(paper,'Q' + no + '_U0' + n);
    assert.deepEqual(get(i).depends_on_question_ids,[get(1).question_id,get(2).question_id]);
  }
  const slope = internationalFurther('2025_JUNE_02','Q10_U04');
  const point = slope.provenance.context_regions.at(-1);
  assert.ok(point.page === 26 && point.bbox[1] < .358 && point.bbox[3] > .396);
  const ef = internationalFurther('2025_JUNE_02R','Q10_U06');
  assert.ok(ef.provenance.context_regions.some(r => r.page === 26 && r.bbox[1] < .474 && r.bbox[3] > .504));
  assert.deepEqual(ef.depends_on_question_ids,['EDX_4PM1_2025_JUNE_02R_Q10_U01']);
});

test('A direction to use a formula on page 2 supplies that sitting’s trigonometric identities', () => {
  for (const [paper,ref,first,last] of [
    ['2021_JUNE_01','Q11_U01',.609,.791],
    ['2022_JANUARY_01R','Q10_U02',.609,.791],
    ['2024_JUNE_02R','Q11_U01',.626,.808],
    ['2025_NOVEMBER_01','Q11_U01',.636,.821],
  ]) {
    const q = internationalFurther(paper,ref);
    assert.ok(q.context.stem_image_url,q.question_id);
    assert.ok(q.provenance.context_regions.some(r => r.page === 2 && r.bbox[1] <= first && r.bbox[3] >= last));
    if (paper === '2022_JANUARY_01R') assert.ok(q.provenance.context_regions.some(r => r.page === 28));
  }
});

test('International Maths references the result the student calculated and keeps the neighbouring independent question separate', () => {
  for (const [paper,no,i] of [
    ['2018_JUNE_1F','16',5], ['2018_JUNE_1H','03',5], ['2018_JUNE_1FR','07',2],
    ['2021_JANUARY_2F','02',2], ['2023_JUNE_1F','03',2], ['2025_JUNE_2F','02',2], ['2018_JUNE_2H','14',3],
  ]) {
    const q = internationalPart(paper,'Q' + no + '_U0' + i);
    const prior = internationalPart(paper,'Q' + no + '_U0' + (i - 1));
    assert.deepEqual(q.depends_on_question_ids,[prior.question_id],q.question_id);
  }
  assert.equal(internationalPart('2022_JANUARY_2H','Q21_U02').depends_on_question_ids?.length ?? 0,0);
  assert.equal(internationalPart('2018_JUNE_1H','Q11_U02').depends_on_question_ids?.length ?? 0,0);
});

test('Roman groups preceding lettered subparts retain the printed order and distinct awards on both pages', () => {
  const parts = [1,2,3,4].map(i => internationalFurther('2022_JUNE_02','Q07_U0' + i));
  const labels = ['(i)(a)','(i)(b)','(ii)(a)','(ii)(b)'];
  assert.deepEqual(parts.map(q => q.part_label), labels);
  assert.deepEqual(parts.map(q => q.marks),[2,3,4,2]);
  assert.deepEqual(parts.map(q => q.scheme_question_number), labels.map(l => '7'+l));
  assert.equal(new Set(parts.map(q => q.content.mark_scheme_image_url)).size,4);
  assert.equal(new Set(parts.map(q => q.context.full_scheme_image_url)).size,1);
  const [a,b,c,d] = parts.map(q => q.provenance.part_scheme_regions);
  assert.equal(a.at(-1).bbox[3],b.at(-1).bbox[1]);
  assert.equal(c.at(-1).page,18);
  assert.equal(c.at(-1).bbox[3],d.at(-1).bbox[1]);
  assert.ok(d.at(-1).bbox[3] > .83);
});

const gcsePart = (paper,ref) => load('packs/gcsemaths/EDX_1MA1_' + paper + '.json')
  .questions.find(q => q.question_id.endsWith('_' + ref));

test('Edexcel GCSE Maths gives the grid to the graph and the claim to the decision', () => {
  const [a,b,c] = [1,2,3].map(n => gcsePart('2020_NOVEMBER_1H','Q12_U0' + n));
  assert.deepEqual(b.depends_on_question_ids,[a.question_id]);
  assert.deepEqual(b.provenance.source_regions.map(r => r.page),[10,11]);
  assert.ok(b.provenance.source_regions.at(-1).bbox[3] > .67);
  assert.ok(b.provenance.source_regions[0].bbox[3] < .633);
  assert.ok(c.provenance.source_regions[0].bbox[1] < .633);
  assert.ok(c.provenance.source_regions[0].bbox[1] > .62);
  // An interpolation method is explicitly allowed in (c).
  assert.equal(c.depends_on_question_ids?.length ?? 0,0);
});
test('A shared three-mark box plot and table keep both instructions and a separate scheme for the estimate', () => {
  const a = gcsePart('2023_NOVEMBER_1H','Q11_U01');
  const b = gcsePart('2023_NOVEMBER_1H','Q11_U02');
  assert.equal(a.marks,3);
  assert.equal(a.part_label,'(a)(i)–(ii)');
  assert.deepEqual(a.provenance.original_parts,['(a)(i)','(a)(ii)']);
  assert.ok(a.provenance.source_regions[0].bbox[1] < .571);
  assert.ok(a.provenance.context_regions[0].bbox[1] < .08);
  assert.equal(a.scheme_question_number,'11(a)(i)–(ii)');
  assert.equal(a.context.full_scheme_image_url,b.context.full_scheme_image_url);
  assert.ok(a.provenance.part_scheme_regions.at(-1).bbox[3] <= b.provenance.part_scheme_regions.at(-1).bbox[1]);
});
test('Local givens stay with the task that uses them, including the second data set and the vector grid', () => {
  for (const [paper,no,i,start,end] of [
    ['2019_JUNE_2F','16',3,.48,.5],['2020_NOVEMBER_2F','09',2,.327,.346],
    ['2022_NOVEMBER_3F','30',3,.439,.46],['2024_JUNE_3H','11',2,.517,.54],
    ['2024_NOVEMBER_1F','14',2,.45,.47],['2025_JUNE_2H','15',2,.70,.72],
  ]) {
    const prior = gcsePart(paper,'Q' + no + '_U0' + (i - 1));
    const q = gcsePart(paper,'Q' + no + '_U0' + i);
    const top = q.provenance.source_regions[0].bbox[1];
    assert.ok(top > start && top < end,q.question_id);
    assert.equal(prior.provenance.source_regions.at(-1).bbox[3],top);
  }
  const sketch = gcsePart('2024_NOVEMBER_2H','Q13_U03');
  assert.ok(sketch.provenance.context_regions.some(r => r.page === 13 && r.bbox[1] <= .40 && r.bbox[3] >= .45));
  assert.equal(sketch.depends_on_question_ids?.length ?? 0,0);
});
test('Turning points follow the completed square, while interpreting a gradient needs no numerical answer', () => {
  for (const [paper,no] of [['2019_JUNE_1H','19'],['2023_NOVEMBER_3H','17']]) {
    const before = gcsePart(paper,'Q' + no + '_U01');
    const q = gcsePart(paper,'Q' + no + '_U02');
    assert.deepEqual(q.depends_on_question_ids,[before.question_id]);
  }
  assert.equal(gcsePart('2019_JUNE_2H','Q14_U02').depends_on_question_ids?.length ?? 0,0);
  assert.equal(gcsePart('2023_NOVEMBER_3H','Q17_U03').depends_on_question_ids?.length ?? 0,0);
});

test('Superscripts, a translation vector and fractions survive tight GCSE Maths boundaries', () => {
  const power = gcsePart('2022_JUNE_3H','Q09_U01');
  assert.ok(power.provenance.source_regions[0].bbox[1] < .078);
  const mapping = gcsePart('2020_NOVEMBER_3H','Q11_U01');
  assert.ok(mapping.provenance.context_regions.some(r => r.page === 12 && r.bbox[3] > .658));
  const [a,b] = [1,2].map(i => gcsePart('2024_NOVEMBER_1H','Q10_U0' + i));
  assert.ok(a.provenance.source_regions[0].bbox[1] < .453);
  assert.ok(a.provenance.source_regions.some(r => r.bbox[0] > .60 && r.bbox[3] > .631));
  assert.ok(b.provenance.source_regions.some(r => r.bbox[1] < .624 && r.bbox[2] < .82 && r.bbox[3] > .67));
  const second = gcsePart('2024_NOVEMBER_3F','Q06_U02');
  assert.ok(second.provenance.source_regions.at(-1).bbox[3] < .333);
});
