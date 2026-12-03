import test from 'node:test';
import assert from 'node:assert/strict';
import { allPresets, customPresets, decodePreview, encodePreview, normaliseModules, presetId, presetModules } from '../js/ui/hub-presets.js';

const mine = { id: 'my-abc', name: 'Revision mode', modules: ['stat.average', 'tab.breakdown', 'breakdown.topics'], recentCount: 5, breakdownView: 'topics' };

test('a saved user preset is chosen and drives the modules', () => {
  const preferences = { hubMode: 'my-abc', hubPresets: [mine] };
  assert.equal(presetId(preferences), 'my-abc');
  const preset = presetModules('my-abc', preferences);
  assert.equal(preset.label, 'Revision mode');
  assert.ok(preset.has('breakdown.topics'));
  assert.ok(!preset.has('stat.streak'));
  assert.deepEqual(allPresets(preferences).map(([id]) => id), ['light', 'default', 'advanced', 'my-abc']);
});

test('an unknown or deleted preset falls back to Default', () => {
  assert.equal(presetId({ hubMode: 'my-gone', hubPresets: [mine] }), 'default');
  assert.deepEqual(customPresets({ hubPresets: [{ id: 'light', modules: [] }, null] }), []);
});

test('the tab bar turns on with any tab, and unknown ids are dropped', () => {
  assert.deepEqual(normaliseModules(['tab.papers', 'nonsense']), ['tabs', 'tab.papers']);
  assert.deepEqual(normaliseModules(['tabs', 'stat.average']), ['stat.average']);
});

test('the preview survives the URL round trip', () => {
  const back = decodePreview(encodePreview(mine));
  assert.deepEqual(back.modules, ['tabs', 'stat.average', 'tab.breakdown', 'breakdown.topics']);
  assert.equal(back.breakdownView, 'topics');
  assert.equal(back.recentCount, 5);
});

test('a preset of your own can reorder tabs and cards, and the order survives the preview URL', async () => {
  const { orderOf, normaliseOrder } = await import('../js/ui/hub-presets.js');
  const preset = { ...mine, order: { tabs: ['tab.flashcards'], cards: ['overview.weekly', 'junk'] } };
  assert.deepEqual(orderOf(preset, 'tabs'), ['tab.flashcards', 'tab.questions', 'tab.breakdown', 'tab.papers']);
  assert.equal(orderOf(preset, 'cards')[0], 'overview.weekly');
  assert.ok(!orderOf(preset, 'cards').includes('junk'));
  assert.deepEqual(normaliseOrder({ stats: ['stat.answered'] }), {}); // the usual order isn't stored
  const back = decodePreview(encodePreview(preset));
  assert.deepEqual(back.order.tabs, orderOf(preset, 'tabs'));
  assert.deepEqual(back.order.cards, orderOf(preset, 'cards'));
});

test('the Flashcards tab has parts, and older presets with the tab show all of them', async () => {
  const { FLASHCARD_MODULES, HUB_PRESETS } = await import('../js/ui/hub-presets.js');
  const old = presetModules('my-old', { hubPresets: [{ id: 'my-old', name: 'Old', modules: ['tab.flashcards'] }] });
  assert.ok(FLASHCARD_MODULES.every((id) => old.has(id)));
  const picked = presetModules('my-new', { hubPresets: [{ id: 'my-new', name: 'New', modules: ['tab.flashcards', 'fc.heatmap'] }] });
  assert.ok(picked.has('fc.heatmap') && !picked.has('fc.by-set'));
  assert.ok(FLASHCARD_MODULES.every((id) => HUB_PRESETS.advanced.modules.includes(id)));
});
