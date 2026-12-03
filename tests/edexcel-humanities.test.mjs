import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, readdirSync } from 'node:fs';
import { test } from 'node:test';
import { assessmentResourceLinks } from '../js/ui/assessment-resources.js';
import { paperChoiceGroups, paperQuestionSelection, paperSessionQuestionIds } from '../js/engine/paper-choice.js';
import { sectionsFor } from '../js/engine/examiner-report.js';
import { createSpecIndex } from '../js/engine/spec-index.js';
import { validateBundle } from '../js/data/schema.js';

const read = path => JSON.parse(readFileSync(new URL(`../${path}`, import.meta.url), 'utf8'));
const ids = {
  geography: 'EDX_ALEVEL_GEOG_9GE0',
  spanish: 'EDX_ALEVEL_SPAN_9SP0',
};
const paperRows = subject => read(`data/papers/${ids[subject]}.json`);
const banks = subject => {
  const slug = `edexcel${subject}`;
  return readdirSync(new URL(`../data/packs/${slug}`, import.meta.url)).filter(name => name.endsWith('.json'))
    .map(file => read(`data/packs/${slug}/${file}`));
};

test('Pearson archives separate released written papers, restricted materials and independent assessments', () => {
  for (const [subject, id] of Object.entries(ids)) {
    const rows = paperRows(subject);
    const written = rows.filter(paper => !paper.resources_only);
    assert.equal(written.length, subject === 'geography' ? 27 : 18);
    assert.ok(rows.every(paper => paper.subject_id === id && paper.year !== 2026));
    assert.ok(written.every(paper => paper.full_paper_pdf_url && paper.full_mark_scheme_pdf_url));
    assert.ok(rows.filter(paper => paper.resources_only).every(paper => !paper.full_paper_pdf_url && !paper.question_ids.length));
    for (const link of written.flatMap(paper => [paper.full_paper_pdf_url, paper.full_mark_scheme_pdf_url])) {
      assert.ok(!link.includes('/secure/'));
      if (!link.startsWith('https://')) {
        assert.match(readFileSync(new URL(`../${link}`, import.meta.url)).subarray(0, 5).toString(), /%PDF-/);
      }
    }
    const inventory = read(`data/imports/edexcel-${subject}/inventory.json`);
    const restricted = inventory.records.filter(row => row.series === 'June-2026');
    assert.ok(restricted.length > 0 && restricted.every(row => row.availability === 'restricted' && !row.sha256));
  }
  assert.ok(paperRows('geography').filter(row => !row.resources_only).every(row => row.resource_booklet_pdf_url));
});

test('Spanish Paper 1 audio and transcripts occupy separate pre-attempt and review link sets', () => {
  const p1 = paperRows('spanish').filter(row => row.paper_code === 'P1');
  const sample = p1.find(paper => paper.is_official_sample);
  const sampleAudio = sample.assessment_resources.find(resource => resource.kind === 'listening_audio');
  const sampleBytes = readFileSync(new URL(`../${sampleAudio.url}`, import.meta.url));
  assert.equal(createHash('sha256').update(sampleBytes).digest('hex'), sample.source_provenance.listening_audio.mp3_sha256);
  assert.equal(p1.length, 9);
  for (const paper of p1) {
    const inAttempt = assessmentResourceLinks(paper).join('');
    const inReview = assessmentResourceLinks(paper, { review: true }).join('');
    assert.match(inAttempt, /listening/i, paper.paper_id);
    assert.doesNotMatch(inAttempt, /transcript/i, paper.paper_id);
    assert.match(inReview, /transcript/i, paper.paper_id);
  }
});

