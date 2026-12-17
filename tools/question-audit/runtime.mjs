// Offline, one atomic receipt per paper. Exercise the production identity, grouping,
// selection, marking and saved-test code. No answers, cookies or accounts required.
import { existsSync, readFileSync, writeFileSync, renameSync, mkdirSync } from 'node:fs';
import { ruleDigest, cropChecksums, hash, privateDirectory, read, revision, useLocalFiles } from './local-bank.mjs';
import { getSubjects, getBundle, invalidateContent, specIndex } from '../../js/data/content-repository.js';
import { scopeBundle, practicePool, practiceModes } from '../../js/ui/student.js';
import { testEntries, testPool } from '../../js/engine/practice-modes.js';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds, paperPracticeMinutes } from '../../js/engine/paper-choice.js';
import { collapseLinked, expandLinkedIds, runnerItems } from '../../js/engine/linked-parts.js';
import { createTestSnapshot, pinTestCrops, resolveTestSnapshot, scoreTestSnapshot, verifyTestCrops } from '../../js/engine/test-snapshot.js';
import { sourceAuditSnapshotRevisions } from '../../js/engine/source-audit-snapshot-revisions.js';
import { testSnapshotRevisions } from '../../js/engine/test-snapshot-revisions.js';
import { reportScopeReviewedFor, sectionsFor } from '../../js/engine/examiner-report.js';
import { requiredSpecPoints } from '../../js/engine/filter-engine.js';

useLocalFiles();
const out = privateDirectory(process.argv[2]);
const rev = revision();
const reportIndex = read('data/reports/index.json');
// Invalidate receipts when an imported rule or any of the referenced images changes.
const rules = ruleDigest(import.meta.filename);
function imageInputs(parts) {
  const refs = JSON.stringify(parts).matchAll(/assets\/([a-z]+)\/([A-Z0-9_]+)\/[A-Za-z0-9_-]+\.webp/g);
  const files = new Set(Array.from(refs, ([, slug, id]) => 'data/' + slug + '-assets/' + id + '.json'));
  return Array.from(files, file => existsSync(file) ? hash(readFileSync(file)) : 'absent:' + file);
}
const only = new Set(process.argv.slice(3));
const subjects = (await getSubjects()).filter(s => !only.size || only.has(s.subject_id));
const totals = {};
const add = (key, n = 1) => { totals[key] = (totals[key] || 0) + n; };
const sum = qs => qs.reduce((n, q) => n + q.marks, 0);
const same = (a, b) => a.length === b.length && a.every((x, i) => x === b[i]);
const ids = qs => qs.map(q => q.question_id);

function* choose(size, n, start = 0, prior = []) {
  if (n === 0) { yield prior; return; }
  for (let i = start; i <= size - n; i++) yield* choose(size, n - 1, i + 1, [...prior, i]);
}
function* selections(groups, picked = []) {
  if (picked.length === groups.length) { yield picked; return; }
  const { count, options } = groups[picked.length];
  for (const pickedGroup of choose(options.length, count)) yield* selections(groups, [...picked, pickedGroup]);
}
function routes(paper, questionsById) {
  const choices = paperChoiceGroups(paper);
  const routes = { groups: choices.length, options: choices.map(group => group.options.length),
    selectable: 0, rejected: 0, runnable: 0, totals: {}, coverage: [], issues: [] };
  const covered = new Set();
  if (paper.question_ids?.length) for (const selection of selections(choices)) {
    const selected = paperQuestionSelection(paper, choices, selection, questionsById);
    if (!selected) { routes.rejected++; continue; }
    routes.selectable++;
    const qs = selected.map(id => questionsById.get(id));
    if (!qs.every(Boolean)) { routes.issues.push(['missing', selection]); continue; }
    const marks = sum(qs);
    routes.totals[marks] = (routes.totals[marks] || 0) + 1;
    const runnable = paperSessionQuestionIds(paper, selected, questionsById);
    if (runnable.length) routes.runnable++;
    const used = new Set(selected);
    if (used.size !== selected.length) routes.issues.push(['duplicate', selection]);
    if (runnable.length && (!same(runnable, selected) || marks !== paper.total_marks)) routes.issues.push(['marks', selection]);
    for (const q of qs) {
      covered.add(q.question_id);
      for (const pre of q.depends_on_question_ids || []) {
        if (!used.has(pre)) routes.issues.push(['unsatisfied', q.question_id, pre]);
      }
    }
  }
  routes.coverage = (paper.question_ids || []).filter(id => !covered.has(id));
  return routes;
}

