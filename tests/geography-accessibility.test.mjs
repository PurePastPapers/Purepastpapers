import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { createRequire } from 'node:module';
import { esc } from '../js/core/dom.js';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* optional browser dependency */ }

const paper = 'AQA_7037_2023_JUNE_02';
const read = path => JSON.parse(readFileSync(new URL('../data/' + path, import.meta.url)));
const pack = read('packs/geography/' + paper + '.json');
const review = read('imports/geography/figure-crops.json')[paper];
const alternatives = review.text_alternatives;
const units = pack.questions.filter(q => q.part_label in alternatives.prompts);

test('June 2023 Geography keeps complete prompts and insert text in the accessible view', {
  skip: !chromium, timeout: 60000,
}, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
  t.after(() => browser.close());
  const page = await browser.newPage({ viewport: { width: 820, height: 1180 } });
  await page.goto(base + '/privacy/');
  assert.equal(units.length, 4);
  for (const question of units) {
    const prompt = alternatives.prompts[question.part_label];
    assert.equal(question.provenance.question_source_sha256, review.question_source_sha256);
    assert.equal(question.content.question_image_alt, prompt);
    const html = await page.evaluate(async unit => {
      const { questionBody } = await import('/js/ui/question-view.js');
      const { setHtml } = await import('/js/core/dom.js');
      const body = questionBody(unit);
      setHtml(document.body, body);
      return String(body);
    }, question);
    for (const fold of await page.locator('[data-figure-text]').all()) {
      const summary = fold.locator('summary');
      await summary.focus();
      await summary.press('Enter');
      assert.equal(await fold.locator('table, p').first().isVisible(), true);
      await summary.press('Enter');
      assert.equal(await fold.locator('table, p').first().isVisible(), false);
    }
    assert.ok(html.includes('alt="' + esc(prompt) + '"'));
    if (question.part_label === '5.5') assert.match(prompt, /always result in negative consequences somewhere else/);
    for (const figure of question.context.figures || []) {
      const { alt_text, data_table, transcript } = alternatives.figures[figure.label];
      assert.equal(figure.source, 'insert');
      assert.equal(question.provenance.insert_source_sha256, review.insert_source_sha256);
      assert.equal(figure.alt_text, alt_text);
      assert.ok(html.includes('alt="' + esc(alt_text) + '"'));
      assert.deepEqual(figure.data_table, data_table);
      assert.deepEqual(figure.transcript, transcript);
      if (transcript) {
        assert.equal(transcript.length, 6);
        for (const p of transcript) assert.ok(html.includes('<p>' + esc(p) + '</p>'));
      }
      if (data_table) {
        assert.ok(html.includes('<caption>' + esc(data_table.caption) + '</caption>'));
        assert.ok(html.includes('Read ' + figure.label + ' as a table'));
        assert.match(html, /<th scope="row">/);
        assert.match(html, /<th scope="col">/);
      }
    }
  }
});

test('the tables are neutral readings of the axes and preserve stacked band order', () => {
  const { figures } = alternatives;
  const points = figures['Figure 5'].data_table.rows;
  assert.equal(new Set(points.map(r => r[0])).size, 36);
  assert.equal(new Set(points.map(r => r[1])).size, 5);
  for (const [, , dollars, urban] of points) {
    assert.ok(dollars >= 600 && dollars <= 100000 && urban >= 0 && urban <= 100);
  }
  for (const [label, count, max] of [['Figure 9a', 34, 100], ['Figure 9b', 73, 3]]) {
    const { rows, columns, caption } = figures[label].data_table;
    assert.match(caption, /Approximate/);
    assert.equal(rows.length, count);
    for (const [position, ...heights] of rows) {
      assert.equal(heights.length + 1, columns.length);
      assert.ok(heights.every((v, i) => v >= 0 && v <= (i ? heights[i - 1] : max)), position);
    }
  }
});

