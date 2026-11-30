import test from 'node:test';
import assert from 'node:assert/strict';
import * as api from '../js/data/api.js';
import { createSession, finishSession } from '../js/data/sessions.js';
import { boundaryMarks } from '../js/engine/grades.js';
import { gradeLabel } from '../js/ui/grade-label.js';
import { questionReportDetails, reportProblemLink } from '../js/ui/question-report.js';
import { links } from '../js/core/links.js';

const paper = {paper_id:'p', total_marks:75, board:'Edexcel', year:2024, series:'June', spec_code:'9MA0', paper_code:'X', grade_boundaries:[{grade:'A',raw_mark:51},{grade:'B',raw_mark:42}], grade_boundary_source:{kind:'notional_component',max_marks:75,series:'June 2024',component_code:'X', qualification_code:'9MA0', board:'Edexcel', grades:['A','B'], document:'June 2024 boundaries', page:1, url:'https://example.org/boundaries.pdf'}};
const subject = {subject_id:'s',subject:'Maths',board:'Edexcel',spec_code:'9MA0',grade_scheme:'alevel'};
const makeStorage=()=>{const data=new Map();return {getItem:k=>data.get(k)||null,setItem:(k,v)=>data.set(k,String(v)),removeItem:k=>data.delete(k)}};

test('finished sessions save exact raw grade and its basis at boundary and one below', async()=>{
  globalThis.localStorage=makeStorage();
  await api.init();
  const threshold=boundaryMarks(paper,subject).rows[0].raw_mark;
  for (const [mark,expected] of [[threshold,'A'],[threshold-1,'B']]) {
    const session=createSession({kind:'full_paper',subject_id:'s',paper_id:'p',total_marks:75});
    const result=await finishSession(session,{questions:[],subject,paper,totalAwarded:mark});
    assert.equal(result.grade,expected);
    assert.equal(result.grade_basis,'board_notional');
    assert.equal(result.grade_source.component_code,'X');
  }
  assert.equal(api.getProgress().paper_attempts[0].grade_basis,'board_notional');
  assert.equal(gradeLabel(api.getProgress().paper_attempts[0]),'Board-published notional component grade');
  assert.match(gradeLabel({grade:'A'}),/unverified/);
});
test('custom tests never inherit an exact-paper board grade', async()=>{
  globalThis.localStorage=makeStorage();
  await api.init();
  const session=createSession({kind:'custom_test',subject_id:'s',paper_id:'p',total_marks:75});
  const result=await finishSession(session,{questions:[],subject,paper,totalAwarded:51});
  assert.equal(result.grade_basis,null);
  assert.equal(result.grade,null);
});
test('problem reports allow only public source context, including multipart references',()=>{
  const q={question_id:'q',paper_id:'p',question_number:2,part_label:'(b)(i)',qualification_code:'9MA0',answer:'private',email:'private',session_id:'private',marks_awarded:1};
  const details=questionReportDetails(subject,paper,q);
  assert.deepEqual(Object.keys(details),['kind','board','qualification','subject','paper','question','reference','url']);
  assert.match(details.url,/#\/paper\/s\/p$/);
  assert.ok(!JSON.stringify(details).includes('private'));
  assert.equal(reportProblemLink(subject,paper,q),'');
  const old=links.contact;
  links.contact=(params)=>`/contact/?${new URLSearchParams(params)}`;
  assert.match(reportProblemLink(subject,paper,q).markup,/Report a problem/);
  if (old) links.contact=old; else delete links.contact;
});