test('practice pack IDs, specification references and images resolve to the same verified paper', () => {
  for (const [subject, id] of Object.entries(ids)) {
    const slug = `edexcel${subject}`;
    const spec = read(`data/specs/${id}.json`);
    const specIds = new Set(spec.sections.flatMap(section => [
      ...section.topics.map(topic => topic.id),
      ...section.topics.flatMap(topic => topic.points.map(point => point.id)),
    ]));
    const specificationIndex = createSpecIndex();
    specificationIndex.add(spec);
    const covered = new Set();
    for (const pack of banks(subject)) {
      const [paper] = pack.papers;
      assert.ok(!covered.has(paper.paper_id));
      covered.add(paper.paper_id);
      assert.deepEqual(paper.question_ids, pack.questions.map(question => question.question_id));
      const questionsById = new Map(pack.questions.map(question => [question.question_id, question]));
      const issues = validateBundle({ subject: { subject_id: id }, papers: [paper], questions: pack.questions, questionsById }, specificationIndex);
      assert.deepEqual(issues.filter(issue => issue.severity === 'error' || issue.level === 'error'), [], paper.paper_id);
      const assets = read(`data/${slug}-assets/${paper.paper_id}.json`).assets;
      for (const [key, asset] of Object.entries(assets)) {
        const buffer = Buffer.from(asset.base64, 'base64');
        assert.equal(buffer.subarray(8, 12).toString(), 'WEBP', key);
        assert.equal(createHash('sha256').update(buffer).digest('hex'), asset.sha256, key);
      }
      for (const question of pack.questions) {
        assert.equal(question.subject_id, id);
        assert.equal(question.paper_id, paper.paper_id);
        assert.ok(question.marks > 0);
        for (const tag of [...question.primary_spec_points, ...(question.crossover_spec_points || [])]) {
          assert.ok(specIds.has(tag), `${question.question_id}: ${tag}`);
        }
        assert.ok(assets[question.content.question_image_url.split('/').at(-1)]);
        assert.ok(assets[question.content.mark_scheme_image_url.split('/').at(-1)]);
      }
    }
  }
});

test('2018 Geography Paper 2 chooses exactly two routes and keeps the prerequisite scored separately', () => {
  const pack = banks('geography').find(item => item.papers[0].paper_id === 'EDX_9GE0_2018_JUNE_02');
  const [paper] = pack.papers;
  const byId = new Map(pack.questions.map(question => [question.question_id, question]));
  assert.equal(paper.total_marks, 105);
  const groups = paperChoiceGroups(paper);
  assert.equal(groups.length, 2);
  for (const first of [0, 1]) {
    for (const second of [0, 1]) {
      const selected = paperQuestionSelection(paper, groups, [[first], [second]], byId);
      assert.deepEqual(paperSessionQuestionIds(paper, selected, byId), selected);
      assert.equal(selected.reduce((sum, id) => sum + byId.get(id).marks, 0), 105);
    }
  }
  const [prerequisite, followUp] = pack.questions.filter(question => question.question_number === '2');
  assert.deepEqual(followUp.depends_on_question_ids, [prerequisite.question_id]);
  assert.deepEqual([prerequisite.marks, followUp.marks], [4, 12]);

  const report = read(`data/reports/edexcelgeography/${paper.paper_id}.json`);
  const comment = sectionsFor(followUp, report);
  assert.equal(comment.scope, 'part');
  assert.ok(comment.matches.length);
  assert.ok(comment.matches.every(({ section }) => section.targets.some(target => target.q === '2' && target.part !== '(a)(i)')));
});