test('November 2021 Geography keeps the complete seasonal note, map data and exact wording', () => {
  const id = 'AQA_7037_2021_NOVEMBER_01';
  const questions = read('packs/geography/' + id + '.json').questions;
  const reviewed = read('imports/geography/figure-crops.json')[id];
  const assets = read('geography-assets/' + id + '.json').assets;
  const entries = Object.entries(reviewed.text_alternatives.prompts);
  assert.equal(entries.length, 15);
  for (const [label, text] of entries) {
    const question = questions.find(q => q.part_label === label);
    assert.equal(question.content.question_image_alt, text);
    assert.equal(question.provenance.question_source_sha256, reviewed.question_source_sha256);
    for (const figure of question.context.figures || []) {
      assert.equal(question.provenance.insert_source_sha256, reviewed.insert_source_sha256);
      assert.deepEqual(figure.data_table, reviewed.text_alternatives.figures[figure.label].data_table);
      assert.equal(figure.alt_text, reviewed.text_alternatives.figures[figure.label].alt_text);
    }
  }
  const coast = questions.find(q => q.part_label === '3.2').context.figures[0];
  assert.equal(coast.label, 'Figure 5');
  assert.match(coast.alt_text, /European coastlines in 2004/);
  assert.match(coast.transcript[0], /grey shading/i);
  assert.ok(coast.data_table.rows.some(([place, status]) => place.includes('Bothnia') && status.includes('Accretion')));
  const [wet, dry] = questions.find(q => q.part_label === '2.2').context.figures;
  assert.match(dry.alt_text, /dry season runs from June to September/);
  for (const figure of [wet, dry]) {
    assert.equal(figure.data_table.rows.length, 27);
    assert.equal(new Set(figure.data_table.rows.map(([lat, lon]) => lat + ',' + lon)).size, 27);
  }
  assert.deepEqual(reviewed.insert_regions['Figure 3b'].map(r => r.page), [4, 4]);
  assert.equal(reviewed.insert_regions['Figure 11'][0].rotate_degrees, -90);
  assert.equal(assets['INS_FIG3b.webp'].sha256, 'a90accdcd16095dc786d2801310c7d1920c74a77c1059714420e847563602777');
  assert.equal(assets['INS_FIG11.webp'].sha256, '442dca2dc0a379900964963b44366dc17beaf77a342a9ceae21a35a47bd64982');
});


test('November 2021 Geography marking links to the tagged publisher PDF at the selected part', {
  skip: !chromium, timeout: 60000,
}, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch({ executablePath: process.env.PPP_TEST_CHROMIUM });
  t.after(() => browser.close());
  const page = await browser.newPage();
  await page.goto(base + '/privacy/');
  const id = 'AQA_7037_2021_NOVEMBER_01';
  const { papers, questions } = read('packs/geography/' + id + '.json');
  const review = read('imports/geography/figure-crops.json')[id].text_alternatives.scheme_pdf;
  const source = papers[0].full_mark_scheme_pdf_url;
  assert.deepEqual(review.parts, {
    '5.1': [29, 29], '5.4': [32, 34], '5.5': [34, 36],
    '6.1': [37, 37], '6.2': [37, 38], '6.5': [43, 45],
    '2.1': [10, 10], '2.3': [11, 12], '2.4': [13, 16],
    '3.1': [17, 17], '3.2': [17, 18], '3.3': [18, 19],
    '3.4': [20, 22], '4.1': [23, 23],
  });
  const coast = questions.find(q => q.part_label === '3.2');
  await page.evaluate(async question => {
    const { questionBody } = await import('/js/ui/question-view.js');
    const { setHtml } = await import('/js/core/dom.js');
    setHtml(document.body, questionBody(question));
  }, coast);
  const legend = page.getByText('Read the text of Figure 5', { exact: true });
  await legend.press('Enter');
  assert.equal(await page.getByText(/The map key uses light green/).isVisible(), true);
  const table = page.getByText('Read Figure 5 as a table', { exact: true });
  await table.press('Enter');
  assert.equal(await page.getByRole('table').isVisible(), true);
  assert.equal(await page.getByRole('row').count(), coast.context.figures[0].data_table.rows.length + 1);

  for (const [label, [first, last]] of Object.entries(review.parts)) {
    const q = questions.find(question => question.part_label === label);
    assert.equal(q.provenance.scheme_source_sha256, review.source_sha256);
    const pageLabel = first === last ? 'page ' + first : 'pages ' + first + '–' + last;
    for (const wholeQuestion of [false, true]) {
      const body = await page.evaluate(async ({ q, wholeQuestion }) => {
        const { markSchemeBody } = await import('/js/ui/question-view.js');
        return String(markSchemeBody(q, { wholeQuestion }));
      }, { q, wholeQuestion });
      assert.ok(body.includes('href="' + esc(source + '#page=' + first) + '"'));
      assert.ok(body.includes('Official mark scheme for question ' + label + ' (PDF ' + pageLabel + ')'));
    }
  }
});
