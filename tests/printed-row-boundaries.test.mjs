import assert from 'node:assert/strict';
import {readFileSync, readdirSync} from 'node:fs';
import test from 'node:test';

const read = path => JSON.parse(readFileSync(new URL('../' + path, import.meta.url)));
function paper(bank, pid) {
  return read('data/packs/' + bank + '/' + pid + '.json').questions;
}
function covers(regions, page, top, bottom) {
  return regions.some(r => r.page === page && r.bbox[1] <= top && r.bbox[3] >= bottom);
}
function part(bank, id) {
  return paper(bank, id.slice(0, id.lastIndexOf('_Q'))).find(q => q.question_id === id).provenance;
}

test('OCR keeps worked designs, essay guidance and appendices with their own questions', () => {
  const pages = (bank, id) => part(bank, id).scheme_regions.map(r => r.page);
  const textiles = 'OCR_H405_2022_JUNE_01_Q04_';
  assert.deepEqual(pages('ocrdttex', textiles + 'c'), [32]);
  assert.deepEqual(pages('ocrdttex', textiles + 'd_i'), [33]);
  assert.deepEqual(pages('ocrdttex', textiles + 'd_ii'), [34, 35, 36, 37, 38, 39, 40, 41]);
  assert.deepEqual(pages('ocrdtprod', 'OCR_H406_2024_JUNE_02_Q06_W'), [29, 30, 31, 32, 33, 34, 35, 36, 37, 38]);
  assert.deepEqual(pages('ocrpe', 'OCR_H555_2021_NOVEMBER_02_Q08_W'), [14, 15, 16, 17, 18]);
  assert.deepEqual(pages('ocrphysb', 'OCR_H557_2024_JUNE_03_Q02_c'), [13, 20]);
  const comparison = paper('ocrphysb', 'OCR_H557_2021_NOVEMBER_03');
  for (const q of comparison.filter(q => q.question_id.includes('_Q03_b_'))) {
    assert.equal(q.scheme_scope, 'part');
    assert.equal(q.scheme_part, undefined);
  }
});

test('D&T keeps printed diagrams with the right task and includes image-only model answers', () => {
  const tasks = key => paper('aqagcsedt', 'AQA_8552_' + key + '_W');
  const parts = (key, name) => tasks(key).find(q => q.part_label === name).provenance;
  for (const [key, name, page, bottom] of [
    ['2020_NOVEMBER', '16.1', 11, .81], ['2021_NOVEMBER', '16.1', 10, .86],
    ['2022_JUNE', '22.1', 22, .80], ['2023_JUNE', '17', 10, .73],
    ['2024_JUNE', '14', 9, .86], ['2025_JUNE', '23.1', 18, .63],
  ]) {
    assert.ok(covers(parts(key, name).question_regions, page, .3, bottom), name);
  }
  for (const [key, name, page, bottom] of [
    ['2020_NOVEMBER', '24.1', 33, .60], ['2021_NOVEMBER', '14.3', 9, .93],
    ['2023_JUNE', '26.3', 28, .91], ['2024_JUNE', '23', 28, .77],
    ['2025_JUNE', '23.2', 26, .32],
  ]) {
    assert.ok(covers(parts(key, name).scheme_regions, page, .2, bottom), name);
  }
  assert.equal(parts('2024_JUNE', '15.1').question_regions[0].page, 10);
  assert.equal(parts('2022_JUNE', '14').scheme_regions[0].page, 9);
  assert.equal(parts('2021_NOVEMBER', '13.2').scheme_regions.at(-1).page, 8);
  const costs = tasks('2025_JUNE').filter(q => q.question_number === '24');
  assert.deepEqual(costs[2].depends_on_question_ids, costs.slice(0, 2).map(q => q.question_id));
});

test('the AQA written import retains reviewed individual rows, links and signed crop bytes', () => {
  const register = read('tools/boards/common/table-aqa-writing.json');
  for (const [pid, {bank, units}] of Object.entries(register)) {
    const questions = new Map(paper(bank, pid).map(q => [q.question_id, q]));
    const {assets} = read('data/' + bank + '-assets/' + pid + '.json');
    for (const [name, row] of Object.entries(units)) {
      const q = questions.get(pid + '_' + name);
      assert.equal(q.marks, row.marks, q.question_id);
      for (const key of ['scheme_scope', 'depends_on_question_ids']) {
        if (row[key]) assert.deepEqual(q[key], row[key]);
      }
      for (const [key, source, field] of [
        ['q', 'question_regions', 'question_image_url'], ['s', 'scheme_regions', 'mark_scheme_image_url'],
      ]) {
        if (!row[key]) continue;
        assert.deepEqual(q.provenance[source], row[key], q.question_id);
        if (row.published?.[key]) {
          const asset = assets[q.content[field].split('/').at(-1)];
          assert.equal(asset.sha256, row.published[key], q.question_id);
        }
      }
    }
  }
});

test('GCSE Dance keeps the four tick boxes with the item they answer', () => {
  for (const [name, label, last] of [
    ['2020_NOVEMBER', '7', .34], ['2021_NOVEMBER', '8', .34], ['2022_JUNE', '9.1', .34],
    ['2023_JUNE', '7', .34], ['2024_JUNE', '6', .35], ['2025_JUNE', '8', .35], ['SAMPLE', '12', .27],
  ]) {
    const tasks = paper('aqagcsedance', 'AQA_8236_' + name + '_W');
    const index = tasks.findIndex(q => q.part_label === label);
    const question = tasks[index].provenance.question_regions[0];
    assert.ok(question.bbox[3] >= last, name);
    assert.ok(tasks[index + 1].provenance.question_regions[0].bbox[1] >= question.bbox[3], name);
  }
});

test('Dance uses the section stimulus separately from a student’s own choreographic choices', () => {
  const tasks = paper('aqagcsedance', 'AQA_8236_2024_JUNE_W');
  const q = name => tasks.find(a => a.part_label === name);
  for (const name of ['1', '2.1', '2.2', '3.1', '3.2', '4', '5.1', '5.2']) {
    assert.match(q(name).context.figures[0].label, /choreography stimulus/);
  }
  assert.ok(!q('6').context.figures);
  assert.ok(!q('2.1').depends_on_question_ids);
  assert.deepEqual(q('2.2').depends_on_question_ids, [q('2.1').question_id]);
  assert.deepEqual(q('3.2').depends_on_question_ids, [q('1').question_id, q('3.1').question_id]);
  assert.deepEqual(q('5.2').depends_on_question_ids, [q('1').question_id]);
  const withdrawn = paper('aqagcsedance', 'AQA_8236_2023_JUNE_W')[0];
  assert.ok(withdrawn.context.required_stimulus_unavailable);
  assert.equal(withdrawn.include_in_custom_pool, false);
});

test('Economics and Dance answers use separate rows and keep the right continuation', () => {
  for (const [bank, id, first, second, pages] of [
    ['aqagcseecon', 'AQA_8136_2023_JUNE_01', '11', '12', [[4], [5]]],
    ['aqagcsedance', 'AQA_8236_2025_JUNE_W', '12.1', '12.2', [[10], [10, 11]]],
  ]) {
    const tasks = paper(bank, id);
    const parts = [first, second].map(label => tasks.find(q => q.part_label === label));
    assert.deepEqual(parts.map(q => q.provenance.scheme_regions.map(r => r.page)), pages);
    assert.ok(parts.every(q => q.scheme_scope === 'part'));
  }
});

test('AQA Economics and Drama keep the shared source on independently selectable questions', () => {
  const reviews = read('tools/boards/common/table-aqa-figures.json');
  let economics = 0, drama = 0;
  for (const [pid, review] of Object.entries(reviews)) {
    const {papers: [p], questions} = read('data/packs/' + review.bank + '/' + pid + '.json');
    const section = pid.startsWith('AQA_8136_');
    const targets = section ? questions.slice(-5) : [questions.find(q =>
      q.question_number === (/SAMPLE/.test(pid) ? '4' : /2020|2025/.test(pid) ? '2' : '3'))];
    for (const q of targets) {
      assert.equal(q.context.figures?.length, review.booklet.areas.length, q.question_id);
      assert.deepEqual(q.provenance.context_regions, review.booklet.areas);
      assert.deepEqual(q.depends_on_question_ids || [], []);
      q.context.figures.forEach((figure, index) => {
        assert.equal(figure.official_url, p.full_paper_pdf_url + '#page=' + review.booklet.areas[index].page);
        assert.match(figure.label, section ? /Section B/ : /Figure 1/);
      });
      if (section) economics++;
      else drama++;
    }
    if (section) {
      assert.equal(targets[0].part_label, '22');
      assert.equal(targets[0].provenance.question_regions.length, 1);
      assert.equal(questions.at(-6).context.figures, undefined);
    }
  }
  assert.deepEqual([economics, drama], [70, 7]);
});

test('PE tables share their stimuli and keep independent exercise and sport answers selectable', () => {
  const tasks = paper('edxpe', 'EDX_1PE0_2023_JUNE_01');
  const [a, b] = tasks.slice(4, 6);
  assert.deepEqual([a.part_label, b.part_label], ['2(a)', '2(b)–(c)']);
  assert.deepEqual([a.marks, b.marks], [2, 4]);
  assert.equal(a.multiple_choice, false);
  assert.deepEqual(b.depends_on_question_ids, [a.question_id]);
  assert.deepEqual(a.provenance.source_regions, b.provenance.source_regions);
  assert.match(b.scheme_source_note, /columns \(b\) and \(c\)/);
  const independent = paper('edxpe', 'EDX_1PE0_2019_JUNE_01').slice(38, 40);
  assert.deepEqual(independent.map(q => q.part_label), ['12(a)', '12(b)']);
  assert.ok(independent.every(q => !q.depends_on_question_ids?.length));
  const heartRate = paper('edxpe', 'EDX_1PE0_2020_NOVEMBER_01')[6];
  assert.equal(heartRate.multiple_choice, true);
  assert.ok(covers(heartRate.provenance.source_regions, 6, .081, .48));
  const [first, second] = paper('edxpe', 'EDX_1PE0_2022_JUNE_01').slice(13, 15);
  assert.ok(covers(first.provenance.scheme_regions, 10, .141, .28));
  assert.ok(covers(second.provenance.scheme_regions, 10, .345, .523));
  assert.equal(new URL(second.provenance.scheme_source_url).hash, '#page=10');
});

test('Statistics marks start in the answer tables and stay clear of modified-paper notes', () => {
  const specs = read('tools/boards/common/table-1st0.json');
  let count = 0;
  for (const [pid, spec] of Object.entries(specs)) {
    const [min, max] = spec.answer_pages;
    for (const q of paper('edxstats', pid)) {
      count++;
      assert.ok(q.provenance.scheme_regions.every(({page}) => page >= min && page <= max), q.question_id);
      assert.ok(!q.multiple_choice, q.question_id);
      assert.ok(!q.preview_text.includes(''), q.question_id);
      assert.ok(q.provenance.source_regions.every(r => r.bbox[1] < .93), q.question_id);
    }
  }
  assert.equal(count, 736);
});

test('Statistics carries data forward without treating an opening A as an answer option', () => {
  const rain = paper('edxstats', 'EDX_1ST0_2020_NOVEMBER_2F');
  assert.equal(rain[3].multiple_choice, false);
  assert.ok(covers(rain[4].provenance.source_regions, 3, .679, .88));
  assert.ok(covers(rain[26].provenance.source_regions, 12, .229, .735));
  const basketball = paper('edxstats', 'EDX_1ST0_2023_JUNE_1F');
  assert.ok(covers(basketball[34].provenance.source_regions, 18, .255, .69));
  assert.ok(covers(basketball[34].provenance.source_regions, 19, .1, .44));
  assert.ok(!basketball[34].depends_on_question_ids?.length);
  const chart = paper('edxstats', 'EDX_1ST0_2022_JUNE_2H');
  assert.ok(covers(chart[23].provenance.source_regions, 14, .224, .55));
  assert.ok(covers(chart[23].provenance.source_regions, 14, .58, .906));
  assert.deepEqual(chart[25].depends_on_question_ids, [chart[24].question_id]);
  const usedCars = paper('edxstats', 'EDX_1ST0_2021_NOVEMBER_1H');
  assert.equal(usedCars[33].part_label, '12(c)(i)–(ii)');
  assert.equal(usedCars[33].marks, 2);
  assert.ok(covers(usedCars[33].provenance.source_regions, 22, .074, .356));
});

test('A printed figure caption travels with the actual image and the data each task cites', () => {
  const tasks = paper('edxpsych', 'EDX_1PS0_2023_JUNE_02');
  for (const q of tasks.slice(3, 6)) assert.ok(covers(q.provenance.source_regions, 4, .073, .29));
  assert.ok(covers(tasks[15].provenance.source_regions, 10, .262, .703));
  const heart = paper('btecappsci', 'BTEC_APPSCI_2024_JANUARY_U5B');
  for (const q of heart.slice(6, 8)) assert.ok(covers(q.provenance.question_regions, 6, .081, .419));
  const wave = paper('btecappsci', 'BTEC_APPSCI_2023_JANUARY_U1P');
  for (const q of [wave[1], wave[3]]) assert.ok(covers(q.provenance.question_regions, 2, .47, .62));
  const sky = paper('edxastro', 'EDX_1AS0_2023_JUNE_01');
  assert.ok(covers(sky[0].provenance.source_regions, 5, .08, .245));
});

