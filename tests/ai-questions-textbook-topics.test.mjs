import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { getBundle, specIndex } from '../js/data/content-repository.js';
import { filterQuestions } from '../js/engine/filter-engine.js';

const root = new URL('../', import.meta.url);

// A-level Maths offers a textbook topic list. AI questions must stay in it: before this,
// unticking any textbook section emptied the list of AI questions, because they had no
// textbook links of their own.
test('AI questions inherit the textbook links of the official question they are modelled on', async (t) => {
  t.mock.method(globalThis, 'fetch', async (url) => {
    const path = new URL(String(url)).pathname;
    const file = new URL(`data/${path.slice(path.lastIndexOf('/data/') + 6)}`, root);
    try { return Response.json(JSON.parse(await readFile(file, 'utf8'))); } catch { return new Response('', { status: 404 }); }
  });
  const bundle = await getBundle('EDX_ALEVEL_MATH_9MA0');
  const ai = bundle.questions.filter((question) => question.source_type === 'ai_past_paper');
  assert.ok(ai.length > 0);
  for (const question of ai) {
    const original = bundle.questionsById.get(question.provenance.shadow_of);
    assert.deepEqual(question.textbook_primary_groups, original.textbook_primary_groups, question.question_id);
  }

  const sections = [...new Set(ai.flatMap((question) => question.textbook_primary_groups.flatMap((group) => group.ids)))];
  const allButOne = sections.slice(1);
  const { matches } = filterQuestions(ai, { textbookFocus: allButOne, learnedNamespace: 'textbook', learnedOnly: false }, { specIndex });
  assert.ok(matches.length > ai.length * 0.9, `${matches.length} of ${ai.length} AI questions left after unticking one section`);
});
