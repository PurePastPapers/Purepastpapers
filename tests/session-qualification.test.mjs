import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import { sessionQualification } from '../js/ui/views/session.js';

const readJson = async (path) => JSON.parse(await readFile(new URL(path, import.meta.url), 'utf8'));

test('individual-question session headers use the included papers’ qualification', async () => {
  const [subjects, asPack, aLevelPack, gcsePack] = await Promise.all([
    readJson('../data/subjects.json'),
    readJson('../data/packs/biology/EDX_8BN0_2019_JUNE_02.json'),
    readJson('../data/packs/biology/EDX_9BN0_2019_JUNE_03.json'),
    readJson('../data/packs/aqagcsebio/AQA_8461_2021_NOVEMBER_2H.json'),
  ]);
  const biology = subjects.find((subject) => subject.subject_id === 'EDX_ALEVEL_BIOL_9BN0');
  const gcseBiology = subjects.find((subject) => subject.subject_id === 'AQA_GCSE_BIOL_8461');
  const asPaper = asPack.papers[0];
  const aLevelPaper = aLevelPack.papers[0];
  const gcsePaper = gcsePack.papers[0];
  const asQuestion = asPack.questions.find((question) => question.question_id === 'EDX_8BN0_2019_JUNE_02_Q06_U03');
  const aLevelQuestion = aLevelPack.questions[0];
  const gcseQuestion = gcsePack.questions[0];

  const biologyPapers = [asPaper, aLevelPaper];
  const biologyPapersById = new Map(biologyPapers.map((paper) => [paper.paper_id, paper]));
  const qualification = (questions) => sessionQualification({
    questions,
    papersById: biologyPapersById,
    papers: biologyPapers,
    subject: biology,
  });

  assert.deepEqual(qualification([asQuestion]), { level: 'AS', code: '8BN0' });
  assert.deepEqual(qualification([aLevelQuestion]), { level: 'A-Level', code: '9BN0' });
  assert.deepEqual(qualification([asQuestion, aLevelQuestion]), { level: '', code: '' });

  const gcsePapers = [gcsePaper];
  assert.deepEqual(sessionQualification({
    questions: [gcseQuestion],
    papersById: new Map([[gcsePaper.paper_id, gcsePaper]]),
    papers: gcsePapers,
    subject: gcseBiology,
  }), { level: 'GCSE', code: '' });
});

test('full-paper sessions retain the paper qualification header when questions are indexed', async () => {
  const [subjects, asPack] = await Promise.all([
    readJson('../data/subjects.json'),
    readJson('../data/packs/biology/EDX_8BN0_2019_JUNE_02.json'),
  ]);
  const aLevelPack = await readJson('../data/packs/biology/EDX_9BN0_2019_JUNE_03.json');
  const subject = subjects.find((entry) => entry.subject_id === 'EDX_ALEVEL_BIOL_9BN0');
  const sessionPaper = asPack.papers[0];

  assert.deepEqual(sessionQualification({
    sessionPaper,
    // Indexed questions are present for this paper type; the explicitly chosen paper remains
    // the qualification source, matching the previous whole-paper header behavior.
    questions: [aLevelPack.questions[0]],
    papersById: new Map([
      [sessionPaper.paper_id, sessionPaper],
      [aLevelPack.papers[0].paper_id, aLevelPack.papers[0]],
    ]),
    papers: [sessionPaper, aLevelPack.papers[0]],
    subject,
  }), { level: 'AS', code: '8BN0' });
});

test('international and shared assessment identities use the paper level and eligible routes', () => {
  const international = { paper_id: 'i', level: 'International GCSE', qualification_code: '4MA1' };
  const shared = { paper_id: 's', level: 'Level 3', qualification_code: 'H019', eligible_qualification_codes: ['H019', 'H119'] };
  const other = { paper_id: 't', level: 'Level 3', qualification_code: 'H119' };
  const label = (subject, papers, questions) => sessionQualification({
    subject, papers, questions, papersById: new Map(papers.map(paper => [paper.paper_id, paper])),
  });
  assert.deepEqual(label({ level: 'GCSE', qualifications: [{ code: '4MA1', label: 'International GCSE' }] }, [international], [international]), { level: 'International GCSE', code: '' });
  const subject = { level: 'Level 3', qualifications: [{ code: 'H019' }, { code: 'H119' }] };
  assert.deepEqual(label(subject, [shared, other], [shared]), { level: 'Level 3', code: 'H019/H119' });
  assert.deepEqual(label(subject, [shared, other], [shared, other]), { level: '', code: '' });
});
