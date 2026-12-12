import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { linkGroups, runnerItems } from '../js/engine/linked-parts.js';
import { testEntries } from '../js/engine/practice-modes.js';
import { createTestSnapshot, pinTestCrops, resolveTestSnapshot, verifyTestCrops } from '../js/engine/test-snapshot.js';

const cases = [['04', '23', [6, 1]], ['05', '04', [1, 2]], ['06', '24', [3, 4]]];

for (const [component, number, marks] of cases) {
  test(`J560/${component} Q${Number(number)} keeps prerequisites and saved marks`, async () => {
    const paperId = `OCR_J560_2025_JUNE_${component}`;
    const [a, b] = ['01', '02'].map(unit => `${paperId}_Q${number}_U${unit}`);
    const pack = JSON.parse(readFileSync(new URL(`../data/packs/ocrgcsemaths/${paperId}.json`, import.meta.url)));
    const paper = pack.papers[0];
    const subject = { subject_id: paper.subject_id };
    const papersById = new Map([[paperId, paper]]);
    const questionsById = new Map(pack.questions.map(question => [question.question_id, question]));
    const oldPart = { ...questionsById.get(b), depends_on_question_ids: [] };
    const oldBundle = { subject, papersById, questionsById: new Map([[b, oldPart]]) };

    linkGroups(questionsById, papersById);
    const currentPart = questionsById.get(b);
    const bundle = { subject, papersById, questionsById };
    const entries = testEntries([currentPart], [...questionsById.values()], questionsById);
    assert.equal(entries.length, 1);
    assert.deepEqual(entries[0].part_ids, [a, b]);
    assert.deepEqual(entries[0].parts.map(part => part.marks), marks);
    assert.deepEqual(testEntries([currentPart], [currentPart], questionsById), []);

    const oldSnapshot = createTestSnapshot({ bundle: oldBundle, ids: [b], title: 'Earlier export' });
    const checksums = async paths => new Map(paths.map(path => [path, path]));
    const pinned = await pinTestCrops(oldSnapshot, new Map([[b, { question: oldPart }]]), { checksums });
    const verified = await verifyTestCrops(pinned, resolveTestSnapshot(pinned, bundle), { checksums });
    assert.equal(pinned.totalMarks, marks[1]);
    assert.deepEqual(verified.get(b).question.depends_on_question_ids, []);
    assert.equal(verified.get(b).promptRevised, false);
    assert.equal(verified.get(b).schemeRevised, false);
    assert.equal(runnerItems([currentPart])[0].group, null);

    const latest = createTestSnapshot({ bundle, ids: [b], title: 'New export' });
    assert.equal(latest.totalMarks, marks[0] + marks[1]);
    assert.deepEqual(latest.groups[0].parts.map(part => part.id), [a, b]);
    assert.deepEqual(resolveTestSnapshot(latest, bundle).get(b).question.depends_on_question_ids, [a]);

    const revised = { ...currentPart, content: { ...currentPart.content, question_html: '<p>Different question</p>' } };
    const revisedBundle = { ...bundle, questionsById: new Map([[b, revised]]) };
    assert.equal(resolveTestSnapshot(pinned, revisedBundle).size, 0);
  });
}
