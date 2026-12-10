// Teacher terminal preview, for teachers whose school is not a partner school.
// #/teacher-preview swaps the terminal's Supabase calls for an in-browser example class with
// pretend pupils. Nothing is read from or written to the database. Leaving the /teacher pages
// ends the preview (see main.js).
import * as api from '../data/api.js';

const SUBJECT = 'AQA_ALEVEL_PSYCH_7182';
export const PREVIEW_SAVE_MESSAGE = 'This is a preview, so nothing is saved. Teacher accounts are for partner schools.';
const WRITES = new Set(['slt_set_course', 'teacher_create_class', 'teacher_create_group', 'teacher_create_homework', 'teacher_create_personalised_homework', 'teacher_delete_group',
  'teacher_remove_member', 'teacher_save_homework_review', 'teacher_set_group_member']);

const iso = days => new Date(Date.now() + days * 86400000).toISOString();
const pupils = [
  { student_id: 'p1', display_name: 'Amelia Hart', sharing: true },
  { student_id: 'p2', display_name: 'Ben Okafor', sharing: false },
  { student_id: 'p3', display_name: 'Chloe Singh', sharing: true },
  { student_id: 'p4', display_name: 'Dylan Price', sharing: false },
];
const klass = { id: 'preview-class', name: 'Example: Year 13 Psychology', join_code: 'ABCDEF1234', members: pupils,
  groups: [{ id: 'preview-group', name: 'Needs support', student_ids: ['p2', 'p4'] }] };

let snapshots;
function homework() {
  snapshots ??= (async () => {
    const repo = await import('../data/content-repository.js');
    const hw = await import('../ui/views/homework.js?v=teacher-2-status');
    const bundle = await repo.getBundle(SUBJECT);
    const single = q => { try { return hw.homeworkSnapshot(bundle, [q.question_id], 'x').groups.flatMap(g => g.parts).length === 1; } catch { return false; } };
    const qs = [...bundle.questionsById.values()].filter(q => !q.is_sample && Number.isInteger(q.marks) && single(q));
    const ids = [...qs.filter(q => q.marks >= 2 && q.marks <= 4).slice(3, 5), ...qs.filter(q => q.marks === 16).slice(0, 1)].map(q => q.question_id);
    return hw.homeworkSnapshot(bundle, ids, 'Example: memory check');
  })();
  return snapshots;
}
const answers = (snap, marks) => snap.groups.flatMap(g => g.parts).map((p, i) => ({ question_id: p.id, mark: Math.min(p.maxMarks, marks[i]), max_marks: p.maxMarks,
  lost_marks: p.maxMarks - Math.min(p.maxMarks, marks[i]), topics: p.topics, spec_points: p.specPoints, opened_at: iso(-1) }));

async function rpc(name, params) {
  if (WRITES.has(name)) throw new Error(PREVIEW_SAVE_MESSAGE);
  switch (name) {
    case 'teacher_status': return { is_teacher: true };
    case 'my_school': return null;
    case 'school_courses': return null;
    case 'slt_school_summary': case 'slt_school_subject': throw new Error('Whole-school progress is not available in the preview.');
    case 'teacher_classes': return [klass];
    case 'teacher_class': return klass;
    case 'teacher_list_homework': return [{ homework_id: 'preview-hw', title: 'Example: memory check', kind: 'test', due_at: iso(-1) }];
    case 'teacher_list_personalised_homework': return [];
    case 'teacher_homework_review_grades': return [];
    case 'teacher_student_summary': return { question_attempts: 214, paper_attempts: 6, flashcard_reviews: 388, activity_last_7_days: 41, last_practised: iso(-1),
      subjects: [{ subject_id: SUBJECT, activity_count: 180, last_practised: iso(-1), scores: [{ provenance: 'self_marked', marks_awarded: 412, max_marks: 590, marks_lost: 178 }] }] };
    case 'teacher_homework_results': {
      const snap = await homework();
      return { homework_id: 'preview-hw', class_id: klass.id, title: 'Example: memory check', due_at: iso(-1), snapshot: snap, students: [
        { student_id: 'p1', started_at: iso(-2.1), submitted_at: iso(-2), answers: answers(snap, [2, 3, 11]) },
        { student_id: 'p2', started_at: iso(-0.9), submitted_at: iso(-0.8), answers: answers(snap, [1, 2, 6]) },
        { student_id: 'p3', started_at: iso(-1.5) }, { student_id: 'p4' }] };
    }
    case 'teacher_review_homework': {
      const snap = await homework();
      return { title: 'Example: memory check', submitted_at: iso(-2), snapshot: snap, answers: answers(snap, [2, 3, 11]).map(a => ({ ...a, typed_answer: 'An example answer from a pretend pupil.' })) };
    }
    default: return [];
  }
}

export function startPreview() {
  api.setTeacherPreview(rpc);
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