test('Psychology students get the axes and brain diagram on the task that asks for them', () => {
  for (const [key, page, top, bottom] of [
    ['2020_NOVEMBER_02_Q04_P14', 8, .15, .631],
    ['2021_NOVEMBER_02_Q05_P14', 9, .45, .842],
    ['2022_JUNE_02_Q02_P07', 7, .14, .541],
    ['2024_JUNE_02_Q04_P10', 7, .36, .793],
    ['2023_JUNE_01_Q01_P01', 2, .20, .43],
    ['2023_JUNE_01_Q01_P02', 2, .20, .43],
  ]) assert.ok(covers(part('edxpsych', 'EDX_1PS0_' + key).source_regions, page, top, bottom), key);
});

test('Psychology marking stops before the next answer in each sitting', () => {
  const first = part('edxpsych', 'EDX_1PS0_2022_JUNE_02_Q01_P01');
  assert.ok(first.scheme_regions.at(-1).bbox[3] < .28, 'Include the final explanation and omit the next heading');
  const review = read('tools/boards/common/table-1ps0.json');
  assert.equal(Object.keys(review).length, 12);
  for (const pid of Object.keys(review)) {
    let last;
    for (const q of paper('edxpsych', pid)) {
      const rows = q.provenance.scheme_regions;
      if (last?.page === rows[0].page) assert.ok(last.bbox[3] <= rows[0].bbox[1] + .00001, q.question_id);
      last = rows.at(-1);
    }
  }
});

const files = readdirSync(new URL('../tools/boards/common/', import.meta.url));
test('Astronomy identification choices carry the correct photograph and the formula sheet has two pages', () => {
  const tasks = paper('edxastro', 'EDX_1AS0_2023_JUNE_02');
  for (const [i, [page, top, end]] of [[5, .25, .54], [5, .59, .927], [6, .11, .41], [6, .54, .91], [7, .1, .427], [7, .5, .82]].entries()) {
    const q = tasks[i];
    assert.equal(q.multiple_choice, true);
    assert.ok(covers(q.provenance.source_regions, page, top, end));
    assert.ok(q.provenance.source_regions.every(r => r.page > 3));
    assert.doesNotMatch(q.preview_text, /Formulae and Data Sheet/);
  }
  for (const [key, n, top, end] of [
    ['2020_NOVEMBER_01_Q01_P03', 4, .18, .508],
    ['2020_NOVEMBER_01_Q10_P32', 30, .08, .35],
    ['2023_JUNE_02_Q04_P12', 14, .1, .84],
    ['2023_JUNE_02_Q05_P17', 18, .47, .74],
    ['2023_JUNE_02_Q05_P17', 19, .1, .45],
    ['2024_JUNE_01_Q05_P21', 12, .12, .46],
    ['2024_JUNE_01_Q09_P37', 26, .34, .82],
  ]) assert.ok(covers(part('edxastro', 'EDX_1AS0_' + key).source_regions, n, top, end), key);
  const sheet = tasks.find(q => q.part_label === '7(b)(ii)');
  assert.deepEqual(sheet.provenance.context_regions.map(r => r.page), [2, 3]);
  assert.equal(sheet.provenance.context_regions[1].rotate_clockwise, true);
  const resources = read('data/papers/EDX_GCSE_ASTRO_1AS0.json');
  for (const p of resources.filter(p => !p.resources_only)) {
    assert.ok(p.assessment_resources.some(r => r.kind === 'formulae_sheet' && r.url.endsWith('#page=2')));
  }
});

test('Music includes the written notes, comparison boxes and all four melodic options', () => {
  for (const [key, n, end] of [
    ['2020_NOVEMBER_03_Q04_P17', 7, .57], ['2021_NOVEMBER_03_Q05_P07', 8, .62],
    ['2022_JUNE_03_Q04_P18', 6, .56], ['2022_JUNE_03_Q06_P29', 9, .61],
    ['2023_JUNE_03_Q01_P07', 3, .46], ['2023_JUNE_03_Q05_P26', 9, .36],
    ['2024_JUNE_03_Q01_P02', 2, .61], ['2024_JUNE_03_Q03_P11', 5, .50],
    ['2024_JUNE_03_Q08_P35', 11, .64], ['2025_JUNE_03_Q05_P23', 6, .67],
  ]) assert.ok(covers(part('edxmusic', 'EDX_1MU0_' + key).source_regions, n, end - .03, end), key);
  assert.ok(paper('edxmusic', 'EDX_1MU0_2022_JUNE_03').find(q => q.part_label === '4(b)').multiple_choice);
});

test('Music uses the correct dictation score and booklet without enabling missing audio', () => {
  const catalogue = read('data/papers/EDX_GCSE_MUSIC_1MU0.json');
  for (const [year, n, pages] of [[2020, 11, 7], [2021, 11, 4], [2022, 11, 4], [2023, 11, 2], [2024, 9, 4], [2025, 8, 3]]) {
    const p = catalogue.find(p => p.year === year);
    const all = paper('edxmusic', p.paper_id);
    const [a, b] = all.filter(q => q.question_number === '7');
    assert.deepEqual(a.context.figures, b.context.figures);
    assert.equal(a.context.figures[0].label, 'Dictation score');
    assert.ok(a.context.figures[0].official_url.endsWith('#page=' + n));
    const last = all.find(q => q.question_number === '9');
    assert.equal(last.context.figures.length, pages);
    if (year === 2020) {
      const source = p.assessment_resources.find(r => r.kind === 'resource_booklet');
      assert.ok(source.url.endsWith('/resource-booklet-paper-3-november-2020.pdf'));
      assert.equal(last.context.figures[0].official_url, source.url + '#page=2');
      assert.equal(last.provenance.insert_source_sha256, 'ea46795ae0b294055c3ac44e29493d55ca594ba9d93ec192b81c56babbffb2a8');
    }
    assert.equal(all.every(q => q.include_in_custom_pool), year < 2023);
    if (year >= 2023) assert.ok(all.every(q => q.context.required_stimulus_unavailable && !q.include_in_custom_pool));
  }
});

test('Each Drama question carries the extract for its play and its own complete marking notes', () => {
  const reviews = read('tools/boards/common/table-1dr0.json');
  let pages = 0, tasks = 0;
  for (const [pid, review] of Object.entries(reviews)) {
    const current = paper(review.bank, pid);
    const owners = new Map();
    for (const q of current) {
      const n = q.question_number;
      if (n === '7') {
        assert.ok(!q.context.figures?.length);
        continue;
      }
      const figures = q.context.figures;
      const areas = review.booklets[n].areas;
      assert.deepEqual(q.provenance.context_regions, areas, q.question_id);
      assert.equal(figures.length, areas.length);
      for (const [j, fig] of figures.entries()) {
        const page = areas[j].page;
        assert.ok(fig.official_url.endsWith('#page=' + page));
        assert.ok(fig.image_url.endsWith('/Booklet_' + page + '.webp'));
        assert.equal(owners.get(page) || n, n);
        owners.set(page, n);
      }
      assert.ok(!q.provenance.source_regions.some(r => r.bbox[1] > .915));
      tasks++;
    }
    pages += owners.size;
  }
  assert.deepEqual([pages, tasks], [157, 240]);
  const tasks3b = paper('edxgcsedrama', 'EDX_1DR0_2024_JUNE_3B');
  assert.deepEqual(tasks3b[0].provenance.context_regions.map(r => r.page), [5, 6, 7, 8, 9]);
  const rows = paper('edxgcsedrama', 'EDX_1DR0_2022_JUNE_3A');
  assert.ok(rows[0].provenance.scheme_regions.at(-1).bbox[3] < .436);
  assert.ok(rows[1].provenance.scheme_regions[0].bbox[1] < .436);
  const continuation = part('edxgcsedrama', 'EDX_1DR0_2025_JUNE_3B_Q07_P31').scheme_regions;
  assert.ok(covers(continuation, 47, .076, .092));
});

test('DT material tables retain all four products, their marking rows and historical attempts', () => {
  const reviews = read('tools/boards/common/table-1dt0.json');
  assert.equal(Object.keys(reviews).length, 34);
  for (const pid of Object.keys(reviews)) {
    const pack = read('data/packs/edxdt/' + pid + '.json');
    const active = pack.questions.filter(q => !q.historical_only);
    assert.deepEqual(pack.papers[0].question_ids, active.map(q => q.question_id));
    assert.equal(active.reduce((sum, q) => sum + q.marks, 0), 100);
    if (pid.includes('2023_JUNE')) {
      const [a, b] = active;
      assert.deepEqual([a.part_label, b.part_label], ['1(a)(i)–(iii)', '1(a)(iv)']);
      assert.deepEqual([a.marks, b.marks], [3, 1]);
      assert.ok(covers(a.provenance.source_regions, 2, .17, .76));
      assert.ok(covers(b.provenance.source_regions, 2, .77, .88));
      assert.equal(b.multiple_choice, false);
      assert.ok(a.provenance.scheme_regions[0].bbox[3] < b.provenance.scheme_regions[0].bbox[1]);
    } else {
      assert.equal(active[0].marks, 4);
      assert.ok(covers(active[0].provenance.source_regions, 2, .18, .89), pid);
      assert.ok(active[0].provenance.scheme_regions[0].bbox[1] < .22);
    }
    if (pid.endsWith('2021_NOVEMBER_1F')) {
      assert.deepEqual(active.slice(0, 3).map(q => [q.part_label, q.marks]), [['1(a)', 4], ['1(b)', 2], ['1(c)', 2]]);
      for (const key of ['Q01_P01', 'Q01_P04']) {
        const q = pack.questions.find(q => q.question_id === pid + '_' + key);
        assert.ok(q.historical_only && !q.include_in_custom_pool);
      }
    }
  }
});

test('DT grids and outline drawings appear on the tasks that require them', () => {
  for (const [key, page, top, bottom] of [
    ['2019_JUNE_1A_Q02_P06', 5, .19, .895],
    ['2019_JUNE_1A_Q04_P14', 10, .25, .911],
    ['2021_NOVEMBER_1D_Q02_P07', 7, .1, .51],
    ['2021_NOVEMBER_1F_Q07_P27', 22, .21, .61],
    ['2023_JUNE_1A_Q07_P26', 23, .11, .73],
    ['2024_JUNE_1A_Q02_P07', 5, .14, .89],
    ['2024_JUNE_1A_Q02_P08', 5, .14, .45],
    ['2024_JUNE_1A_Q05_P17', 15, .37, .8],
  ]) assert.ok(covers(part('edxdt', 'EDX_1DT0_' + key).source_regions, page, top, bottom), key);
  const p = paper('edxdt', 'EDX_1DT0_2024_JUNE_1A');
  assert.ok(!p.find(q => q.part_label === '2(d)(ii)').depends_on_question_ids?.length);
});

test('IT prompts include both response headings for the corresponding comparison', () => {
  for (const [key, page, end] of [
    ['2018_JANUARY_U1_Q02_P06', 6, .45], ['2018_JANUARY_U1_Q02_P09', 8, .44],
    ['2019_JUNE_U1_Q02_P08', 11, .37], ['2020_JANUARY_U1_Q01_P05', 4, .41],
    ['2021_JANUARY_U1_Q01_P06', 5, .4], ['2022_JUNE_U1_Q01_P04', 3, .55],
    ['2023_JUNE_U1_Q02_P06', 6, .42], ['2024_JUNE_U1_Q02_P10', 9, .37],
    ['2024_JUNE_U1_Q03_P14', 15, .4],
  ]) assert.ok(covers(part('btecit', 'BTEC_IT_' + key).question_regions, page, end - .02, end), key);
});

test('Sport anatomy labels are written answers and Figure 1 stays with all four bones', () => {
  const [a, b] = paper('btecsport', 'BTEC_SPORT_2023_JANUARY_U1');
  assert.ok(covers(a.provenance.question_regions, 2, .13, .82));
  assert.equal(a.multiple_choice, false);
  assert.match(b.preview_text, /^\(b\) State/);
  assert.ok(b.provenance.question_regions[0].bbox[1] >= .82);
  for (const q of paper('btecsport', 'BTEC_SPORT_2019_JANUARY_U1')) {
    if (!q.historical_only && ['6', '9'].includes(q.question_number)) assert.equal(q.multiple_choice, false);
  }
});

test('Business retains the forecast, graph and accounts that students must complete', () => {
  for (const [key, page, top, bottom] of [
    ['2017_JUNE_U3_Q09_P11', 10, .19, .84],
    ['2017_JUNE_U3_Q10_P13', 12, .2, .914],
    ['2018_JANUARY_U3_Q09_P11', 15, .12, .854],
    ['2022_JUNE_U3_Q11_P16', 20, .1, .18],
    ['2022_JUNE_U3_Q11_P16', 19, .15, .67],
    ['2023_JUNE_U3_Q10_P12', 12, .37, .42],
    ['2023_JUNE_U3_Q11_P15', 18, .19, .91],
    ['2024_JANUARY_U3_Q10_P10', 12, .12, .83],
    ['2024_JANUARY_U3_Q10_P13', 12, .19, .83],
  ]) assert.ok(covers(part('btecbus', 'BTEC_BUS_' + key).question_regions, page, top, bottom), key);
});

test('The whole of 11(a) is one scored task and only the comparison needs the earlier work', () => {
  for (const session of ['2022_JUNE', '2023_JUNE', '2024_JANUARY']) {
    const tasks = paper('btecbus', 'BTEC_BUS_' + session + '_U3').filter(q => q.question_number === '11');
    assert.equal(tasks[0].part_label, '11(a)');
    assert.equal(tasks[0].marks, session.startsWith('2022') ? 7 : 5);
    if (session.startsWith('2024')) {
      assert.deepEqual(tasks[3].depends_on_question_ids, [tasks[0].question_id]);
      for (const j of [1, 2, 4]) assert.ok(!tasks[j].depends_on_question_ids?.length);
    }
  }
});