function feedback(q, report, paper) {
  if (q.source_type === 'ai_past_paper') return ['AI practice'];
  if (!report) return [reportIndex.unavailable?.[paper.paper_id] ? 'unavailable' : paper.examiner_report_url ? 'paper link' : 'unindexed'];
  const r = sectionsFor(q, report);
  return [r.scope, reportScopeReviewedFor(q, report), ...r.matches.map(m => [m.relation, m.section.pages])];
}

async function checkPaper(bundle, paper, parts, eligible, present, report) {
  const { questionsById: byId, papersById } = bundle;
  const order = new Map((paper.question_ids || []).map((id, n) => [id, n]));
  const flags = [];
  const active = parts.filter(q => !q.historical_only && !q.is_sample);
  const cover = routes(paper, byId);
  const checked = {}, snapshotRows = {}, old = [];
  const addFlag = (id, reason) => flags.push([id, reason]);
  for (const q of parts) {
    const id = q.question_id;
    const state = q.historical_only ? 'historical' : q.is_sample ? 'demo' :
      eligible.has(id) ? 'selectable' : order.has(id) ? 'paper' : 'outside';
    const entry = { state, marks: q.marks, label: q.part_label || q.question_number };
    checked[id] = entry;
    if (state === 'historical' || state === 'demo') continue;
    if (q.source_type === 'ai_past_paper') {
      const source = byId.get(q.provenance?.shadow_of);
      if (!source || source.paper_id !== paper.shadow_of_paper || source.source_type !== 'real_past_paper')
        addFlag(id, 'missing official counterpart');
      if (!q.content.question_html || !q.content.mark_scheme_html || !q.provenance?.modelled_on)
        addFlag(id, 'missing AI question, scheme or reference');
    }
    entry.report = feedback(q, report, paper);
    entry.deps = q.depends_on_question_ids || [];
    const links = expandLinkedIds([id], byId);
    entry.start = links;
    const members = links.map(key => byId.get(key));
    const cards = collapseLinked([q], byId);
    if (members.some(x => !x || x.paper_id !== paper.paper_id)) { addFlag(id, 'foreign member'); continue; }
    if (!links.includes(id) || new Set(links).size !== links.length) addFlag(id, 'missing or duplicate member');
    if (links.some((key, i) => i && order.has(key) && order.get(key) <= order.get(links[i - 1]))) addFlag(id, 'printed order');
    if (members.some(x => (x.depends_on_question_ids || []).some(pre => !links.includes(pre)))) addFlag(id, 'lost prerequisite');
    if (!same(ids(runnerItems(members).flatMap(x => x.questions)), links)) addFlag(id, 'session order');
    if (state === 'selectable') {
      if (cards.length !== 1 || cards[0].marks !== sum(members)) addFlag(id, 'card marks');
      if (!same(cards[0]?.part_ids || ids(cards), links)) addFlag(id, 'card members');
      if (!links.every(key => eligible.has(key))) addFlag(id, 'hidden member');
      const points = requiredSpecPoints(q, specIndex);
      if (!points.size) addFlag(id, 'no assessed points');
      for (const part of members) for (const tag of [...(part.primary_spec_points || []), ...(part.crossover_spec_points || [])]) {
        if (!specIndex.has(tag) || ![...specIndex.expand([tag])].every(leaf => points.has(leaf))) addFlag(id, 'coverage mismatch');
      }
    }
    entry.card = cards[0]?.question_id;
    entry.cardMarks = cards[0]?.marks;
  }
  if (active.length) {
    // Build one synthetic export for the set of unique scoring units on this paper.
    // This is separate from the legal timed selections enumerated above.
    try {
      const snap = createTestSnapshot({ bundle, ids: ids(active), title: 'Offline regression' });
      const m = resolveTestSnapshot(snap, bundle);
      const cache = new Map();
      const checksums = async paths => {
        const missing = paths.filter(p => !cache.has(p));
        if (missing.length) for (const [p, value] of await cropChecksums()(missing)) cache.set(p, value);
        return cache;
      };
      const pinned = await pinTestCrops(snap, m, { checksums });
      const verified = await verifyTestCrops(pinned, m, { checksums });
      const awarded = {};
      for (const part of pinned.groups.flatMap(g => g.parts)) {
        const { id, fingerprint, promptCrops, schemeCrops, maxMarks } = part;
        snapshotRows[id] = [fingerprint, promptCrops, schemeCrops, part.earlierCrops || null];
        awarded[id] = maxMarks;
        const proof = verified.get(id);
        if (!proof || proof.promptRevised || proof.schemeRevised) addFlag(id, 'unchanged export failed');
        if (proof?.question.earlier_prompts && !proof.earlierVerified) addFlag(id, 'unverified earlier prompts');
        const prior = [testSnapshotRevisions[id], ...(sourceAuditSnapshotRevisions[id] || [])].filter(Boolean);
        const historical = new Set(prior.map(x => x.before));
        for (const from of historical) {
          if (from === fingerprint) continue;
          const exact = prior.find(x => x.before === from && x.after === fingerprint);
          if (!exact) old.push([id, 'no direct approval', from]);
          else if ((exact.compatibleCrops && exact.compatibleCrops[1] !== promptCrops) ||
              (exact.compatibleSchemeCrops && exact.compatibleSchemeCrops[1] !== schemeCrops))
            old.push([id, 'crop fingerprint changed', from]);
        }
      }
      const score = scoreTestSnapshot(pinned, { mode: 'parts', marks: awarded }, verified);
      if (score.awarded !== sum(active) || verified.size !== active.length) addFlag(paper.paper_id, 'export total');
    } catch (error) {
      addFlag(paper.paper_id, 'export ' + error.message);
    }
  }
  return { subject: bundle.subject.subject_id, paper: paper.paper_id, present, resource: !!paper.resources_only,
    total: paper.total_marks, minutes: paperPracticeMinutes(paper), cover, parts: checked, snapshots: snapshotRows, old, flags };
}

