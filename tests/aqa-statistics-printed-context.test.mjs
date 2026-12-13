import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { questionBody } from '../js/ui/question-view.js';

// Each source-verified part needs the printed resource to answer the scored prompt.
// The optional full-question fixture tests the renderer separately from that decision.
const verifiedParts = [
  ['AQA_8382_2020_NOVEMBER_1F', 'Q11_P33', 'q11_box_plots.webp', 13],
  ['AQA_8382_2021_NOVEMBER_1H', 'Q13_P41', 'q13_new_estate_pie_chart.webp', 26],
  ['AQA_8382_2023_JUNE_2F', 'Q05_P12', 'q05_single_use_bag_table.webp', 6],
];

test('AQA Statistics includes audited printed resources before the scored prompt', (t) => {
  // These records render image crops. The HTML sanitizer only receives empty strings.
  globalThis.document = {
    createElement(tag) {
      assert.equal(tag, 'template');
      return {
        content: { childNodes: [] },
        get innerHTML() { return ''; },
        set innerHTML(value) { assert.equal(value, ''); },
      };
    },
  };
  t.after(() => { delete globalThis.document; });

  for (const [paper, part, file, page] of verifiedParts) {
    const id = `${paper}_${part}`;
    const url = new URL(`../data/packs/aqagcsestats/${paper}.json`, import.meta.url);
    const { questions } = JSON.parse(readFileSync(url, 'utf8'));
    const question = questions.find(({ question_id }) => question_id === id);
    assert.ok(question, id);
    const printImage = `assets/aqagcsestats/${paper}/${file}`;
    const introIndex = (question.context?.intros ?? []).findIndex(({ image_url }) => image_url === printImage);
    assert.ok(introIndex >= 0, `${id} needs its printed source image in the required introduction`);
    assert.equal(question.provenance.context_regions[introIndex].page, page, id);
    assert.deepEqual(question.depends_on_question_ids ?? [], [], `${id} uses printed data rather than an earlier answer`);

    const optionalImage = `assets/aqagcsestats/${paper}/optional-full-question.webp`;
    const withOptional = { ...question, context: { ...question.context, full_question_image_url: optionalImage } };
    const markup = String(questionBody(withOptional));
    const required = markup.indexOf('data-question-required-context');
    const printed = markup.indexOf(`data-math-image="${printImage}"`);
    const scored = markup.indexOf('data-question-prompt tabindex=');
    const optional = markup.indexOf(`data-question-context="${id}"`);
    const full = markup.indexOf(`data-math-image="${optionalImage}"`);
    assert.ok(required >= 0 && required < printed && printed < scored && scored < optional && optional < full, id);
    const disclosure = markup.match(/<details\b[^>]*data-question-context="[^"]+"[^>]*>/)?.[0];
    assert.ok(disclosure, id);
    assert.doesNotMatch(disclosure, /\sopen(?:\s|=|>)/, id);

    const optionalOnly = { ...question, context: { full_question_image_url: optionalImage } };
    assert.doesNotMatch(String(questionBody(optionalOnly)), /data-question-required-context/, id);
  }
});