test('Computer Science keeps the printed table, grid, flowchart and final trace row', () => {
  for (const [key, page, top, bottom] of [
    ['2023_JUNE_01_Q01_P01', 2, .27, .425],
    ['2023_JUNE_01_Q04_P26', 15, .16, .79],
    ['2023_JUNE_01_Q05_P37', 24, .44, .84],
    ['2025_JUNE_01_Q05_P29', 17, .31, .784],
    ['2025_JUNE_01_Q05_P32', 20, .60, .93],
  ]) assert.ok(covers(part('edxcs', 'EDX_1CP2_' + key).source_regions, page, top, bottom), key);
});

test('Citizenship has the complete extract, options and essay advice before a student answers', () => {
  const p = paper('edxcitizen', 'EDX_1CS0_2023_JUNE_01');
  const source = p.find(q => q.question_number === '2');
  assert.ok(covers(source.provenance.source_regions, 5, .12, .437));
  assert.match(source.preview_text, /Explain the significance/);
  const old = paper('edxcitizen', 'EDX_1CS0_2020_NOVEMBER_01');
  assert.ok(covers(old.find(q => q.part_label === '4(b)').provenance.source_regions, 8, .29, .403));
  assert.ok(covers(old.at(-1).provenance.source_regions, 20, .20, .27));
  let count = 0;
  for (const [pid, review] of Object.entries(read('tools/boards/common/table-1cs0.json'))) {
    const number = pid.endsWith('_01') ? '7' : '2';
    for (const q of paper('edxcitizen', pid)) {
      if (q.question_number !== number) continue;
      const figs = q.context.figures;
      assert.deepEqual(q.provenance.context_regions, review.booklet.areas);
      assert.equal(figs.length, review.booklet.areas.length);
      for (const [i, figure] of figs.entries()) {
        assert.ok(figure.label.startsWith(number === '7' ? 'Source D' : 'Source A'));
        assert.ok(figure.official_url.endsWith('#page=' + review.booklet.areas[i].page));
      }
      count++;
    }
  }
  assert.equal(count, 56);
});

test('PE keeps the answer under the prompt, the figure with its tasks and the last marking line', () => {
  const p23 = paper('eqpe', 'EDUQAS_C550QS_2023_SUMMER_1');
  assert.ok(covers(p23[21].provenance.source_regions, 10, .54, .755));
  assert.ok(covers(p23[21].provenance.scheme_regions, 12, .69, .76), 'Specificity');
  assert.deepEqual(p23[27].depends_on_question_ids, [p23[26].question_id]);
  assert.deepEqual(p23.slice(26, 28).map(q => q.marks), [4, 4]);
  const p24 = paper('eqpe', 'EDUQAS_C550QS_2024_SUMMER_1');
  assert.deepEqual(p24.slice(15, 19).map(q => q.part_label), ['3(a)(i)', '3(a)(ii)', '3(a)(iii)', '3(a)(iv)']);
  for (const q of p24.slice(15, 18)) assert.ok(covers(q.provenance.source_regions, 10, .12, .445));
  assert.ok(covers(p24[32].provenance.source_regions, 17, .53, .829), 'fitness test matching rows');
  assert.doesNotMatch(p24[37].preview_text, /coach When/);
});

test('Applied Science instructions retain the printed equation, missing words, diagrams and rows', () => {
  for (const [key, page, top, bottom] of [
    ['2023_JANUARY_U1B_Q02_P06', 4, .408, .56],
    ['2023_JANUARY_U1C_Q02_P07', 4, .48, .52],
    ['2023_JANUARY_U1P_Q02_P05', 4, .15, .35],
    ['2023_JUNE_U1P_Q01_P04', 3, .53, .742],
    ['2018_JUNE_U5B_Q04_P16', 12, .595, .891],
    ['2018_JUNE_U5C_Q05_P16', 9, .882, .9],
    ['2022_JUNE_U5C_Q03_P18', 11, .58, .645],
    ['2024_JUNE_U5P_Q03_P09', 5, .35, .507],
  ]) assert.ok(covers(part('btecappsci', 'BTEC_APPSCI_' + key).question_regions, page, top, bottom), key);
});

test('The sentence about a longitudinal wave is a written response and belongs to (ii)', () => {
  const [first, second] = paper('btecappsci', 'BTEC_APPSCI_2024_JANUARY_U1P');
  assert.equal(first.multiple_choice, false);
  assert.doesNotMatch(first.preview_text, /longitudinal wave passes/);
  assert.match(second.preview_text, /longitudinal wave passes/);
  assert.ok(covers(second.provenance.question_regions, 2, .408, .45));
  const next = paper('edxpsych', 'EDX_1PS0_2020_NOVEMBER_02').find(q => q.part_label === '3(e)');
  assert.match(next.preview_text, /^\(e\) Becca/);
});

for (const file of files.filter(name => /^table-.*\.json$/.test(name))) {
  test('Published geometry matches the edition and tariff in ' + file, () => {
    for (const [pid, spec] of Object.entries(read('tools/boards/common/' + file))) {
      const questions = new Map(paper(spec.bank, pid).map(q => [q.question_id, q]));
      for (const [key, unit] of Object.entries(spec.units)) {
        const id = pid + '_' + key, q = questions.get(id), pv = q.provenance;
        assert.equal(q.marks, unit.marks, id);
        for (const field of ['preview_text', 'multiple_choice', 'part_label', 'scheme_question_number',
          'depends_on_question_ids', 'primary_spec_points', 'scheme_source_note', 'scheme_scope']) {
          if (field in unit) assert.deepEqual(q[field], unit[field], id);
        }
        if (unit.c) assert.deepEqual(pv.context_regions, unit.c, id);
        assert.equal(pv.question_source_sha256 || pv.question_paper_sha256, spec.qp, id);
        assert.equal(pv.scheme_source_sha256 || pv.mark_scheme_sha256, spec.ms, id);
        if (unit.q) assert.deepEqual(pv.source_regions || pv.question_regions, unit.q, id);
        if (unit.q && /^EDX_1/.test(pid) && pv.question_source_url) {
          assert.equal(new URL(pv.question_source_url).hash, '#page=' + unit.q[0].page, id);
          assert.equal(q.context.full_question_pdf_url, pv.question_source_url, id);
          assert.ok(q.context.official_resources.some(r => r.url === pv.question_source_url), id);
        }
        if (unit.s) assert.deepEqual(pv.part_scheme_regions?.length ? pv.part_scheme_regions : pv.scheme_regions, unit.s, id);
        if (unit.s && /^EDX_1/.test(pid) && pv.scheme_source_url?.includes('#page=')) {
          assert.equal(new URL(pv.scheme_source_url).hash, '#page=' + unit.s[0].page, id);
        }
      }
    }
  });
}

test('GCSE Media provides the printed advertisement or cover without a scored prerequisite', () => {
  const media = id => paper('aqagcsemedia', 'AQA_8572_' + id + '_01');
  for (const [sitting, labels, page] of [
    ['2022_JUNE', ['2'], 2], ['2024_JUNE', ['2'], 2],
    ['2024_JUNE', ['5.2', '5.3', '5.4'], 10], ['2025_JUNE', ['3','4'], 6],
    ['SAMPLE', ['4.2','4.3'], 7],
  ]) {
    for (const label of labels) {
      const q = media(sitting).find(q => (q.part_label || q.question_number) === label);
      assert.equal(q.provenance.context_regions[0].page, page, q.question_id);
      assert.equal(q.context.figures[0].source, 'question_paper');
      assert.ok(q.context.figures[0].official_url.endsWith('#page=' + page));
      assert.ok(!q.depends_on_question_ids?.length);
    }
  }
  const sample = media('SAMPLE');
  for (const [label, marks, pages] of [
    ['3', 8, [7,8]], ['4.1', 2, [9]], ['4.2', 6, [10,11]], ['4.3', 12, [12,13]],
    ['8', 6, [17,18]], ['9', 20, [18,19,20]],
  ]) {
    const q = sample.find(q => (q.part_label || q.question_number) === label);
    assert.equal(q.marks, marks);
    assert.deepEqual(q.provenance.scheme_regions.map(r => r.page), pages);
  }
  assert.ok(sample.at(-2).provenance.scheme_regions.at(-1).bbox[3] <
    sample.at(-1).provenance.scheme_regions[0].bbox[1]);
});

test('A-level Media includes Figure 1 where available and opens the official link page for other editions', () => {
  for (const [sitting, numbers] of [['2020_NOVEMBER_01',['1','2']], ['2021_NOVEMBER_01',['2']], ['2021_NOVEMBER_02',['1']]]) {
    const units = paper('aqaalmedia', 'AQA_7572_' + sitting);
    for (const number of numbers) {
      const q = units.find(item => item.question_number === number);
      assert.ok(q.context.figures?.[0].official_url.endsWith('#page=2'), q.question_id);
      assert.equal(q.provenance.context_regions[0].page, 2);
      assert.ok(!q.depends_on_question_ids?.length);
    }
  }
  for (const sitting of ['2024_JUNE_01','2025_JUNE_01','SAMPLE_01']) {
    const q = paper('aqaalmedia', 'AQA_7572_' + sitting).find(item => item.question_number === '2');
    const link = q.context.official_resources.find(r => r.label.includes('Figure 1'));
    assert.ok(link?.url.endsWith('#page=2'), q.question_id);
    assert.ok(q.context.full_question_pdf_url.endsWith('#page=4'));
    assert.equal(q.include_in_custom_pool, true);
  }
});

test('Ancient History starts at the question heading instead of a number in a level grid', () => {
  const rows = (sitting, suffix) => part('ocrgcseanchist', 'OCR_J198_' + sitting + '_' + suffix).scheme_regions;
  for (const [id, expected] of [['Q01_P03',[9]], ['Q02_P01',[10,11]], ['Q03_P01',[12,13]], ['Q04_P01',[14,15,16]]]) {
    assert.deepEqual(rows('2022_JUNE_21', id).map(r => r.page), expected, id);
  }
  assert.ok(covers(rows('2022_JUNE_12','Q03_P01'),10,.12,.22));
  assert.ok(covers(rows('2022_JUNE_12','Q04_P01'),10,.28,.75));
  assert.ok(covers(rows('2025_JUNE_01','Q16_P03'),42,.125,.18));
  assert.ok(covers(rows('2025_JUNE_01','Q17_P01'),42,.19,.8));
  assert.ok(covers(rows('2023_JUNE_01','Q06_P01'),18,.221,.31));
});

test('Classical Civilisation keeps marks above a reference and starts the new section on its own task', () => {
  const rows = (sitting, ref) => {
    const q = paper('ocrgcseclassciv', 'OCR_J199_' + sitting)
      .find(q => (q.part_label || q.question_number) === ref);
    return q.provenance.scheme_regions;
  };
  assert.ok(covers(rows('2022_JUNE_23','8(b)'),11,.858,.89));
  assert.ok(covers(rows('2022_JUNE_23','14'),20,.82,.862));
  assert.ok(covers(rows('2022_JUNE_23','15(a)'),21,.173,.35));
  assert.equal(rows('2022_JUNE_23','14').at(-1).page, 20);
  assert.equal(rows('2024_JUNE_11','8').at(-1).page, 14);
  assert.ok(covers(rows('2024_JUNE_11','9(a)'),15,.13,.37));
});

test('Classical Civilisation practice retains the correct paper insert and shared introductions', () => {
  const folder = 'data/packs/ocrgcseclassciv/';
  for (const file of readdirSync(new URL('../' + folder, import.meta.url)).filter(f => f.endsWith('.json'))) {
    const {papers: [p], questions} = read(folder + file);
    for (const q of questions) {
      const sources = q.context?.official_resources?.filter(link => link.kind === 'source_booklet') || [];
      assert.equal(sources.length, 1, q.question_id);
      assert.equal(sources[0].url.split('#')[0], p.insert_pdf_url, q.question_id);
      if (/^(OCR_J199_2022_JUNE_22_Q03|OCR_J199_2024_JUNE_21_Q07)_P02$/.test(q.question_id)) {
        assert.ok(q.context.stem_image_url.endsWith(q.question_id.slice(-7, -4) + '_intro.webp'));
      }
    }
  }
});

test('Eduqas GCSE Business and Geography keep the answer options with the instruction', () => {
  for (const [year,season,last] of [[2020,'AUTUMN',.452],[2022,'SUMMER',.273],[2023,'SUMMER',.37]]) {
    const pid = 'EDUQAS_C510QS_' + year + '_' + season + '_1';
    assert.ok(covers(paper('eqbus',pid)[0].provenance.source_regions,2,.157,last),pid);
  }
  for (const [bank,code] of [['eqgeoga','C111QS'],['eqgeogb','C112QS']]) {
    const qs = paper(bank,'EDUQAS_' + code + '_2024_SUMMER_3');
    for (const [pos,pg,top,bottom,re] of [
      [3,5,.132,.283,/Table 1\.5/], [9,9,.678,.809,/grid reference/], [18,14,.594,.732,/projected/],
    ]) {
      assert.ok(covers(qs[pos-1].provenance.source_regions,pg,top,bottom));
      assert.ok(qs[pos].provenance.source_regions[0].bbox[1] > bottom);
      assert.match(qs[pos].preview_text,re);
      assert.doesNotMatch(qs[pos].preview_text,/Tick|Circle/);
    }
  }
});

