import test from 'node:test';
import assert from 'node:assert/strict';
import { createSession, elapsedMs, pauseTimer, remainingSeconds, retrySession, startTimer, timeLimitMs } from '../js/data/sessions.js';
import { isCompletePaper } from '../js/engine/analytics.js';
import { mistakeEntries } from '../js/ui/student.js';
import { links } from '../js/core/links.js';

for (const [adjustment, seconds] of [[0,4500], [25,5625], [50,6750]]) {
  test(`75-minute paper with +${adjustment}% survives snapshot, pause, resume and retry`, () => {
    let session = createSession({kind:'full_paper', subject_id:'s', timer:'countdown', time_limit_minutes:75, extra_time_percent:adjustment});
    assert.equal(session.base_time_limit_minutes, 75);
    assert.equal(timeLimitMs(session), seconds*1000);
    startTimer(session, 1000);
    assert.equal(remainingSeconds(session, 1000 + seconds*1000 - 1), 0.001);
    assert.equal(remainingSeconds(session, 1000 + seconds*1000), 0);
    assert.equal(remainingSeconds(session, 1000 + seconds*1000 + 1), -0.001);
    pauseTimer(session, 10000);
    session = JSON.parse(JSON.stringify(session));
    assert.equal(elapsedMs(session, 999999), 9000);
    startTimer(session, 1000000);
    assert.equal(remainingSeconds(session, 1003000), seconds-12);
    const retry = retrySession(session);
    assert.equal(timeLimitMs(retry), seconds*1000);
    assert.equal(retry.base_time_limit_minutes, 75);
    assert.equal(retry.extra_time_percent, adjustment);
    assert.equal(retry.timer.elapsed_ms, 0);
    assert.notEqual(retry.session_id, session.session_id);
  });
}
test('legacy and untimed attempts retain their timing meaning', () => {
  const old = {kind:'full_paper', question_ids:[], time_limit_minutes:75, timer:{mode:'countdown', elapsed_ms:1000, running_since:null}};
  assert.equal(remainingSeconds(old),4499);
  assert.equal(timeLimitMs(retrySession(old)),4500000);
  assert.equal(remainingSeconds(createSession({timer:'off', extra_time_percent:25})),null);
  assert.equal(createSession({timer:'countdown', time_limit_minutes:75, extra_time_percent:999}).time_limit_minutes,75);
});
test('exclusions block new full sittings unless explicit choice-aware complete coverage exists', () => {
  const partial = {total_marks:90, excluded_questions:[{marks:1}]};
  assert.equal(isCompletePaper(partial),false);
  assert.equal(isCompletePaper({...partial, coverage_status:'complete', available_marks:90}),true);
  assert.equal(isCompletePaper({...partial, coverage_status:'complete', available_marks:89}),false);
  assert.equal(isCompletePaper({resources_only:true, total_marks:70}),false);
});
test('mistakes use latest valid marks, linked parts and eligible subject/tier scope', () => {
  const paper = {paper_id:'p', paper_type:'real_past_paper', tier:'Higher'};
  const questions = ['missed','corrected','unmarked','other'].map(question_id => ({question_id,paper_id:'p', source_type:'real_past_paper', marks:4, content:{question_html:'Q',mark_scheme_html:'MS'}}));
  const bundle = {subject:{subject_id:'s',has_written_exam:true,practice_modes:['individual']}, questions:questions.slice(0,3),questionsById:new Map(questions.map(q=>[q.question_id,q])),papersById:new Map([['p',paper]])};
  const attempt=(id,mark,date)=>({question_id:id,marks_awarded:mark,max_marks:4,timestamp:date});
  const progress={preferences:{},question_attempts:[attempt('missed',3,'1'),attempt('missed',null,'3'),attempt('corrected',1,'1'),attempt('corrected',4,'2'),attempt('other',0,'1')]};
  assert.deepEqual(mistakeEntries(bundle,progress,'Higher').map(q=>q.question_id),['missed']);
  assert.deepEqual(mistakeEntries(bundle,progress,'Foundation'),[]);
  assert.match(links.mistakes('s','Higher'),/subject=s.*mode=individual.*tier=Higher.*mistakes=1/);
});
