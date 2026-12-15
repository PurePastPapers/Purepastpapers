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
  assert.equal(entries.length, 7);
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