test('Eduqas reading tasks show the full printed line range above the boxed question number', () => {
  for (const [date,tops] of [
    ['2017_SUMMER',[.242,.310,.414,.533,.719]], ['2018_SUMMER',[.230,.292]],
    ['2019_AUTUMN',[null,null,null,.489]], ['2022_AUTUMN',[null,null,null,.539]],
  ]) {
    const qs = paper('eduqasgcseenglang','EDUQAS_C700QS_' + date + '_U10');
    tops.forEach((top,i) => {
      if (top) assert.ok(qs[i].provenance.source_regions[0].bbox[1] <= top, qs[i].question_id);
    });
  }
  const first = paper('eduqasgcseenglang','EDUQAS_C700QS_2020_AUTUMN_U20')[0];
  assert.ok(first.provenance.source_regions[0].bbox[3] < .276);
});

test('Statistics follow-ups use the previous work once and keep both mark caps', () => {
  for (const [year,first,next,pg,score] of [
    ['2021_NOVEMBER_1F','8(a)','8(b)',9,1], ['2023_JUNE_1H','18(b)(i)','18(b)(ii)',25,2],
  ]) {
    const qs = paper('aqagcsestats','AQA_8382_' + year);
    const a = qs.find(q => q.part_label === first);
    const b = qs.find(q => q.part_label === next);
    assert.deepEqual(b.depends_on_question_ids,[a.question_id]);
    assert.equal(b.marks,score);
    assert.deepEqual(b.provenance.question_regions.map(r => r.page), [pg]);
    assert.ok(covers(b.provenance.question_regions,pg,.0785,.13));
    assert.ok(a.provenance.question_regions.some(r => r.page === pg-1 && r.bbox[3] > .68));
  }
});

test('OCR Geography supplies all three SPaG marks and completes the case study on the last page', () => {
  const pages = (bank, id) => part('ocrgcsegeog' + bank, 'OCR_J38' + (bank === 'a' ? '3_' : '4_') + id).scheme_regions.map(r=>r.page);
  for (const [name,tail] of [
    ['2021_NOVEMBER_02_Q03_U06',[13,14,15]], ['2023_JUNE_01_Q03_U05',[17,18]],
    ['2023_JUNE_02_Q03_U08',[20,21]], ['2024_JUNE_01_Q03_U07',[18,19,20]], ['2025_JUNE_02_Q03_U07',[22,23,24]],
    ['2025_JUNE_03_Q05_U02',[24,25,26,27]],
  ]) assert.deepEqual(pages('a',name).slice(-tail.length),tail);
  assert.deepEqual(pages('b','2023_JUNE_02_Q05_U05'),[23,24,25]);
  assert.deepEqual(pages('b','2024_JUNE_03_Q04'),[25,26,27,28,29]);
  assert.deepEqual(pages('b','2025_JUNE_01_Q05_U06'),[28,29,30,31]);
  const row = part('ocrgcsegeogb','OCR_J384_2025_JUNE_02_Q02_U04');
  assert.ok(covers(row.scheme_regions,15,151,541));
  for (const bank of ['ocrgcsegeoga','ocrgcsegeogb']) {
    for (const file of readdirSync('data/packs/' + bank).filter(n=>n.endsWith('.json'))) {
      const tasks = paper(bank,file.slice(0,-5)).filter(q=>!q.historical_only && [11,15].includes(q.marks));
      assert.equal(tasks.length,1,file);
      assert.match(tasks[0].scheme_source_note,/3 marks for spelling/);
    }
  }
});

test('Only verified Media Studies Figure 1 editions restore the first question and its scheme', () => {
  const catalogue = read('data/papers/AQA_ALEVEL_MEDIA_7572.json');
  for (const [sitting, topic, title, first] of [
    ['2024_JUNE_01','L','Skyfall',4], ['2025_JUNE_01','L','National Trust',4],
    ['SAMPLE_01','L','Fendi',4], ['SAMPLE_02','R','Empire',5],
  ]) {
    const id = 'AQA_7572_' + sitting;
    const {papers:[p],questions} = read('data/packs/aqaalmedia/' + id + '.json');
    const q = questions[0];
    assert.equal(q.question_id,id+'_Q01');
    assert.equal(q.marks,sitting.endsWith('01') ? 8 : 9);
    assert.deepEqual(q.primary_spec_points,['AQA_7572_TF_' + topic]);
    assert.equal(q.provenance.source_regions.at(-1).page,3);
    assert.deepEqual(q.provenance.scheme_regions.map(r=>r.page),[first,first+1]);
    assert.ok(q.context.official_resources.some(r=>r.label.includes(title) && r.url === p.full_paper_pdf_url+'#page=2'));
    assert.deepEqual(p.question_ids,questions.map(q=>q.question_id));
    assert.equal(questions.reduce((sum,q)=>sum+q.marks,0),84);
    assert.ok(questions.every(q=>q.include_in_custom_pool && !q.context.required_stimulus_unavailable));
    for (const row of [p,catalogue.find(c=>c.paper_id===id)]) {
      assert.notEqual(row.coverage_status,'partial');
      assert.equal(row.available_marks ?? row.total_marks,84);
      assert.match(row.practice_coverage_note,/page 2/);
    }
  }
  for (const year of [2022,2023,2024,2025]) {
    for (const code of year < 2024 ? ['01','02'] : ['02']) {
      const id = 'AQA_7572_'+year+'_JUNE_'+code;
      const {papers:[p],questions} = read('data/packs/aqaalmedia/' + id + '.json');
      assert.equal(p.coverage_status,'partial');
      assert.equal(p.available_marks,code==='01' ? 64 : 75);
      assert.equal(p.available_marks,questions.reduce((sum,q)=>sum+(q.context.required_stimulus_unavailable ? 0 : q.marks),0));
      assert.match(p.practice_coverage_note,/Figure 1/);
      assert.equal(questions[0].question_number,'2');
    }
  }
});

test('GCSE Business keeps real carried answers and drops empty strips and the following table header', () => {
  const rows = key => part('ocrgcsebus','OCR_J204_'+key).scheme_regions;
  assert.deepEqual(rows('2021_NOVEMBER_01_Q16_U03').map(r=>r.page),[6]);
  assert.deepEqual(rows('2021_NOVEMBER_01_Q17_U04').map(r=>r.page),[14,15]);
  assert.ok(rows('2021_NOVEMBER_01_Q17_U04').at(-1).bbox[3] >= 77.9);
  assert.ok(rows('2024_JUNE_01_Q17_U05').at(-1).bbox[3] >= 110);
  const closing = rows('2024_JUNE_01_Q17_U06').at(-1);
  assert.equal(closing.page,21);
  assert.ok(closing.bbox[3] > 146 && closing.bbox[3] < 147);
  assert.ok(rows('2024_JUNE_01_Q17_U03').at(-1).bbox[3]>532);
});

test('OCR diagrams extend past the last word without swallowing the next part or repeating the same stem', () => {
  const find = (bank,id) => paper(bank,id.split('_Q')[0]).find(q=>q.question_id===id);
  for (const [bank,id,page,lo,hi,next] of [
    ['ocrgcsemaths','OCR_J560_2020_NOVEMBER_02_Q05_U03',4,329,420,432.5],
    ['ocrgcsemaths','OCR_J560_2021_NOVEMBER_01_Q01_U02',2,309,438,461.5],
    ['ocrgcsemaths','OCR_J560_2024_JUNE_01_Q03_U03',3,406,595,614],
    ['ocrgcsegeogb','OCR_J384_2024_JUNE_01_Q03_U04',9,152,448,461],
    ['ocrgcsegeogb','OCR_J384_2025_JUNE_01_Q01_U01',2,154,313,336],
  ]) {
    const q = find(bank,id);
    const context = q.provenance.context_regions;
    assert.ok(q.context.stem_image_url,id);
    assert.equal(context.length,1,id);
    assert.ok(covers(context,page,lo,hi),id);
    assert.ok(context[0].bbox[3] <= next,id);
  }
  const id = 'OCR_J560_2017_NOVEMBER_03_Q07_U02';
  const q = find('ocrgcsemaths',id);
  assert.deepEqual(q.provenance.context_regions.map(r=>r.page),[6,7]);
  assert.ok(!q.depends_on_question_ids?.length);
  const gradient = find('ocrgcsemaths','OCR_J560_2022_NOVEMBER_03_Q16_U02');
  assert.deepEqual(gradient.depends_on_question_ids,['OCR_J560_2022_NOVEMBER_03_Q16_U01']);
});

test('OCR supplies the graph or measurements to each independent reader and links student-drawn lines', () => {
  const physical = 'OCR_J383_2022_JUNE_03_Q01_U0';
  assert.ok(covers(part('ocrgcsegeoga', physical + 4).source_regions, 2, 530, 758));
  const coast = 'OCR_J384_2025_JUNE_01';
  const questions = paper('ocrgcsegeogb', coast);
  assert.deepEqual(questions.find(q => q.scheme_question_number === '3(c)(ii)').depends_on_question_ids, [coast + '_Q03_U04']);
  assert.ok(covers(part('ocrgcsegeoga', 'OCR_J383_2023_JUNE_03_Q04_U03').context_regions, 10, 217, 474));
  const climate = paper('ocrgcsegeogb', 'OCR_J384_2024_JUNE_01');
  for (const q of climate.filter(q => ['1(a)(ii)', '1(a)(iii)'].includes(q.scheme_question_number))) {
    assert.ok(covers(q.provenance.context_regions, 2, 161, 539));
    assert.equal(q.depends_on_question_ids?.length || 0, 0);
  }
});

test('OCR short commands, fractions, translation vectors and answer boxes survive part boundaries', () => {
  const get = id => part('ocrgcsemaths', 'OCR_J560_' + id);
  const first = paper('ocrgcsemaths', 'OCR_J560_2017_JUNE_02').filter(q => q.scheme_question_number.startsWith('2(a)'));
  assert.equal(first.length, 2);
  for (const q of first) assert.ok(q.provenance.context_regions.length);
  assert.ok(covers(get('2019_JUNE_02_Q03_U02').source_regions, 3, 148, 181));
  const second = get('2019_NOVEMBER_02_Q03_U02');
  assert.equal(second.context_regions.length, 1);
  assert.ok(covers(second.source_regions, 3, 156, 196));
  assert.ok(covers(get('2022_NOVEMBER_01_Q11_U03').source_regions, 8, 612, 677));
  assert.ok(covers(get('2024_JUNE_02_Q20_U01').source_regions, 12, 300, 340));
  assert.ok(covers(part('ocrgcseecon', 'OCR_J205_2024_JUNE_01_Q21_U04').source_regions, 13, 63, 77));
});

test('J560 Foundation practice never assigns a Higher-only topic', () => {
  const spec = read('data/specs/OCR_GCSE_MATHS_J560.json');
  const points = new Map(spec.sections.flatMap(s => s.topics.flatMap(t => t.points.map(p => [p.id, p]))));
  let checked = 0;
  for (const file of readdirSync(new URL('../data/packs/ocrgcsemaths/', import.meta.url))) {
    if (!file.startsWith('OCR_J560_') || !file.endsWith('.json')) continue;
    const pack = read('data/packs/ocrgcsemaths/' + file);
    for (const q of pack.questions) {
      if (q.historical_only || q.tier !== 'Foundation') continue;
      for (const id of q.primary_spec_points) {
        assert.ok(points.get(id)?.tiers.includes(q.tier), q.question_id + ' ' + id);
        checked++;
      }
    }
  }
  assert.ok(checked > 1000);
});

test('J560 topics reflect the calculation, graph or data being assessed', () => {
  const check = (pid, label, ...codes) => {
    const q = paper('ocrgcsemaths', 'OCR_J560_' + pid).find(q => q.scheme_question_number === label);
    assert.deepEqual(q.primary_spec_points, codes.map(code => 'OCR_J560_' + code));
    assert.equal(q.provenance.tag_review, 'source_reviewed');
  };
  check('2024_JUNE_02', '4', 'G9');
  check('2024_NOVEMBER_04', '14(a)', 'S3');
  check('2022_JUNE_05', '7(b)', 'A5');
  check('2017_NOVEMBER_03', '7(a)', 'P1');
  check('2018_JUNE_06', '8(b)', 'A15');
  check('2023_JUNE_06', '3(b)', 'P3');
  check('2025_JUNE_04', '22', 'P9', 'P6');
});

test('AQA A-level Maths marking rows start before the first method mark, even with a centred label', () => {
  const rows = id => part('aqamaths', 'AQA_7357_' + id).scheme_regions;
  assert.ok(covers(rows('2020_NOVEMBER_01_Q14_U03'), 18, .501, .696));
  assert.ok(covers(rows('2021_NOVEMBER_03_Q14_U01'), 17, .116, .51));
  assert.ok(covers(rows('2021_NOVEMBER_03_Q17_U03'), 20, .507, .72));
  assert.ok(covers(rows('2022_JUNE_03_Q18_U01'), 27, .116, .73));
  for (const id of ['2020_NOVEMBER_01_Q04_U01', '2020_NOVEMBER_02_Q07_U01']) {
    const a = rows(id).at(-1);
    const b = rows(id.replace('_U01', '_U02'))[0];
    assert.equal(a.page, b.page);
    assert.ok(a.bbox[3] - b.bbox[1] < .002);
  }
  for (const id of ['2025_JUNE_01_Q14_U01', '2025_JUNE_03_Q18_U02']) {
    const parts = rows(id);
    assert.equal(parts.length, 2);
    assert.ok(parts[1].bbox[3] > .3);
  }
});

test('Edexcel Politics levels end before the next essay heading and publisher address', () => {
  const bank = 'edexcelpolitics';
  for (const id of ['2024_JUNE_01_Q03A_U01', '2024_JUNE_01_Q03B_U01',
    '2023_JUNE_3A_Q03A_U01', '2023_JUNE_3A_Q03C_U01', '2020_OCTOBER_02_Q07B_U01',
    '2020_OCTOBER_3A_Q03C_U01', '2025_JUNE_3B_Q03C_U01']) {
    const v = part(bank, 'EDX_9PL0_' + id);
    assert.ok(v.scheme_regions.every(r => r.bbox[3] - r.bbox[1] > .021), id);
    assert.deepEqual(v.scheme_regions, [...v.scheme_guidance_regions, ...v.scheme_indicative_regions]);
  }
});