const manifest = { revision: rev, rules, subjects: {} };
for (const subject of subjects) {
  const sid = subject.subject_id;
  const bundle = await getBundle(sid);
  const scoped = scopeBundle(bundle, { preferences: { moduleRoutes: { [sid]: { showAll: true } } } });
  const available = testPool(practicePool(scoped), bundle.papersById).filter(q => q.source_type === 'real_past_paper');
  const modes = practiceModes(scoped).modes;
  const entries = modes.length ? testEntries(available, available, bundle.questionsById) : [];
  const editions = testPool(practicePool(scoped, {includeAi:true}), bundle.papersById)
    .filter(q => q.source_type === 'ai_past_paper');
  const aiEntries = modes.length ? testEntries(editions, editions, bundle.questionsById) : [];
  const eligible = new Set([...entries, ...aiEntries].flatMap(e => e.part_ids || [e.question_id]));
  const partsByPaper = Map.groupBy([...bundle.questionsById.values()], q => q.paper_id);
  const visible = new Set(bundle.papers.map(p => p.paper_id));
  const holder = out + '/' + sid;
  mkdirSync(holder, { recursive: true });
  const course = manifest.subjects[sid] = { modes, selectable: eligible.size, cards: entries.length + aiEntries.length, aiCards: aiEntries.length, papers: [] };
  for (const [pid, paper] of bundle.papersById) {
    if (paper.is_sample) { add('demoPapers'); continue; }
    const parts = partsByPaper.get(pid) || [];
    const reportFile = reportIndex.papers[pid]?.file;
    const report = reportFile && read('data/reports/' + reportFile);
    const stamp = hash(JSON.stringify([rules, paper, parts, parts.map(q => eligible.has(q.question_id)),
      visible.has(pid), report, reportIndex.unavailable?.[pid], bundle.spec, imageInputs(parts)]));
    const file = holder + '/' + pid + '.json';
    let result = existsSync(file) ? read(file) : null;
    if (result?.stamp !== stamp) {
      result = await checkPaper(bundle, paper, parts, eligible, visible.has(pid), report);
      result.stamp = stamp;
      writeFileSync(file + '.tmp', JSON.stringify(result));
      renameSync(file + '.tmp', file);
    }
    course.papers.push(pid);
    const ai = paper.paper_type === 'ai_past_paper';
    if (ai) add('aiPapers');
    add('papers');
    add('visible', +result.present);
    add('resource', +result.resource);
    add('routes', result.cover.selectable);
    add('runnable', result.cover.runnable);
    add('rejected', result.cover.rejected);
    add('routeFlags', result.cover.issues.length);
    add('flags', result.flags.length);
    add('snapshotQuestions', Object.keys(result.snapshots).length);
    add('olderReview', result.old.length);
    for (const item of Object.values(result.parts)) {
      add(item.state);
      if (ai) add('ai_' + item.state);
    }
  }
  add('courses');
  invalidateContent();
  if (totals.courses % 25 === 0) console.log(totals.courses, sid, totals.papers, totals.flags);
}
writeFileSync(out + '/manifest.json', JSON.stringify({ ...manifest, totals }, null, 2));
console.log(totals);
