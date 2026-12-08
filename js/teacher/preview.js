// Teacher terminal preview, for teachers whose school is not a partner school.
// #/teacher-preview swaps the terminal's Supabase calls for an in-browser example class with
// pretend pupils (js/teacher/preview-data.js). Nothing is read from or written to the database
// for the class. Leaving the /teacher pages ends the preview (see main.js).
import * as api from '../data/api.js';
import { SUBJECT, createPreviewRpc } from './preview-data.js';

const TITLE = 'Example: memory check';

/** Real questions from the example subject: three homework parts and some pretend revision. */
async function loadExample() {
  const [repo, setup] = await Promise.all([import('../data/content-repository.js'), import('../ui/homework-setup.js?v=homework-manage-1')]);
  const bundle = await repo.getBundle(SUBJECT);
  const single = q => { try { return setup.homeworkSnapshot(bundle, [q.question_id], 'x').groups.flatMap(g => g.parts).length === 1; } catch { return false; } };
  const usable = [...bundle.questionsById.values()].filter(q => !q.is_sample && Number.isInteger(q.marks) && q.marks > 0);
  const standalone = usable.filter(single);
  const ids = [...standalone.filter(q => q.marks >= 2 && q.marks <= 4).slice(3, 5), ...standalone.filter(q => q.marks === 16).slice(0, 1)].map(q => q.question_id);
  const snapshot = setup.homeworkSnapshot(bundle, ids, TITLE);
  // Spread the pretend revision across the bank so several spec points have marks.
  const pool = usable.filter(q => q.marks <= 12 && !ids.includes(q.question_id));
  const step = Math.max(1, Math.floor(pool.length / 24));
  const practice = pool.filter((_, i) => i % step === 0).slice(0, 24).map(q => ({
    question_id: q.question_id, marks: q.marks, difficulty: q.difficulty || null, spec_points: q.primary_spec_points || [] }));
  const paperRecord = [...bundle.papersById.values()].find(p => !p.is_official_sample && Number(p.total_marks) > 0);
  const paper = paperRecord ? { paper_id: paperRecord.paper_id, title: paperRecord.title, paper_type: paperRecord.paper_type || null, max_marks: Number(paperRecord.total_marks) } : null;
  return { snapshot, practice, paper };
}

let rpc;
export function startPreview() {
  api.setTeacherPreview(rpc ??= createPreviewRpc(loadExample));
  if (document.getElementById('teacher-preview-bar')) return;
  const bar = document.createElement('div');
  bar.id = 'teacher-preview-bar';
  bar.className = 'preview-bar';
  bar.setAttribute('role', 'status');
  bar.innerHTML = '<b>Teacher terminal preview</b><span>Example class and pretend pupils. Nothing you do here is saved.</span><a class="btn btn--sm" href="#/">Leave preview</a>';
  document.body.prepend(bar);
}

export function endPreview() {
  api.setTeacherPreview(null);
  document.getElementById('teacher-preview-bar')?.remove();
}

/** The #/teacher-preview route: start the preview and open the terminal. */
export function mount(_element, context) {
  startPreview();
  context.navigate('/teacher', { replace: true });
}