test('Shared OCR Physics B information stays with every MCQ including page turns', () => {
  const alreadyShared = paper('ocrphysb', 'OCR_H557_2021_NOVEMBER_01').slice(4, 6);
  for (const q of alreadyShared) {
    assert.ok(covers(q.provenance.context_regions, 4, .08, .45));
    assert.equal(q.context.intros.length, 1);
    assert.ok(!q.context.figures?.length);
  }
  for (const [slot, start, end, page] of [
    ['2018_JUNE_01', 26, 28, 17], ['2020_NOVEMBER_01', 16, 18, 10],
    ['2025_JUNE_01', 10, 12, 6],
  ]) {
    const questions = paper('ocrphysb', 'OCR_H557_' + slot);
    const urls = new Set();
    for (let no = start; no <= end; no++) {
      const q = questions.find(row => +row.question_number === no);
      const [figure] = q.context.figures || [];
      assert.ok(figure?.image_url, q.question_id);
      assert.equal(figure.source, 'question_paper');
      assert.ok(figure.official_url.endsWith('#page=' + page));
      assert.ok(covers(q.provenance.context_regions, page, .08, .3));
      urls.add(figure.image_url);
      assert.ok(!q.depends_on_question_ids?.length);
    }
    assert.equal(urls.size, 1);
  }
});

test('OCR practical graphs have working space and keep the data needed for each calculation', () => {
  const rows = paper('ocrphysb', 'OCR_H557_2023_JUNE_03');
  const [table, plot, gradient] = rows.slice(0, 3);
  assert.ok(covers(plot.provenance.source_regions, 3, .10, .415));
  assert.deepEqual(plot.depends_on_question_ids, [table.question_id]);
  assert.deepEqual(gradient.depends_on_question_ids, [plot.question_id]);
  assert.ok(covers(part('ocrchemb', 'OCR_H433_2021_NOVEMBER_01_Q35_a_ii').source_regions, 29, .081, .89));
  const reagent = paper('ocrchemb', 'OCR_H433_2021_NOVEMBER_01').find(q => q.scheme_question_number === '34(e)(i)');
  assert.ok(reagent && !reagent.depends_on_question_ids?.length);
  for (const [key, page, top, bottom] of [
    ['2019_JUNE_03_Q02_b_iii', 9, .08, .918],
    ['2020_NOVEMBER_03_Q02_b_ii', 8, .08, .739],
    ['2020_NOVEMBER_03_Q02_b_ii', 9, .09, .493],
    ['2021_NOVEMBER_03_Q04_a_iii', 12, .08, .204],
    ['2024_JUNE_03_Q03_b', 11, .08, .91],
    ['2025_JUNE_03_Q04_c_i', 17, .08, .69],
  ]) assert.ok(covers(part('ocrphysb', 'OCR_H557_' + key).source_regions, page, top, bottom), key);
});

test('PE diagrams are present between the instruction and its caption, including shared introductions', () => {
  const rider = part('ocrpe', 'OCR_H555_2021_NOVEMBER_01_Q08_c_i');
  assert.ok(covers(rider.source_regions, 12, .22, .436));
  const jump = paper('ocrpe', 'OCR_H555_2024_JUNE_01').filter(q => q.question_id.includes('_Q07_c_'));
  assert.equal(jump.length, 2);
  for (const q of jump) {
    const fig = q.provenance.context_evidence.find(x => x.image_url.endsWith('/CTX_Q07_c.webp'));
    assert.ok(covers(fig.regions, 9, .11, .24));
    assert.equal(fig.sha256, q.provenance.question_source_sha256);
  }
});

test('Both geology problems on the same map show the map, while the next task is independent', () => {
  const rows = paper('ocrgeology', 'OCR_H414_2023_JUNE_01');
  const image = n => rows.find(row => +row.question_number === n).context.figures?.[0].image_url;
  assert.ok(image(15));
  assert.equal(image(16), image(15));
  assert.equal(image(17), undefined);
});

test('OCR graph, design, formula and statistics questions start with their required information', () => {
  const byId = (bank, pid, key) => paper(bank, pid).find(q => q.question_id === pid + '_' + key);
  const drill = 'OCR_H404_2021_NOVEMBER_01';
  const check = byId('ocrdteng', drill, 'Q02_a_ii');
  assert.deepEqual(check.depends_on_question_ids, [drill + '_Q02_a_i']);
  assert.ok(covers(check.provenance.source_regions, 9, .425, .46));
  const current = byId('ocrphysb', 'OCR_H557_2018_JUNE_02', 'Q06_b');
  assert.ok(covers(current.provenance.context_regions, 15, .106, .119));
  assert.ok(!current.depends_on_question_ids?.length);
  for (const [slug, key, page, top, bottom] of [
    ['ocrdttex', 'H405_2021_NOVEMBER_01_Q02_b_ii', 8, .45, .83],
    ['ocrdttex', 'H405_2023_JUNE_02_Q05_a', 13, .08, .88],
    ['ocrdtprod', 'H406_2024_JUNE_01_Q02_c_i', 8, .08, .53],
    ['ocrdtprod', 'H406_2024_JUNE_01_Q02_c_i', 9, .20, .77],
    ['ocrmatha', 'H240_2024_JUNE_02_Q03_c', 5, .33, .75],
    ['ocrmatha', 'H240_2021_NOVEMBER_02_Q10_b', 8, .33, .50],
  ]) assert.ok(covers(part(slug, 'OCR_' + key).source_regions, page, top, bottom), key);
});

test('Question edges keep the final printed line and exclude adjacent tasks and footers', () => {
  for (const [slug, id, page, low, high] of [
    ['chem', 'OCR_H032_2024_JUNE_01_Q25_c', 21, 374, 376],
    ['chem', 'OCR_H432_2017_JUNE_02_Q21_W', 29, 757, 760],
    ['ocrbiology', 'OCR_H420_2021_NOVEMBER_03_Q05_a', 19, 270, 276],
    ['spanish', 'AQA_7692_2020_AUTUMN_P1_Q07', 14, 374, 376],
    ['aqaphysics', 'AQA_7408_2018_JUNE_3A_Q02_3', 13, 746, 750],
    ['gcseenglit', 'EDUQAS_C720QS_2019_SUMMER_C2_Q31_U01', 20, 804, 807],
    ['aqagcseenglit', 'AQA_8702_SAMPLE_01_Q13_P19', 16, 721, 722.6],
  ]) {
    const evidence = part(slug, id);
    const last = (evidence.source_regions || evidence.question_regions).at(-1);
    assert.equal(last.page, page);
    const bottom = last.bbox[3] * 842;
    assert.ok(bottom >= low && bottom <= high, id);
  }
  const first = part('psychology', 'AQA_7182_SAMPLE2_03_Q17_P00').source_regions[0];
  assert.equal(first.page, 7);
  assert.ok(first.bbox[1] * 842 >= 630.6 && first.bbox[1] * 842 <= 631.25);
});

test('The October AS Physics marking examples stay with (a)(i) and (a)(ii)', () => {
  const s = n => part('physics', 'EDX_8PH0_2021_OCTOBER_01_Q14_U0' + n).part_scheme_regions;
  assert.ok(covers(s(1), 14, .19, .235));
  assert.ok(covers(s(2), 14, .24, .445));
  assert.equal(s(2).at(-1).bbox[3], s(3).at(-1).bbox[1]);
  assert.equal(part('physics', 'EDX_8PH0_2020_OCTOBER_01_Q14_U01').scheme_regions.at(-1).page, 17);
});

test('The graph and its rubric in Biology start at the question header', () => {
  const s = n => part('biology', 'EDX_8BN0_2022_JUNE_01_Q02_U0' + n).part_scheme_regions;
  assert.ok(covers(s(2), 6, .31, .72));
  assert.equal(s(1).at(-1).bbox[3], s(2)[0].bbox[1]);
  assert.ok(covers(part('biology', 'EDX_9BN0_2021_NOVEMBER_01_Q03_U03').part_scheme_regions, 9, .57, .8));
});

test('International GCSE Maths starts with the entire answer including working above the number', () => {
  const s = k => part('edxigmaths', 'EDX_4MA1_2019_JUNE_1FR_Q' + k);
  const bottom = s('14_U02').part_scheme_regions.at(-1).bbox[3];
  assert.ok(bottom < .354);
  assert.equal(bottom, s('14_U01').scheme_regions.at(-1).bbox[3]);
  assert.equal(s('15_U01').scheme_regions[0].bbox[1], bottom);
  assert.equal(s('15_U01').scheme_regions.at(-1).page, 10);
  assert.ok(covers(part('edxigmaths', 'EDX_4MA1_2019_JUNE_1H_Q20_U01').scheme_regions, 20, .153, .21));
});

test('GCSE Maths keeps the whole elevation diagram and excludes the previous answer', () => {
  const s = k => part('gcsemaths', 'EDX_1MA1_' + k + '_U01').scheme_regions;
  assert.ok(covers(s('2022_NOVEMBER_2F_Q19'), 11, .18, .29));
  assert.ok(covers(s('2022_NOVEMBER_2H_Q02'), 6, .45, .57));
  assert.ok(s('2019_JUNE_2F_Q04')[0].bbox[1] > .314);
});

test('Further Maths keeps justification and follow-through notes in the correct part', () => {
  for (const [id, num, page, y] of [
    ['8FM0_2020_AUTUMN_01_Q02', 1, 9, .215],
    ['8FM0_2025_JUNE_23_Q01', 2, 6, .6613],
    ['9FM0_2019_JUNE_P4B_Q01', 2, 5, .6694],
    ['9FM0_2020_AUTUMN_P3B_Q07', 2, 11, .8369],
    ['9FM0_2021_AUTUMN_P4B_Q06', 1, 10, .7532],
  ]) {
    const rows = i => part('fmaths', 'EDX_' + id + '_U0' + i).part_scheme_regions.filter(r => r.page === page);
    const atLine = (r, index) => Math.abs(r.bbox[index] - y) < .0003;
    assert.ok(rows(num).some(r => atLine(r, 3)), id);
    assert.ok(rows(num + 1).some(r => atLine(r, 1)), id);
  }
});

test('The printed network covers both three-mark parts, with separate method notes', () => {
  const qs = paper('fmaths', 'EDX_8FM0_2018_JUNE_27').filter(q => q.question_number === '3');
  const [a,b,c] = qs.map(q => q.provenance.part_scheme_regions);
  assert.deepEqual(qs.slice(0, 2).map(q => q.marks), [3, 3]);
  assert.ok(covers(a, 9, .08, .4));
  assert.deepEqual(a[0], b[0]);
  assert.ok(a[1].page === 10 && b[1].bbox[1] > a[1].bbox[1]);
  assert.ok(!covers(c, 9, .13, .29));
});

test('Later rows do not include a partial matrix or the first answer inside a header', () => {
  const m = part('fmaths', 'EDX_9FM0_2019_JUNE_P4D_Q01_U02').part_scheme_regions;
  assert.ok(m[0].bbox[3] < .1);
  const eq = part('edxigfpm', 'EDX_4PM1_2025_JUNE_02_Q10_U01');
  assert.ok(covers(eq.scheme_regions, 27, .16, .398));
});

test('AQA Further Maths keeps centred rows intact, from the first line of the instruction', () => {
  const regions = (pid, k) => part('aqaalfmath', 'AQA_7367_' + pid + '_Q' + k).scheme_regions;
  const core = k => regions('2020_NOVEMBER_01', k);
  const discrete = k => regions('2019_JUNE_3D', k);
  assert.ok(covers(core('06_U03'), 9, .39, .60));
  assert.ok(covers(core('10_U01'), 14, .2, .71));
  assert.equal(core('10_U01').at(-1).bbox[3], core('10_U02')[0].bbox[1]);
  assert.ok(covers(discrete('04_U03'), 7, .51, .56));
  assert.equal(discrete('05_U01').at(-1).page, 8);
  assert.ok(covers(discrete('05_U02'), 9, .108, .23));
  assert.equal(discrete('07_U03').at(-1).page, 12);
  assert.ok(covers(discrete('08_U04'), 15, .11, .56));
});

test('AQA Level 2 Further Maths keeps both alternatives for 1(b) and excludes surrounding answers', () => {
  const s = (paperId, key) => part('aqagcsefmath', 'AQA_8365_' + paperId + '_Q' + key).scheme_regions;
  const b = s('2023_JUNE_01', '01_P02');
  assert.deepEqual(b.map(r => r.page), [5]);
  assert.ok(b[0].bbox[1] > .39 && covers(b, 5, .4, .92));
  const a = s('2025_JUNE_01', '18_P21');
  assert.deepEqual(a.map(r => r.page), [23]);
  assert.ok(a[0].bbox[1] > .54 && covers(a, 23, .56, .75));
  assert.equal(s('SAMPLE_02', '16_P23').at(-1).page, 10);
  assert.ok(covers(s('SAMPLE_02', '17_P24'), 11, .18, .39));
  assert.deepEqual(s('2023_JUNE_01', '02_P03').map(r => r.page), [6]);
});

