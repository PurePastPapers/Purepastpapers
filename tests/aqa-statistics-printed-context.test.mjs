import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { questionBody } from '../js/ui/question-view.js';
import { aiMarkingCandidate } from '../js/data/ai-marking-evidence.js';
import { loadOfficialImages, resolveOfficialQuestion, resolvePackQuestion } from '../supabase/functions/ai-marking/official.ts';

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

test('Statistics marking uses exact repaired schemes and separately pins required printed context', async () => {
  const paper = 'AQA_8382_2020_NOVEMBER_2H';
  const id = paper + '_Q07_P22';
  const path = '/data/packs/aqagcsestats/' + paper + '.json';
  const bundlePath = '/data/aqagcsestats-assets/' + paper + '.json';
  const read = pathname => JSON.parse(readFileSync(new URL('..' + pathname, import.meta.url), 'utf8'));
  const pack = read(path);
  const question = pack.questions.find(q => q.question_id === id);
  const verified = await resolveOfficialQuestion(id, '7(b)', async url => {
    assert.equal(new URL(url).pathname, path);
    return Response.json(pack);
  });
  assert.equal(verified?.maxMarks, 3);
  assert.equal(verified?.partId, '7(b)');
  assert.deepEqual(question.provenance.scheme_regions.map(r => r.page), [16]);
  assert.deepEqual(verified.references.map(r => r.name), [
    question.context.intros[0].image_url.split('/').at(-1), 'Q07_P22.webp', 'Q07_P22_official_scheme.webp',
  ]);
  const assets = read(bundlePath);
  assert.equal((await loadOfficialImages(verified, async () => Response.json(assets)))?.length, 3);
  const missingIntro = {...question, context: {}};
  assert.equal(aiMarkingCandidate(missingIntro), false);
  assert.equal(resolvePackQuestion(missingIntro, pack.questions, 'aqagcsestats', false), null);
  const relabelled = {...question, part_label: '7(a)'};
  assert.equal(resolvePackQuestion(relabelled, pack.questions, 'aqagcsestats', false), null);
  assets.assets['Q07_P22_official_scheme.webp'] = assets.assets['Q07_P22_scheme.webp'];
  assert.equal(await loadOfficialImages(verified, async () => Response.json(assets)), null);
});

test('a corrected Statistics scheme does not clear the remaining stimulus or response hold', () => {
  const paper = 'AQA_8382_SAMPLE_1F';
  const pack = JSON.parse(readFileSync(new URL('../data/packs/aqagcsestats/' + paper + '.json', import.meta.url), 'utf8'));
  for (const suffix of ['Q01_P01', 'Q03_P08', 'Q08_P27', 'Q09_P34']) {
    const id = paper + '_' + suffix;
    const q = pack.questions.find(q => q.question_id === id);
    assert.ok(q.content.mark_scheme_image_url.endsWith(suffix + '_official_scheme.webp'));
    assert.equal(aiMarkingCandidate(q), false);
    assert.equal(resolvePackQuestion(q, pack.questions, 'aqagcsestats', false), null);
  }
});

test('the 2025 Statistics probability marker requires the restored two-page scheme', async () => {
  const paper = 'AQA_8382_2025_JUNE_2H';
  const id = paper + '_Q15_P44';
  const packPath = '/data/packs/aqagcsestats/' + paper + '.json';
  const read = path => JSON.parse(readFileSync(new URL('..' + path, import.meta.url), 'utf8'));
  const pack = read(packPath);
  const question = pack.questions.find(q => q.question_id === id);
  assert.deepEqual(question.provenance.scheme_regions.map(r => r.page), [29, 30]);
  const verified = await resolveOfficialQuestion(id, '15', async url => {
    assert.equal(new URL(url).pathname, packPath);
    return Response.json(pack);
  });
  assert.equal(verified?.maxMarks, 4);
  assert.deepEqual(verified.references.map(r => r.name), ['Q15_P44.webp', 'Q15_P44_official_scheme.webp']);
  const assets = read('/data/aqagcsestats-assets/' + paper + '.json');
  assert.equal((await loadOfficialImages(verified, async () => Response.json(assets)))?.length, 2);
  assets.assets['Q15_P44_official_scheme.webp'] = assets.assets['Q15_P44_scheme.webp'];
  assert.equal(await loadOfficialImages(verified, async () => Response.json(assets)), null);
});

test('specimen scope repairs preserve saved IDs and correct the printed numbering and holds on earlier learner work', () => {
  const paper = 'AQA_8382_SAMPLE_1F';
  const { questions } = JSON.parse(readFileSync(new URL('../data/packs/aqagcsestats/' + paper + '.json', import.meta.url)));
  const restoredPart = questions.find(q => q.question_id === paper + '_Q09_P28');
  assert.equal(restoredPart.part_label, '8(d)');
  assert.equal(restoredPart.scheme_question_number, '8(d)');
  for (const q of [restoredPart, ...['Q05_P15', 'Q10_P37'].map(suffix =>
    questions.find(item => item.question_id === paper + '_' + suffix))]) {
    assert.equal(q.scheme_scope, 'part');
    assert.ok(q.content.mark_scheme_image_url.endsWith('_official_scheme.webp'));
    assert.equal(aiMarkingCandidate(q), false);
    assert.equal(resolvePackQuestion(q, questions, 'aqagcsestats', false), null);
  }
});
