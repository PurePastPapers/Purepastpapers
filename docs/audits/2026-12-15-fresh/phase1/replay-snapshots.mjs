// Replay saved tests against checked source repairs. Run from the repository root.
// Pass the former commit and the changed pack paths. Use --write to update the registry.
// Use --revised-prompts FILE for frozen exports whose prompt omitted answering material.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { createTestSnapshot, pinTestCrops, resolveTestSnapshot, scoreTestSnapshot, verifyTestCrops } from '../../../../js/engine/test-snapshot.js';
import { sourceAuditSnapshotRevisions } from '../../../../js/engine/source-audit-snapshot-revisions.js';

const [former, ...args] = process.argv.slice(2);
const revisedAt = args.indexOf('--revised-prompts');
const revisedFile = revisedAt < 0 ? null : args[revisedAt + 1];
const revisedPrompts = new Set(revisedFile ? JSON.parse(readFileSync(revisedFile, 'utf8')) : []);
const paths = args.filter((arg, index) => arg !== '--write'
  && (revisedAt < 0 || (index !== revisedAt && index !== revisedAt + 1)));
assert.match(former, /^[a-f0-9]{40}$/);
assert.ok(paths.length);
const readOld = path => JSON.parse(execFileSync('git', ['show', former + ':' + path], { maxBuffer: 40 * 1024 * 1024 }));
const read = path => JSON.parse(readFileSync(path, 'utf8'));
const revisionsFile = 'js/engine/source-audit-snapshot-revisions.js';
let source = readFileSync(revisionsFile, 'utf8');
const checked = [];
const added = [];

function fixture(load, file) {
  const pack = load(file);
  const id = pack.questions[0].subject_id;
  const paperIndex = new Map(load('data/papers/' + id + '.json').map(paper => [paper.paper_id, paper]));
  const bundle = {
    subject: { subject_id: id },
    questionsById: new Map(pack.questions.map(question => [question.question_id, question])),
    papersById: new Map(pack.papers.map(paper => [paper.paper_id, { ...paperIndex.get(paper.paper_id), ...paper }])),
  };
  const assets = new Map();
  const checksums = async paths => new Map(paths.map(path => {
    const [, bank, paper, name] = path.split('/');
    const file = 'data/' + bank + '-assets/' + paper + '.json';
    if (!assets.has(file)) assets.set(file, load(file).assets);
    assert.ok(assets.get(file)[name]?.sha256, path);
    return [path, assets.get(file)[name].sha256];
  }));
  const snap = async id => {
    const saved = createTestSnapshot({ bundle, ids: [id], title: 'Source repair replay' });
    assert.deepEqual(saved.groups.flatMap(group => group.parts.map(part => part.id)), [id]);
    return pinTestCrops(saved, resolveTestSnapshot(saved, bundle), { checksums });
  };
  return { bundle, checksums, snap };
}

for (const file of paths) {
  assert.match(file, /^data\/packs\/[a-z]+\/[A-Z0-9_]+\.json$/);
  const old = fixture(readOld, file);
  const next = fixture(read, file);
  assert.deepEqual([...old.bundle.questionsById.keys()], [...next.bundle.questionsById.keys()], file);
  for (const [id, question] of next.bundle.questionsById) {
    const before = old.bundle.questionsById.get(id);
    const fields = ['marks', 'paper_id', 'question_number', 'part_label', 'include_in_custom_pool'];
    if (!revisedPrompts.has(id)) fields.push('depends_on_question_ids');
    for (const field of fields) {
      assert.deepEqual(before[field], question[field], id + ' ' + field);
    }
    const original = await old.snap(id);
    const current = await next.snap(id);
    const prior = original.groups[0].parts[0];
    const updated = current.groups[0].parts[0];
    if (prior.fingerprint === updated.fingerprint) {
      assert.equal(prior.promptCrops, updated.promptCrops, id);
      assert.equal(prior.schemeCrops, updated.schemeCrops, id);
      continue;
    }
    const entry = { before: prior.fingerprint, after: updated.fingerprint };
    if (revisedPrompts.has(id)) entry.promptRevised = true;
    const checks = [['promptCrops', 'compatibleCrops'], ['schemeCrops', 'compatibleSchemeCrops']];
    for (const [field, property] of checks) {
      if (prior[field] !== updated[field]) entry[property] = [prior[field], updated[field]];
    }
    const existing = sourceAuditSnapshotRevisions[id];
    const combined = (existing || []).filter(record => record.before !== entry.before).map(record => {
      if (record.after !== prior.fingerprint) {
        assert.equal(record.after, updated.fingerprint, id);
        return record;
      }
      const revised = { ...record, after: updated.fingerprint };
      if (entry.promptRevised) revised.promptRevised = true;
      for (const [field, property] of checks) {
        if (!entry[property]) continue;
        if (record[property]) assert.equal(record[property][1], prior[field], id);
        revised[property] = [record[property] ? record[property][0] : prior[field], updated[field]];
      }
      return revised;
    });
    combined.push(entry);
    for (const record of combined) {
      const saved = structuredClone(original);
      const part = saved.groups[0].parts[0];
      part.fingerprint = record.before;
      for (const [field, property] of checks) part[field] = record[property] ? record[property][0] : prior[field];
      const resolve = () => resolveTestSnapshot(saved, next.bundle, { sourceRevisions: { [id]: combined } });
      const verified = await verifyTestCrops(saved, resolve(), { checksums: next.checksums });
      assert.equal(verified.get(id)?.promptRevised, Boolean(record.promptRevised), id);
      assert.equal(verified.get(id)?.schemeRevised, false, id);
      const score = marks => scoreTestSnapshot(saved, { mode: 'parts', marks: { [id]: marks } }, verified);
      if (!record.promptRevised) {
        assert.equal(score(question.marks).awarded, question.marks, id);
        assert.throws(() => score(question.marks + 1), /Invalid mark/);
      }
      part.fingerprint = '0'.repeat(64);
      assert.equal(resolve().has(id), false, id);
    }
    const row = '  ' + id + ': ' + JSON.stringify(combined) + ',';
    if (existing) source = source.replace(new RegExp('^  ' + id + ': .+$', 'm'), row);
    else added.push(row);
    checked.push({ id, marks: question.marks, versions: combined.length });
  }
}
if (added.length) source = source.replace('export const sourceAuditSnapshotRevisions = {\n', '$&' + added.join('\n') + '\n');
if (args.includes('--write')) writeFileSync(revisionsFile, source);
process.stdout.write(JSON.stringify(checked, null, 2) + '\n');