test('OCR Maths A keeps the main method, alternatives and worked continuations', () => {
  const scheme = suffix => part('ocrmatha', 'OCR_H240_' + suffix).scheme_regions;
  const logs = scheme('2023_JUNE_03_Q01_W');
  assert.ok(covers(logs, 9, .25, .89));
  assert.ok(covers(logs, 10, .11, .56));
  assert.ok(covers(scheme('2023_JUNE_02_Q10_W'), 23, .125, .85));
  assert.ok(covers(scheme('2022_JUNE_02_Q13_b'), 26, .14, .82));
  assert.ok(covers(scheme('2025_JUNE_02_Q08_W'), 20, .09, .82));
});

test('OCR appendices and MEI marking instructions follow their printed question references', () => {
  const pages = key => part('ocrmatha', 'OCR_H240_2025_JUNE_01_Q' + key).scheme_regions.map(r => r.page);
  assert.equal(pages('12_b').at(-1), 32);
  for (const [key, p] of [['05_b_ii', 33], ['05_c', 34], ['11_b', 35]]) assert.equal(pages(key).at(-1), p);
  const questions = paper('ocrmei', 'OCR_H640_2024_JUNE_03');
  assert.equal(questions.length, 28);
  for (const q of questions) {
    const s = q.provenance.scheme_regions;
    assert.ok(s[0].page < 28 && s.at(-1).page >= 28 && s.at(-1).page <= 32, q.question_id);
  }
  for (const key of ['a', 'b']) {
    const scheme = part('ocrmei', 'OCR_H640_2019_JUNE_01_Q12_' + key).scheme_regions;
    assert.ok(covers(scheme, 16, .13, .33));
    assert.ok(scheme.some(z => z.page === 16 && z.bbox[1] > .34));
  }
});

test('Statistics specimens show the matching letter and the full method', () => {
  const f = paper('aqagcsestats', 'AQA_8382_SAMPLE_1F').filter(q => q.part_label?.startsWith('7('));
  assert.equal(f.length, 6);
  let end = 0;
  for (const q of f) {
    assert.equal(q.scheme_scope, 'part');
    assert.equal(q.scheme_question_number, q.part_label);
    const z = q.provenance.scheme_regions;
    assert.deepEqual(z.map(r => r.page), [8]);
    assert.ok(z[0].bbox[1] > end);
    end = z[0].bbox[3];
  }
  assert.ok(end < .65);
  const s = key => part('aqagcsestats', 'AQA_8382_' + key).scheme_regions;
  assert.ok(covers(s('SAMPLE_1H_Q07_P13'), 7, .164, .34));
  assert.ok(covers(s('2020_NOVEMBER_2H_Q09_P27'), 21, .11, .89));
  assert.deepEqual(s('2020_NOVEMBER_2H_Q05_P08').map(z => z.page), [5]);
  const second = s('2024_JUNE_1H_Q05_P12');
  assert.deepEqual(second.map(z => z.page), [9]);
  assert.ok(second[0].bbox[1] > .5);
});

test('The last mark, continuation guidance and next alternative method are separated', () => {
  const stats = paper('aqagcsestats', 'AQA_8382_2025_JUNE_1H');
  const s = label => stats.find(q => q.part_label === label).provenance.scheme_regions;
  assert.deepEqual(s('8').map(r => r.page), [13]);
  assert.ok(covers(s('9'), 14, .135, .8));
  assert.ok(covers(s('9'), 15, .124, .36));
  assert.ok(covers(s('18(c)'), 32, .14, .53));
  assert.ok(covers(part('aqagcsestats', 'AQA_8382_2025_JUNE_2H_Q15_P44').scheme_regions, 30, .105, .85));
  const q10 = part('aqagcsefmath', 'AQA_8365_SAMPLE_01_Q10_P12').scheme_regions;
  assert.ok(covers(q10, 10, .097, .275));
});

test('Statistics diagrams and the final Further Maths award survive the page break', () => {
  const stats = (pid, key) => part('aqagcsestats', 'AQA_8382_' + pid + '_Q' + key).scheme_regions;
  assert.ok(covers(stats('2020_NOVEMBER_2H','12_P41'), 30, .108, .51));
  assert.ok(covers(stats('2022_JUNE_1H','10_P20'), 16, .4, .65));
  assert.ok(covers(stats('2023_JUNE_1H','18_P43'), 34, .7, .925));
  assert.ok(covers(stats('SAMPLE_2H','13_P35'), 16, .15, .5));
  assert.ok(covers(part('aqagcsefmath','AQA_8365_2023_JUNE_01_Q16_P20').scheme_regions, 22, .14, .565));
  assert.ok(covers(part('aqagcsefmath','AQA_8365_2024_JUNE_01_Q09_P09').scheme_regions, 10, .55, .8));
});

test('Science answers include continuation tables, level descriptors and alternative calculations', () => {
  const s = (bank, key) => part(bank, 'AQA_' + key).scheme_regions;
  assert.ok(covers(s('aqabiology', '7402_2023_JUNE_03_Q03_3'), 11, .11, .85));
  assert.ok(covers(s('aqachem', '7405_2018_JUNE_02_Q03_5'), 16, .13, .56));
  assert.ok(covers(s('aqachem', '7405_2025_JUNE_02_Q07_2'), 30, .14, .61));
  assert.ok(covers(s('aqaphysics', '7408_2025_JUNE_01_Q02_4'), 11, .18, .52));
  assert.ok(covers(s('aqaphysics', '7408_2020_NOVEMBER_3A_Q03_2'), 17, .68, .85));
  assert.ok(covers(s('aqagcsechem', '8462_2024_JUNE_2F_Q08_5'), 25, .12, .54));
  assert.ok(covers(s('aqagcsephysics', '8463_2020_NOVEMBER_2H_Q06_6'), 18, .11, .9));
  assert.ok(covers(s('aqatrilogy', '8464_2024_JUNE_B2F_Q03_8'), 18, .12, .35));
  assert.ok(covers(s('aqasynergy', '8465_SAMPLE_2H_Q06_3'), 15, .11, .42));
});

test('Pearson Further Pure Maths keeps the marking notes after the last total', () => {
  const pv = suffix => part('edxigfpm', 'EDX_4PM1_' + suffix);
  const pages = s => [...new Set(s.map(z => z.page))];
  const c = pv('2021_JUNE_01_Q11_U03');
  assert.deepEqual(pages(c.scheme_regions).slice(-3), [26, 27, 28]);
  assert.ok(covers(c.part_scheme_regions, 28, .1, .42));
  const a = pv('2021_JUNE_01_Q11_U01');
  assert.equal(a.part_scheme_regions.at(-1).page, 26);
  assert.ok(a.part_scheme_regions.at(-1).bbox[3] < .22);
  const last = pv('2024_JUNE_01_Q10_U03');
  assert.ok(covers(last.part_scheme_regions, 29, .09, .32));
  assert.ok(covers(last.part_scheme_regions, 31, .09, .9));
  assert.ok(!pages(last.part_scheme_regions).includes(30));
  assert.ok(covers(pv('2025_NOVEMBER_02_Q11_U02').part_scheme_regions, 37, .09, .82));
});

test('AQA science keeps diagrams after a gap and shares them with independently selectable parts', () => {
  const bio = part('aqagcsebio', 'AQA_8461_2018_JUNE_1H_Q01_6');
  assert.ok(covers(bio.context_regions, 4, .46, .908));
  assert.equal(bio.source_regions[0].page, 5);
  for (const n of [4, 5]) {
    const alloy = part('aqagcsechem', 'AQA_8462_SAMPLE_1F_Q01_' + n);
    assert.ok(covers(alloy.context_regions, 4, .17, .303));
    assert.ok(alloy.context_regions.filter(r => r.page === 4).every(r => r.bbox[3] < .38));
  }
  for (const n of [5, 6]) {
    const circuits = part('aqagcsephysics', 'AQA_8463_2019_JUNE_1F_Q07_' + n);
    assert.ok(covers(circuits.context_regions, 22, .18, .383));
  }
  const rays = part('aqagcsephysics', 'AQA_8463_2019_JUNE_2H_Q01_2');
  assert.ok(covers(rays.source_regions, 2, .69, .869));
  const field = part('aqagcsephysics', 'AQA_8463_SAMPLE_1H_Q06_2');
  assert.ok(covers(field.source_regions, 13, .17, .59));
  const logic = part('aqaphysics', 'AQA_7408_2025_JUNE_3BE_Q01_2');
  assert.ok(covers(logic.source_regions, 3, .612, .79));
  const chem = part('aqachem', 'AQA_7405_2025_JUNE_02_Q01_1');
  assert.ok(covers(chem.context_regions, 2, .16, .33));
  const transformer = part('aqasynergy', 'AQA_8465_SAMPLE_3F_Q06_5');
  assert.ok(covers(transformer.context_regions, 22, .20, .36));
});

test('OCR specimen chemistry and computing retain isolated printed structures, trees and maps', () => {
  const tree = part('cs', 'OCR_H446_SAMPLE_01_Q01_b');
  assert.ok(covers(tree.source_regions, 2, .55, .856));
  const flights = part('cs', 'OCR_H446_SAMPLE_01_Q02_a');
  assert.ok(covers(flights.context_evidence[0].regions, 5, .16, .672));
  for (const [id, page, top, bottom] of [
    ['H032_SAMPLE_01_Q17_W', 8, .11, .228],
    ['H432_SAMPLE_02_Q12_W', 8, .12, .25],
    ['H432_SAMPLE_02_Q15_W', 11, .115, .25],
  ]) assert.ok(covers(part('chem', 'OCR_' + id).source_regions, page, top, bottom), id);
  const nested = part('chem', 'OCR_H432_SAMPLE_02_Q16_c_iii').context_evidence;
  assert.deepEqual(nested.map(item => item.image_url.split('/').at(-1)), ['CTX_Q16.webp', 'CTX_Q16_c.webp']);
  assert.ok(covers(nested[0].regions, 13, .19, .274));
  assert.ok(nested[1].regions.at(-1).bbox[3] < .43);
  const unit = part('chem', 'OCR_H032_SAMPLE_02_Q02_a_ii');
  const repeat = unit.context_evidence.find(item => item.image_url.endsWith('/CTX_Q02_a.webp'));
  assert.ok(covers(repeat.regions, 5, .20, .312));
  assert.ok(repeat.regions.at(-1).bbox[3] < .328);
});

test('a specimen watermark cannot carry the next scored task into a shared introduction', () => {
  const unit = part('cs', 'OCR_H446_SAMPLE_02_Q01_a');
  const intro = unit.context_evidence.find(item => item.image_url.endsWith('/CTX_Q01.webp'));
  assert.ok(intro.regions.at(-1).bbox[3] <= unit.source_regions[0].bbox[1]);
  const prefix = 'OCR_H432_SAMPLE_01';
  const [first, second] = paper('chem', prefix).filter(q => q.question_id.startsWith(prefix + '_Q19_c_'));
  assert.ok(first.provenance.context_evidence[0].regions.at(-1).bbox[3] < .342);
  assert.ok(covers(first.provenance.source_regions, 19, .38, .785));
  assert.ok(covers(second.provenance.context_regions, 19, .38, .785));
  assert.ok(second.context.figures[0].label.includes('Born'));
  assert.ok(!second.depends_on_question_ids?.length);
});

test('OCR specimen kinetics uses k from 17(a)(i) and leaves the temperature graph independent', () => {
  const id = 'OCR_H432_SAMPLE_01_Q17_';
  const units = paper('chem', 'OCR_H432_SAMPLE_01');
  const get = key => units.find(q => q.question_id === id + key);
  assert.deepEqual(get('a_ii').depends_on_question_ids, [id + 'a_i']);
  assert.ok(!get('b').depends_on_question_ids?.length);
  assert.deepEqual(get('b').context.intros, get('a_i').context.intros);
  assert.equal(get('b').context.stem_image_url, undefined);
});

test('Pearson Design and Technology keeps the drawing, flowchart and chart in the matching mark row', () => {
  for (const route of 'ABCDEF') {
    const pid = 'EDX_1DT0_2024_JUNE_1' + route;
    const rows = paper('edxdt', pid);
    assert.ok(covers(rows.find(q => q.part_label === '2(d)(ii)').provenance.scheme_regions, 10, .49, .69));
    assert.ok(rows.find(q => q.part_label === '2(d)(i)').provenance.scheme_regions.at(-1).bbox[3] < .42);
  }
  for (const route of 'ADEF') {
    const ref = 'EDX_1DT0_2019_JUNE_1' + route + '_Q04_P14';
    assert.ok(covers(part('edxdt', ref).scheme_regions, 12, .28, .718));
  }
  for (const [code, page, start, end] of [
    ['2023_JUNE_1A_Q07_P26', 23, .414, .858],
    ['2020_NOVEMBER_1B_Q05_P15', 14, .085, .61],
    ['2022_JUNE_1C_Q05_P16', 14, .46, .966],
    ['2025_JUNE_1F_Q06_P19', 19, .39, .65],
  ]) assert.ok(covers(part('edxdt', 'EDX_1DT0_' + code).scheme_regions, page, start, end), code);
});