test('each Spanish Paper 2 requires the translation and two different works for 120 raw marks', () => {
  for (const pack of banks('spanish').filter(pack => pack.papers[0].paper_code === 'P2')) {
    const [paper] = pack.papers;
    const byId = new Map(pack.questions.map(question => [question.question_id, question]));
    assert.equal(paper.total_marks, 120);
    assert.equal(pack.questions.length, 51);
    assert.equal(pack.questions[0].marks, 20);
    assert.ok(pack.questions.slice(1).every(question => question.marks === 50));
    const [translation] = paper.question_ids;
    const groups = paperChoiceGroups(paper);
    const [group] = groups;
    assert.equal(groups.length, 1);
    assert.equal(group.count, 2);
    assert.equal(group.options.length, 50);
    assert.deepEqual(paperSessionQuestionIds(paper, paper.question_ids, byId), []);
    assert.ok(paper.full_paper_pdf_url);
    group.options.forEach(([first], i) => {
      group.options.slice(i + 1).forEach(([second], offset) => {
        const workA = byId.get(first).work;
        const workB = byId.get(second).work;
        const valid = workA.id !== workB.id && [workA.type, workB.type].includes('text');
        const expected = valid ? [translation, first, second] : null;
        assert.deepEqual(paperQuestionSelection(paper, groups, [[i, i + offset + 1]], byId), expected);
        assert.deepEqual(paperSessionQuestionIds(paper, [translation, first, second], byId), expected || []);
        assert.deepEqual(paperSessionQuestionIds(paper, [first, second], byId), []);
      });
    });
  }
});


test('a Spanish Paper 2 choice receives feedback matching its printed question and alternative', () => {
  const pack = banks('spanish').find(item => item.papers[0].paper_id === 'EDX_9SP0_2025_JUNE_02');
  const [paper] = pack.papers;
  const essay = pack.questions.find(question => question.question_number === '2' && question.part_label === '(a)');
  const report = read(`data/reports/edexcelspanish/${paper.paper_id}.json`);
  const result = sectionsFor(essay, report);
  assert.ok(result.matches.length);
  assert.ok(result.matches.every(({ section }) => section.targets.some(target => target.q === '2' && target.part !== '(b)')));
});

test('every released written booklet has a staged pack and legal Geography routes reconcile', () => {
  for (const subject of Object.keys(ids)) {
    const archive = paperRows(subject).filter(paper => !paper.resources_only);
    const packs = banks(subject);
    assert.deepEqual(packs.map(pack => pack.papers[0].paper_id).sort(), archive.map(paper => paper.paper_id).sort());
    for (const { papers: [paper], questions } of packs) {
      assert.ok(questions.every(question => question.is_official_sample === paper.is_official_sample ||
        (!question.is_official_sample && !paper.is_official_sample)), paper.paper_id);
      if (subject === 'spanish' && paper.paper_code === 'P2') continue;
      const byId = new Map(questions.map(question => [question.question_id, question]));
      const groups = paperChoiceGroups(paper);
      let routes = [[]];
      for (const group of groups) {
        assert.equal(group.count, 1, paper.paper_id);
        routes = routes.flatMap(route => group.options.map((_, idx) => [...route, [idx]]));
      }
      for (const route of routes) {
        const chosen = paperQuestionSelection(paper, groups, route, byId);
        assert.ok(chosen?.length, paper.paper_id);
        assert.deepEqual(paperSessionQuestionIds(paper, chosen, byId), chosen, paper.paper_id);
        assert.equal(chosen.reduce((marks, id) => marks + byId.get(id).marks, 0), paper.total_marks, paper.paper_id);
      }
    }
  }
});


test('only reviewed Pearson packs are available in Practice while the publisher archive stays visible', () => {
  const registered = read('data/packs/index.json').packs;
  const ignore = readFileSync(new URL('../.assetsignore', import.meta.url), 'utf8').split('\n');
  const geography = registered.filter(row => row.subject_id === ids.geography);
  const spanish = registered.filter(row => row.subject_id === ids.spanish);
  assert.equal(geography.length, 20);
  assert.equal(spanish.length, 18);
  const included = new Set(geography.map(row => row.file.split('/').at(-1)));
  const deferred = paperRows('geography').filter(paper => !paper.resources_only && !included.has(paper.paper_id + '.json'));
  assert.equal(deferred.length, 7);
  for (const paper of deferred) {
    assert.ok(paper.full_paper_pdf_url && !paper.question_ids.length, paper.paper_id);
    assert.ok(ignore.includes('/data/edexcelgeography-assets/' + paper.paper_id + '.json'));
    assert.ok(ignore.includes('/data/packs/edexcelgeography/' + paper.paper_id + '.json'));
  }
});