test('AQA Product Design keeps distinct tariffs and retires combined cards without changing saved marks', () => {
  for (const [paperId, old, expected] of [
    ['2020_NOVEMBER_01', '11', [['11', 6], ['12.1', 4], ['12.2', 2]]],
    ['2021_NOVEMBER_02', '11', [['11.1', 3], ['11.2', 3], ['12.1', 2], ['12.2', 2]]],
    ['2022_JUNE_01', '04', [['04', 9], ['05.1', 1], ['05.2', 2]]],
    ['2023_JUNE_02', '15', [['15', 6], ['16.1', 2], ['16.2', 1]]],
    ['2024_JUNE_01', '18', [['18', 9], ['19.1', 1], ['19.2', 1], ['19.3', 1]]],
  ]) {
    const pid = 'AQA_7552_' + paperId;
    const rows = paper('aqaaldt', pid);
    const original = rows.find(q => q.question_id === pid + '_Q' + old);
    assert.ok(original.historical_only && !original.include_in_custom_pool, pid);
    assert.equal(original.marks, expected.reduce((m, [, marks]) => m + marks, 0));
    const active = rows.filter(q => !q.historical_only);
    const names = new Set(expected.map(([label]) => label));
    assert.deepEqual(active.filter(q => names.has(q.scheme_question_number))
      .map(q => [q.scheme_question_number, q.marks]), expected);
  }
});
test('Product Design standalone tasks keep printed data and drawing fields without a preceding answer', () => {
  const get = (pid, ref) => paper('aqaaldt', 'AQA_7552_' + pid)
    .find(q => !q.historical_only && q.scheme_question_number === ref);
  const graph = get('2020_NOVEMBER_01', '12.1');
  assert.ok(covers(graph.provenance.scheme_regions, 18, .63, .908));
  const share = get('2020_NOVEMBER_01', '12.2');
  assert.ok(covers(share.provenance.context_regions, 14, .2, .82));
  assert.ok(!share.depends_on_question_ids?.length);
  const ink = get('2021_NOVEMBER_02', '11.2');
  const fact = ink.provenance.context_regions.at(-1);
  assert.equal(fact.page, 12);
  assert.ok(fact.bbox[0] > .28 && fact.bbox[2] < .8 && fact.bbox[3] > .71);
  assert.ok(!ink.depends_on_question_ids?.length);
  const price = get('2024_JUNE_01', '05.2');
  assert.deepEqual(price.depends_on_question_ids, [get('2024_JUNE_01', '05.1').question_id]);
  assert.deepEqual(get('2024_JUNE_01', '07.2').depends_on_question_ids, [get('2024_JUNE_01', '07.1').question_id]);
  const packaging = get('2023_JUNE_02', '13.2');
  assert.ok(covers(packaging.provenance.context_regions, 16, .14, .63));
  assert.ok(!packaging.depends_on_question_ids?.length);
  const waste = get('2021_NOVEMBER_01', '12');
  assert.ok(covers(waste.provenance.source_regions, 14, .44, .53));
  assert.ok(!get('2021_NOVEMBER_01', '13').context.stem_image_url);
  const cumulative = get('2021_NOVEMBER_01', '15');
  assert.ok(covers(cumulative.provenance.source_regions, 19, .16, .85));
});

test('Synergy answer labels, equations and steps belong to the correct part', () => {
  const v = suffix => part('aqasynergy', 'AQA_8465_' + suffix);
  const equation = v('2022_JUNE_3H_Q06_5');
  assert.ok(covers(equation.source_regions, 21, .515, .54));
  for (const id of ['1', '2', '3']) {
    const follow = v('2022_JUNE_3H_Q07_' + id);
    assert.ok(follow.context_regions.some(a => a.page === 22));
    assert.ok(follow.context_regions.every(a => a.page !== 21));
  }
  assert.ok(covers(v('2023_JUNE_2F_Q06_4').source_regions, 34, .215, .418));
  assert.ok(v('2023_JUNE_2F_Q06_5').context_regions.every(a => a.page !== 34));
  assert.ok(covers(v('2024_JUNE_4H_Q09_1').source_regions, 33, .7, .82));
  assert.ok(covers(v('2022_JUNE_2F_Q04_7').source_regions, 22, .882, .895));
  const lake = v('2021_NOVEMBER_1F_Q09_4').context_regions.find(a => a.page === 40);
  assert.ok(lake.bbox[1] > .3 && lake.bbox[1] < .37 && lake.bbox[3] > .79);
  assert.ok(!v('2021_NOVEMBER_1F_Q03_2').context_regions.some(a => a.page === 11 && a.bbox[1] > .5));
});

test('AQA equations, direction and calculated answer formats stay below their own prompts', () => {
  for (const [bank, ref, next, page, top, bottom] of [
    ['aqagcsebio', '8461_2023_JUNE_1F_Q03_1', 2, 10, .33, .355],
    ['aqagcsechem', '8462_2020_NOVEMBER_1H_Q06_3', 4, 17, .24, .266],
    ['aqagcsechem', '8462_2021_NOVEMBER_1F_Q05_3', 4, 19, .635, .66],
    ['aqagcsechem', '8462_2022_JUNE_2F_Q06_1', 2, 26, .745, .771],
    ['aqagcsephysics', '8463_SAMPLE_1F_Q06_3', 4, 18, .688, .727],
    ['aqagcsephysics', '8463_SAMPLE_2H_Q08_2', 3, 23, .87, .88]
  ]) {
    assert.ok(covers(part(bank, 'AQA_' + ref).source_regions, page, top, bottom), ref);
    const after = part(bank, 'AQA_' + ref.slice(0, -1) + next).context_regions;
    assert.ok(after.length && after.every(a => a.page !== page || a.bbox[3] < top), ref);
  }
  const cube = part('aqasynergy', 'AQA_8465_2023_JUNE_1F_Q05_4');
  assert.ok(covers(cube.source_regions, 23, .49, .794));
  const scale = part('aqasynergy', 'AQA_8465_2025_JUNE_3F_Q10_1');
  assert.ok(covers(scale.source_regions, 44, .486, .505));
});

test('PE shared introductions follow the printed parent and worked graphs remain visible', () => {
  const get = ref => part('aqagcsepe', 'AQA_8582_' + ref);
  const ms = ref => get(ref).scheme_regions;
  assert.equal(ms('2022_JUNE_01_Q06_2').at(-1).page, 5);
  assert.ok(covers(ms('2022_JUNE_01_Q07_2'), 6, .15, .44));
  assert.ok(ms('2022_JUNE_01_Q12_2').at(-1).bbox[3] < .48);
  assert.ok(covers(ms('2022_JUNE_01_Q13_3'), 14, .52, .86));
  assert.match(get('2022_JUNE_01_Q13_3').scheme_source_url, /#page=14$/);
  const race = ms('2023_JUNE_01_Q10_1');
  assert.ok(covers(race, 8, .13, .43) && covers(race, 9, .35, .885));
  assert.ok(covers(ms('2022_JUNE_02_Q13_1'), 16, .58, .936));
  assert.ok(covers(ms('2025_JUNE_01_Q24_1'), 22, .13, .75));
  assert.ok(covers(ms('2025_JUNE_02_Q06'), 5, .37, .59));
  assert.ok(covers(get('2024_JUNE_02_Q09_2').source_regions, 7, .431, .74));
});

test('Economics tables, graph paper, pie charts and response choices stay with their own task', () => {
  const qp = ref => part('aqagcseecon', 'AQA_8136_' + ref).question_regions;
  assert.ok(covers(qp('2020_NOVEMBER_01_Q20_P22'), 12, .17, .607));
  assert.ok(covers(qp('2021_NOVEMBER_02_Q20_P22'), 11, .21, .52));
  assert.ok(covers(qp('2024_JUNE_01_Q20_P22'), 13, .17, .79));
  const spending = qp('2025_JUNE_02_Q20_P22');
  assert.ok(covers(spending, 14, .13, .58) && covers(spending, 15, .08, .48));
  assert.deepEqual(qp('2025_JUNE_02_Q21_P23').map(a => a.page), [16]);
  assert.ok(covers(qp('2022_JUNE_02_Q14_P14'), 8, .57, .63));
  assert.ok(covers(qp('2024_JUNE_02_Q23_P25'), 16, .33, .41));
});

test('Business retains the Boston Matrix, all four options, and both break-even charts', () => {
  const boston = paper('aqabus', 'AQA_8132_2020_AUTUMN_P2').find(q => q.scheme_question_number === '1.4');
  assert.equal(boston.multiple_choice, true);
  assert.ok(covers(boston.provenance.source_regions, 3, .365, .852));
  for (const [year, bottom] of [['2020_AUTUMN', .502], ['2025_JUNE', .453]]) {
    const p = part('aqabus', 'AQA_8132_' + year + '_P2_Q01_P11');
    assert.ok(covers(p.source_regions, 6, .13, bottom));
  }
});

test('Archived A-level maths schemes include the printed solution below the last assessment row', () => {
  const web = part('aqamaths', 'AQA_7357_2019_JUNE_01_Q07_U05').scheme_regions;
  assert.ok(web.some(r => r.page === 11 && r.bbox[2] >= .93 && r.bbox[3] >= .9));
  const discrete = ref => part('aqaalfmath', 'AQA_7367_' + ref).scheme_regions;
  assert.ok(covers(discrete('2019_JUNE_3D_Q04_U01'), 7, .113, .27));
  assert.ok(covers(discrete('2019_JUNE_3D_Q07_U03'), 12, .469, .81));
  assert.ok(covers(discrete('2020_NOVEMBER_3D_Q07_U01'), 13, .136, .477));
  assert.ok(covers(discrete('2023_JUNE_3D_Q07_U03'), 13, .094, .406));
  const a = part('aqaalfmath', 'AQA_7367_2021_NOVEMBER_3M_Q07_U01');
  const b = part('aqaalfmath', 'AQA_7367_2021_NOVEMBER_3M_Q07_U02');
  assert.ok(covers(a.source_regions, 10, .66, .793));
  assert.deepEqual(a.context_regions, b.context_regions);
});

test('Reviewed Further Maths prompts, diagrams and supplied results survive a rebuild', () => {
  const records = read('tools/boards/aqa/further-maths-prompts.json');
  for (const [pid, review] of Object.entries(records)) {
    const rows = paper('aqaalfmath', pid);
    const images = read('data/aqaalfmath-assets/' + pid + '.json').assets;
    const url = item => 'assets/aqaalfmath/' + pid + '/' + item.name;
    for (const [key, rule] of Object.entries(review.units)) {
      const id = pid + '_' + key;
      const q = rows.find(q => q.question_id === id);
      const v = q.provenance;
      assert.equal(v.question_source_sha256, review.qp, id);
      assert.equal(v.scheme_source_sha256, review.ms, id);
      assert.deepEqual(v.original_parts, [rule.label], id);
      assert.equal(q.marks, rule.marks, id);
      if (rule.after) assert.deepEqual(q.depends_on_question_ids, rule.after.map(k => pid + '_' + k), id);
      if (rule.prompt) {
        assert.deepEqual(v.source_regions, rule.prompt.areas, id);
        assert.equal(q.content.question_image_url, url(rule.prompt), id);
      }
      if (rule.context) {
        assert.deepEqual(v.context_regions, rule.context.flatMap(c => c.areas), id);
        assert.deepEqual([q.context.stem_image_url, ...(q.context.intros || []).map(c => c.image_url)].filter(Boolean),
          rule.context.map(url), id);
        assert.deepEqual((q.context.intros || []).map(c => c.label), rule.context.map(c => c.label).filter(Boolean), id);
      }
      for (const item of [rule.prompt, ...(rule.context || [])].filter(Boolean)) {
        assert.equal(images[item.name].sha256, item.sha256, id);
      }
    }
  }
});

test('Printed workspaces stay with their task and the first row of a matrix stays with its definition', () => {
  const regular = name => part('aqamaths', 'AQA_7357_' + name);
  assert.ok(covers(regular('2019_JUNE_01_Q11_U01').source_regions, 15, .10, .4));
  assert.ok(covers(regular('2019_JUNE_03_Q04_U01').source_regions, 3, .27, .63));
  assert.ok(covers(regular('2022_JUNE_01_Q11_U02').source_regions, 20, .55, .92));
  assert.equal(regular('2022_JUNE_01_Q11_U03').source_lead_in_regions, undefined);
  assert.equal(regular('2020_NOVEMBER_03_Q12_U02').source_lead_in_regions, undefined);
  assert.ok(covers(regular('2025_JUNE_02_Q06_U01').context_regions, 8, .082, .12));
  const further = name => part('aqaalfmath', 'AQA_7367_' + name);
  for (const [key, page, top, bottom] of [
    ['2019_JUNE_3D_Q07_U03', 11, .14, .503], ['2019_JUNE_3D_Q07_U04', 11, .62, .844],
    ['2019_JUNE_3D_Q08_U05', 16, .55, .82], ['2020_NOVEMBER_3D_Q06_U03', 11, .13, .39],
    ['2022_JUNE_3D_Q08_U02', 14, .74, .917], ['2022_JUNE_3D_Q08_U02', 15, .09, .47],
    ['2023_JUNE_3D_Q05_U03', 7, .14, .324], ['2023_JUNE_3D_Q07_U03', 11, .55, .57],
    ['2025_JUNE_3D_Q06_U01', 8, .675, .73], ['2025_JUNE_3D_Q07_U03', 11, .365, .41],
    ['2025_JUNE_3D_Q08_U02', 12, .515, .6], ['2025_JUNE_3D_Q09_U03', 16, .7, .768],
  ]) assert.ok(covers(further(key).source_regions, page, top, bottom), key);
  assert.ok(covers(further('2019_JUNE_3D_Q08_U01').context_regions, 15, .10, .28));
  assert.equal(further('2019_JUNE_3D_Q08_U04').context_regions.some(r => r.page === 15), false);
  assert.ok(covers(further('2021_NOVEMBER_01_Q11_U01').context_regions, 16, .09, .2));
  assert.ok(covers(further('2021_NOVEMBER_01_Q12_U01').context_regions, 18, .09, .15));
});

test('AQA completed tables, model diagrams and notated answers accompany their marking instructions', () => {
  for (const [bank, key, page, top, bottom] of [
    ['aqagcsedt', '8552_2022_JUNE_W_Q22_P31', 25, .475, .923],
    ['aqagcsefmath', '8365_2021_NOVEMBER_01_Q19_P25', 22, .775, .899],
    ['aqaalenvsci', '7447_2022_JUNE_01_Q05_1', 11, .24, .58],
    ['aqaalmusic', '7272_2020_NOVEMBER_W_Q02', 5, .10, .436],
    ['aqaalmusic', '7272_2022_JUNE_W_Q02', 4, .65, .889],
    ['aqaalmusic', '7272_2024_JUNE_W_Q02', 4, .661, .926],
    ['geography', '7036_SAMPLE_02_Q03_P01', 17, .29, .66],
    ['geography', '7036_SAMPLE_02_Q04_P01', 20, .30, .685],
    ['psychology', '7181_SAMPLE_02_Q03_P00', 5, .31, .63],
    ['psychology', '7182_2022_JUNE_01_Q16_P00', 18, .20, .407],
    ['gcsegeog', '8035_2025_JUNE_01_Q04_P05', 38, .112, .338],
    ['gcsegeog', '8035_SAMPLE_03_Q01_P01', 4, .30, .61],
    ['aqachem', '7405_2023_JUNE_02_Q04_2', 18, .54, .749],
  ]) assert.ok(covers(part(bank, 'AQA_' + key).scheme_regions, page, top, bottom), key);
});

test('Pearson written schemes retain diagrams, marking bands and page turns with the right task', () => {
  const s = (bank, key) => part(bank, 'EDX_' + key).scheme_regions;
  const econ = s('edxalecona', '9EC0_2024_JUNE_03_Q01B');
  assert.deepEqual(econ.map(r => r.page), [5, 7]); // p6 has a blank ruled table
  assert.ok(covers(econ, 5, .505, .925) && covers(econ, 7, .067, .565));
  assert.ok(econ.at(-1).bbox[3] < .588);
  assert.ok(covers(s('edxalecona', '9EC0_2021_OCTOBER_01_Q07'), 24, .089, .635));
  assert.ok(covers(s('edxalecona', '9EC0_2025_JUNE_02_Q08'), 27, .942, .979));
  assert.ok(covers(s('edxalbus', '9BS0_2020_OCTOBER_03_Q01A'), 5, .092, .447));
  assert.ok(covers(s('edxalbus', '9BS0_2024_JUNE_02_Q02E'), 17, .117, .138));
  const b = key => s('edxaleconb', '9EB0_2023_JUNE_01_' + key);
  assert.ok(covers(b('Q01E'), 9, .148, .646));
  assert.deepEqual(b('Q01F').map(r => r.page), [10, 11]);
  assert.ok(covers(b('Q01G'), 12, .07, .14));
  assert.deepEqual(b('Q03').map(r => r.page), [18, 19, 20]);
});

test('International Maths keeps worked appendices in the full answer and the corresponding parts', () => {
  const a = key => part('edxigmaths', 'EDX_4MA1_' + key);
  const trees = a('2018_JUNE_1HR_Q15_U01');
  assert.ok(covers(trees.part_scheme_regions, 17, .12, .565));
  const probability = a('2018_JUNE_1HR_Q15_U02');
  assert.ok(!probability.part_scheme_regions.some(r => r.page === 17));
  assert.deepEqual(probability.scheme_regions, trees.scheme_regions);
  assert.ok(covers(a('2019_JUNE_1H_Q22_U01').part_scheme_regions, 25, .16, .784));
  assert.ok(covers(a('2020_JANUARY_2F_Q16_U01').scheme_regions, 20, .159, .498));
  assert.ok(covers(a('2020_NOVEMBER_2HR_Q11_U01').scheme_regions, 23, .126, .739));
  assert.ok(covers(a('2021_NOVEMBER_1H_Q20_U01').scheme_regions, 26, .09, .675));
  assert.ok(covers(a('2022_JUNE_2HR_Q25_U01').scheme_regions, 28, .152, .77));
  const c = part('edxigfpm', 'EDX_4PM1_2022_JUNE_01R_Q11_U03');
  for (const regs of [c.scheme_regions, c.part_scheme_regions]) assert.ok(covers(regs, 29, .44, .756));
  assert.ok(covers(part('edxigfpm', 'EDX_4PM1_2025_NOVEMBER_01_Q10_U05').part_scheme_regions, 24, .102, .45));
});

test('Students marking one transformation or tally can leave the next task unanswered', () => {
  const v = suffix => part('edxigmaths', 'EDX_4MA1_2018_JUNE_1FR_' + suffix);
  const reflection = v('Q17_U01').part_scheme_regions.at(-1);
  const translation = v('Q17_U02').part_scheme_regions.at(-1);
  assert.equal(reflection.page, 18);
  assert.equal(translation.page, 18);
  assert.ok(reflection.bbox[3] < .61 && translation.bbox[1] > .34);
  assert.equal(v('Q05_U01').part_scheme_regions.length, 1);
  assert.ok(v('Q07_U01').part_scheme_regions.at(-1).bbox[3] < .34);
  assert.ok(v('Q07_U02').part_scheme_regions.at(-1).bbox[1] > .316);
});

test('OCR Further Maths includes shaded solutions and named appendix examples only for the addressed part', () => {
  const rows = suffix => part('ocrfmaths', 'OCR_H645_' + suffix).part_scheme_regions;
  assert.ok(covers(rows('2023_JUNE_Y421_Q10_U03'), 20, .56, .887));
  assert.ok(covers(rows('2023_JUNE_Y421_Q13_U05'), 26, .62, .785));
  assert.deepEqual(rows('2024_JUNE_Y420_Q07_U01').map(v => v.page), [16,36]);
  assert.deepEqual(rows('2024_JUNE_Y420_Q10_U03').map(v => v.page), [20,37,38]);
  assert.ok(covers(rows('2024_JUNE_Y421_Q04_U02'), 35, .13, .778));
  assert.ok(covers(rows('2024_JUNE_Y433_Q06_U03'), 19, .109, .803));
  assert.ok(rows('2023_JUNE_Y434_Q09_U04').at(-1).bbox[3] < .65);
});

test('Edexcel GCSE Maths appends the relevant worked answer without unrelated tasks or accessibility notes', () => {
  const v = key => part('gcsemaths', 'EDX_1MA1_' + key);
  const ratio = v('2021_NOVEMBER_3H_Q08_U01');
  assert.deepEqual(ratio.scheme_regions.slice(-2).map(a => a.page), [17,18]);
  assert.equal(ratio.part_scheme_regions.at(-1).page, 17);
  assert.equal(v('2021_NOVEMBER_3H_Q08_U02').part_scheme_regions.at(-1).page, 18);
  const syn = paper('gcsemaths', 'EDX_1MA1_2021_NOVEMBER_2H');
  const hcf = syn.find(q => q.question_id.endsWith('Q02_U01'));
  assert.match(hcf.scheme_source_note, /Question 1.*60.*84.*2\(a\)/);
  assert.ok(hcf.provenance.part_scheme_regions.at(-1).bbox[3] < .31);
  assert.ok(v('2021_NOVEMBER_2H_Q18_U03').part_scheme_regions.at(-1).bbox[1] > .30);
  const cost = v('2024_NOVEMBER_2H_Q03_U01').scheme_regions.at(-1);
  const graph = v('2024_NOVEMBER_2H_Q13_U03').part_scheme_regions.at(-1);
  assert.equal(cost.page, 22);
  assert.equal(graph.page, 22);
  assert.ok(cost.bbox[2] < graph.bbox[0]);
  assert.ok(covers(v('2025_JUNE_3F_Q25_U01').scheme_regions, 23, .13, .85));
  assert.ok(!v('2022_JUNE_3H_Q18_U01').scheme_regions.some(a => a.page === 23));
});

test('A geometric-series proof example and a labour-market diagram survive unusual page endings', () => {
  const pid = 'EDX_9MA0_2020_OCTOBER_02';
  const [a,b] = paper('maths', pid).filter(q => q.question_number === '15');
  assert.ok(covers(a.provenance.part_scheme_regions, 27, .827, .999));
  assert.ok(covers(a.provenance.part_scheme_regions, 28, .115, .24));
  assert.match(a.scheme_source_note, /printed|original/);
  assert.ok(!b.provenance.part_scheme_regions.some(r => r.page === 28));
  assert.ok(covers(b.provenance.scheme_regions, 27, .827, .999));
  const rows = part('edxalecona', 'EDX_9EC0_2021_OCTOBER_01_Q01B').scheme_regions;
  assert.ok(covers(rows, 5, .11, .48));
  assert.deepEqual(rows.map(r => r.page), [4,5]);
});

test('Decision Maths uses the table rules for networks and the printed a/b/c/d references for the notes', () => {
  const q = (paperId, partNo) => part('fmaths', 'EDX_' + paperId + '_U0' + partNo).part_scheme_regions;
  const project = n => q('9FM0_2025_JUNE_P3D_Q06', n);
  assert.ok(covers(project(1), 18, .268, .295));
  assert.ok(covers(project(2), 17, .312, .528));
  assert.ok(covers(project(2), 18, .323, .424));
  assert.ok(covers(project(3), 17, .582, .87));
  assert.ok(covers(project(3), 18, .466, .56));
  assert.ok(covers(project(3), 19, .074, .345));
  assert.ok(covers(project(4), 18, .07, .19));
  assert.ok(!project(4).some(r => r.page === 19));
  const net = n => q('9FM0_2022_JUNE_P3D_Q05', n);
  assert.ok(covers(net(3), 12, .416, .686));
  assert.ok(net(2).filter(r => r.page === 12).every(r => r.bbox[3] < .375));
  assert.ok(covers(net(1), 14, .105, .136));
  assert.ok(covers(net(3), 14, .235, .33));
  assert.ok(covers(q('8FM0_2020_AUTUMN_27_Q02', 6), 8, .06, .348));
  assert.ok(covers(q('8FM0_2024_JUNE_27_Q04', 3), 12, .31, .642));
  assert.ok(covers(q('9FM0_2021_AUTUMN_P4D_Q05', 8), 11, .247, .431));
});
test('Mechanics guidance follows its part and publisher contact pages stay out of answers', () => {
  const f = part('fmaths', 'EDX_9FM0_2020_AUTUMN_P3C_Q02_U01');
  assert.ok(covers(f.part_scheme_regions, 7, .5, .589));
  const m = part('maths', 'EDX_9MA0_2018_JUNE_01_Q14_U01');
  assert.ok(!m.scheme_regions.some(a => a.page === 28));
  assert.ok(!part('fmaths', 'EDX_9FM0_2019_JUNE_P3A_Q08_U01').scheme_regions.some(a => a.page === 25));
});

test('OCR Chemistry answers retain the whole printed structure, with Q1(b) on its own page', () => {
  const r = id => part('chem', 'OCR_H432_' + id).scheme_regions;
  const peaks = r('2025_JUNE_03_Q01_b');
  const skeletal = r('2025_JUNE_03_Q02_a_i');
  assert.deepEqual(peaks.map(x => x.page), [11]);
  assert.ok(covers(peaks, 11, .139, .64));
  assert.deepEqual(skeletal.map(x => x.page), [12]);
  assert.ok(covers(skeletal, 12, .14, .51));
  assert.ok(covers(r('2025_JUNE_02_Q19_a_i'), 22, .15, .245));
  assert.ok(covers(r('2022_JUNE_02_Q16_b_iii'), 14, .16, .86));
  for (const part of ['i', 'ii', 'iii', 'iv']) {
    assert.ok(covers(r('2017_JUNE_03_Q05_a_' + part), 19, .19, .217));
  }
  assert.deepEqual(r('2017_JUNE_03_Q04_c_ii').map(x => x.page), [18]);
  assert.equal(r('2019_JUNE_03_Q06_b').at(-1).page, 22);
});

test('OCR Computer Science uses row edges around vertically centred labels and nested tables', () => {
  const r = (year, id) => part('cs', 'OCR_H446_' + year + '_02_Q' + id).scheme_regions;
  assert.ok(covers(r('2021_NOVEMBER', '02_b'), 13, .11, .69));
  assert.ok(covers(r('2022_JUNE', '04_a_i'), 19, .11, .31));
  assert.ok(covers(r('2022_JUNE', '05_c_i'), 20, .20, .65));
  assert.ok(r('2022_JUNE', '05_b').at(-1).bbox[3] < .20);
  assert.ok(covers(r('2022_JUNE', '07_b'), 22, .11, .49));
  for (const [key, page, top, end] of [['03_a', 9, .25, .71], ['04_b', 12, .31, .49],
    ['06_c', 14, .29, .58], ['07_b_iii', 16, .11, .54]]) {
    assert.ok(covers(r('2024_JUNE', key), page, top, end), key);
  }
  assert.ok(covers(part('cs', 'OCR_H046_2025_JUNE_02_Q03_W').scheme_regions, 10, .09, .65));
});

test('OCR Food and D&T marking tables include pictures below the last line of type', () => {
  for (const [id, page, lower] of [['2023_JUNE_01_Q02_P07', 12, .666], ['2022_JUNE_01_Q02_P04', 14, .76],
    ['2022_JUNE_01_Q03_P02', 16, .887], ['2024_JUNE_01_Q02_P01', 11, .85]]) {
    const rows = part('ocrgcsedt', 'OCR_J310_' + id).scheme_regions;
    assert.equal(rows.at(-1).page, page);
    assert.ok(rows.at(-1).bbox[3] >= lower, id);
  }
  const food = id => part('ocrgcsefood', 'OCR_J309_' + id).scheme_regions;
  assert.ok(covers(food('2022_JUNE_01_Q01_P01'), 9, .166, .897));
  for (const n of [2, 3, 4]) assert.deepEqual(food('2021_NOVEMBER_01_Q10_P0' + n).map(r => r.page), [21]);
});
