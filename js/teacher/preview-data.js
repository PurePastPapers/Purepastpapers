// Example data for the Teacher terminal preview (js/teacher/preview.js). Pure: no DOM, no
// network. createPreviewRpc answers each terminal call in the shape the real Supabase function
// returns (see supabase/migrations), so every terminal page can render. Saves are refused.
//
// Every name api.js sends through terminalRpc must be answered (rpc.reads), in WRITES or in OWN_ACCOUNT, or the
// preview test (tests/teacher-preview.test.mjs) fails. That stops a new terminal call from
// silently getting the wrong shape in the preview.

export const SUBJECT = 'AQA_ALEVEL_PSYCH_7182';
export const CLASS_ID = 'preview-class';
export const HOMEWORK_ID = 'preview-hw';
export const PREVIEW_SAVE_MESSAGE = 'This is a preview, so nothing is saved. Teacher accounts are for partner schools.';
export const PREVIEW_UNAVAILABLE_MESSAGE = 'This part of the terminal is not in the preview.';

/** Calls about the signed-in account itself. They still go to the server during the preview. */
export const OWN_ACCOUNT = new Set([
  'notifications_summary', 'notifications_list', 'notifications_mark_read', 'notification_prefs', 'notification_set_pref',
  'teacher_my_classes', 'teacher_join_class', 'teacher_leave_class', 'teacher_set_sharing',
  'teacher_application_status', 'teacher_apply', 'teacher_withdraw_application',
  'student_list_homework', 'student_list_personalised_homework', 'student_start_homework', 'student_reveal_homework_answer',
  'student_submit_homework', 'student_pin_personalised_homework', 'student_reveal_personalised_answer',
  'student_submit_personalised_homework', 'student_class_average', 'student_homework_reviews',
  'owner_teacher_requests', 'owner_decide_teacher_request', 'owner_teachers', 'owner_remove_teacher', 'owner_set_staff_role',
]);

/** Terminal calls that change something. The preview refuses them with PREVIEW_SAVE_MESSAGE. */
export const WRITES = new Set([
  'teacher_set_subjects', 'teacher_create_class', 'teacher_update_class', 'teacher_set_ai', 'teacher_new_join_code',
  'teacher_archive_class', 'teacher_delete_class', 'teacher_add_teacher', 'teacher_cancel_invite', 'teacher_answer_invite',
  'teacher_remove_teacher', 'teacher_make_owner', 'teacher_stop_teaching', 'teacher_set_extra_time',
  'teacher_set_homework_time_limit', 'teacher_remove_member', 'slt_set_course',
  'teacher_create_homework', 'teacher_create_homework_scheduled', 'teacher_create_personalised_homework',
  'teacher_create_personalised_homework_scheduled', 'teacher_update_homework', 'teacher_extend_homework',
  'teacher_delete_homework', 'teacher_save_homework_review', 'teacher_remind_homework',
]);

const DAY = 86400000;
const PUPILS = [
  { student_id: 'p1', display_name: 'Amelia Hart', sharing: true, marks: [2, 3, 11], submitted: -2, started: -2.05 },
  { student_id: 'p2', display_name: 'Ben Okafor', sharing: false, marks: [1, 2, 6], submitted: -0.8, started: -0.9 },
  { student_id: 'p3', display_name: 'Chloe Singh', sharing: true, started: -1.5 },
  { student_id: 'p4', display_name: 'Dylan Price', sharing: false },
];
const TITLE = 'Example: memory check';

/**
 * loadExample() resolves to { snapshot, practice, paper }:
 *   snapshot  a homework snapshot (js/ui/homework-setup.js homeworkSnapshot) with three parts;
 *   practice  [{ question_id, marks, difficulty, spec_points }] questions from SUBJECT for pretend revision;
 *   paper     { paper_id, title, paper_type, max_marks } or null, for one pretend past paper.
 */
export function createPreviewRpc(loadExample, now = () => Date.now()) {
  let example;
  const load = () => (example ??= Promise.resolve().then(loadExample).catch((error) => { example = null; throw error; }));
  const iso = (days) => new Date(now() + days * DAY).toISOString();
  const dueAt = () => iso(-1);
  const pupil = (id) => PUPILS.find((p) => p.student_id === id);

  const klass = () => ({
    id: CLASS_ID, name: 'Example: Year 13 Psychology', join_code: 'ABCDEF1234', subject_id: SUBJECT,
    ai_enabled: false, joining_open: true, accept_late: true, show_class_average: true, mark_by_question: true,
    archived: false, default_marking: 'self', default_scheme_visibility: 'each', is_owner: true,
  });
  const members = () => PUPILS.map(({ student_id, display_name, sharing }) => ({ student_id, display_name, sharing }));
  const parts = (snapshot) => snapshot.groups.flatMap((g) => g.parts);
  const answers = (snapshot, p) => parts(snapshot).map((part, i) => {
    const mark = Math.min(part.maxMarks, p.marks[i] ?? 0);
    return { question_id: part.id, mark, max_marks: part.maxMarks, lost_marks: part.maxMarks - mark,
      topics: part.topics || [], spec_points: part.specPoints || [], source: 'self_marked', ai_mark: null, needs_check: false };
  });
  const maxMarks = (snapshot) => parts(snapshot).reduce((sum, part) => sum + (Number(part.maxMarks) || 0), 0);
  const submittedPupils = () => PUPILS.filter((p) => p.marks);

  // Pretend revision for pupils who share their Data Hub: a spread of strong and weak marks.
  const practice = (ex, p) => ex.practice.map((q, i) => {
    const seed = (i * 7 + p.student_id.charCodeAt(1) * 13) % 10; // 0..9, stable per pupil and question
    const marks = Math.round((q.marks * seed) / 9);
    return { question_id: q.question_id, subject_id: SUBJECT, marks_awarded: marks, max_marks: q.marks, difficulty: q.difficulty || null,
      marked_by: 'self', timestamp: iso(-(i % 12) - 0.3) };
  });
  const hubRecords = (ex) => [
    ...submittedPupils().flatMap((p) => answers(ex.snapshot, p).map((a) => ({ student_id: p.student_id, question_id: a.question_id,
      marks_awarded: a.mark, max_marks: a.max_marks, timestamp: iso(p.submitted), source: 'homework', marked_by: 'self',
      homework_id: HOMEWORK_ID, feedback: null }))),
    ...PUPILS.filter((p) => p.sharing).flatMap((p) => practice(ex, p).map((a) => ({ student_id: p.student_id, question_id: a.question_id,
      marks_awarded: a.marks_awarded, max_marks: a.max_marks, timestamp: a.timestamp, source: 'practice', marked_by: 'self',
      homework_id: null, feedback: null }))),
  ];
  // Mean of each pupil's score on their latest attempt at every question (teacher_class_hub_summary).
  const classAverage = (records) => {
    const latest = new Map();
    for (const r of [...records].sort((a, b) => (a.timestamp < b.timestamp ? -1 : 1))) latest.set(`${r.student_id}|${r.question_id}`, r);
    const byPupil = new Map();
    for (const r of latest.values()) {
      const t = byPupil.get(r.student_id) || { got: 0, max: 0 };
      t.got += r.marks_awarded; t.max += r.max_marks; byPupil.set(r.student_id, t);
    }
    const pcts = [...byPupil.values()].filter((t) => t.max > 0).map((t) => (100 * t.got) / t.max);
    return pcts.length ? Math.round((10 * pcts.reduce((a, b) => a + b, 0)) / pcts.length) / 10 : null;
  };
  // The homework spec point with the lowest mean score, judged on at least two pupils.
  const weakest = (snapshot) => {
    const byLabel = new Map();
    for (const p of submittedPupils()) {
      for (const a of answers(snapshot, p)) {
        for (const sp of a.spec_points) {
          if (typeof sp?.label !== 'string') continue;
          const pupils = byLabel.get(sp.label) || new Map();
          const t = pupils.get(p.student_id) || { got: 0, max: 0 };
          t.got += a.mark; t.max += a.max_marks; pupils.set(p.student_id, t); byLabel.set(sp.label, pupils);
        }
      }
    }
    const scored = [...byLabel].filter(([, pupils]) => pupils.size >= 2)
      .map(([label, pupils]) => [label, [...pupils.values()].reduce((s, t) => s + t.got / t.max, 0) / pupils.size])
      .sort((a, b) => a[1] - b[1] || a[0].localeCompare(b[0]));
    return scored[0]?.[0] || null;
  };
  const homeworkSummary = (ex) => {
    const total = maxMarks(ex.snapshot);
    const got = submittedPupils().reduce((s, p) => s + answers(ex.snapshot, p).reduce((t, a) => t + a.mark, 0), 0);
    return {
      homework_id: HOMEWORK_ID, personalised: false, title: TITLE, kind: 'test', due_at: dueAt(), marking: 'self', set_by: null,
      recipients: PUPILS.length, submitted: submittedPupils().length, started: PUPILS.filter((p) => p.started && !p.marks).length,
      to_review: 0, average_pct: total ? Math.round((100 * got) / (total * submittedPupils().length)) : null,
    };
  };
  const pupilHomework = (ex, p) => [{
    homework_id: HOMEWORK_ID, personalised: false, title: TITLE, kind: 'test', due_at: dueAt(),
    started_at: p.started != null ? iso(p.started) : null, submitted_at: p.marks ? iso(p.submitted) : null,
    marks: p.marks ? answers(ex.snapshot, p).reduce((s, a) => s + a.mark, 0) : null, max_marks: maxMarks(ex.snapshot),
  }];

  const reads = {
    teacher_status: () => ({ is_teacher: true }),
    teacher_my_subjects: () => ({ subjects: [SUBJECT], applied: [] }),
    my_school: () => null,
    school_courses: () => null,
    slt_school_summary: () => { throw new Error('Whole-school progress is not available in the preview.'); },
    slt_school_subject: () => { throw new Error('Whole-school progress is not available in the preview.'); },
    teacher_classes: () => [klass()],
    class_teachers: () => [],
    teacher_invites: () => [],
    teacher_class: ({ p_class_id } = {}) => {
      if (p_class_id !== CLASS_ID) throw new Error('Class unavailable');
      return { ...klass(), members: members() };
    },
    teacher_class_extra_time: () => ({ p2: 25 }),
    teacher_class_overview: async () => ({ homework: [homeworkSummary(await load())] }),
    teacher_homework_overview: () => [{ homework_id: HOMEWORK_ID, personalised: false, visible_at: null, late_joiners: true,
      recipients: PUPILS.length, submitted: submittedPupils().length, extensions: 0 }],
    teacher_class_hub_summary: async () => {
      const ex = await load();
      return { average_pct: classAverage(hubRecords(ex)), weakest: weakest(ex.snapshot) };
    },
    teacher_class_hub: async () => {
      const ex = await load();
      return { class_id: CLASS_ID, name: klass().name, subject_id: SUBJECT, ai_enabled: false, pupils: members(), records: hubRecords(ex), ai_summary: null };
    },
    teacher_list_homework: () => [{ homework_id: HOMEWORK_ID, class_id: CLASS_ID, subject_id: SUBJECT, title: TITLE, kind: 'test',
      due_at: dueAt(), created_at: iso(-6), marking: 'self', scheme_visibility: 'each', whole_class: true }],
    teacher_list_personalised_homework: () => [],
    // The example class has no personalised homework, so like the server this refuses any id.
    teacher_personalised_results: () => { throw new Error('Homework unavailable'); },
    teacher_homework_manage_info: ({ p_homework_id, p_personalised } = {}) => {
      if (p_homework_id !== HOMEWORK_ID || p_personalised) throw new Error('Homework unavailable');
      return { homework_id: HOMEWORK_ID, class_id: CLASS_ID, personalised: false, title: TITLE, instructions: null,
        due_at: dueAt(), visible_at: null, created_at: iso(-6), whole_class: true, late_joiners: true,
        recipients: PUPILS.map((p) => ({ student_id: p.student_id, due_at: null, started: p.started != null, submitted_at: p.marks ? iso(p.submitted) : null })) };
    },
    homework_timing: () => null,
    teacher_homework_results: async ({ p_homework_id } = {}) => {
      if (p_homework_id !== HOMEWORK_ID) throw new Error('Homework unavailable');
      const ex = await load();
      return { homework_id: HOMEWORK_ID, class_id: CLASS_ID, title: TITLE, kind: 'test', due_at: dueAt(), snapshot: ex.snapshot,
        marking: 'self', scheme_visibility: 'each', instructions: null, whole_class: true,
        students: PUPILS.map((p) => ({
          student_id: p.student_id, started_at: p.started != null ? iso(p.started) : null, submitted_at: p.marks ? iso(p.submitted) : null,
          status: p.marks ? 'submitted' : p.started != null ? 'started' : 'not_started',
          elapsed_seconds: p.marks ? Math.round(((p.submitted - p.started) * DAY) / 1000) : null,
          marks_source: p.marks ? 'self_marked' : null, answers: p.marks ? answers(ex.snapshot, p) : [],
        })) };
    },
    teacher_homework_review_grades: () => [],
    teacher_review_homework: async ({ p_homework_id, p_student_id } = {}) => {
      const p = pupil(p_student_id);
      if (p_homework_id !== HOMEWORK_ID || !p?.marks) throw new Error('Submission unavailable');
      const ex = await load();
      return { homework_id: HOMEWORK_ID, title: TITLE, snapshot: ex.snapshot, submitted_at: iso(p.submitted),
        answers: answers(ex.snapshot, p).map((a) => ({ question_id: a.question_id, mark: a.mark, ink: null, review: null,
          typed_answer: `An example answer from ${p.display_name.split(' ')[0]}, a pretend pupil.` })) };
    },
    teacher_homework_chase: ({ p_homework_id } = {}) => {
      if (p_homework_id !== HOMEWORK_ID) throw new Error('Homework unavailable');
      return PUPILS.filter((p) => !p.marks).map((p) => ({ student_id: p.student_id, started_at: p.started != null ? iso(p.started) : null,
        last_reminded_at: null, can_remind: true }));
    },
    teacher_student_summary: ({ p_student_id } = {}) => {
      const p = pupil(p_student_id);
      if (!p?.sharing) throw new Error('Pupil unavailable');
      return { question_attempts: 214, paper_attempts: 6, flashcard_reviews: 388, activity_last_7_days: 41, last_practised: iso(-1),
        subjects: [{ subject_id: SUBJECT, activity_count: 180, last_practised: iso(-1),
          scores: [{ provenance: 'self_marked', marks_awarded: 412, max_marks: 590, marks_lost: 178 }] }] };
    },
    teacher_pupil_progress: async ({ p_class_id, p_student_id } = {}) => {
      const p = pupil(p_student_id);
      if (p_class_id !== CLASS_ID || !p) throw new Error('Pupil unavailable');
      const ex = await load();
      const base = { student_id: p.student_id, display_name: p.display_name, class_id: CLASS_ID, class_name: klass().name,
        subject_id: SUBJECT, sharing: p.sharing, homework: pupilHomework(ex, p) };
      if (!p.sharing) return base;
      const attempts = practice(ex, p);
      const learned = [...new Set(ex.practice.flatMap((q) => q.spec_points || []))].slice(0, 6);
      return { ...base, question_attempts: attempts,
        paper_attempts: ex.paper ? [{ paper_id: ex.paper.paper_id, paper_type: ex.paper.paper_type || null, title: ex.paper.title, subject_id: SUBJECT,
          marks_awarded: Math.round(ex.paper.max_marks * 0.62), max_marks: ex.paper.max_marks, percentage: 62, grade: null, timestamp: iso(-9) }] : [],
        learned_spec_points: learned,
        flashcards: { studied: 84, known: 51, reviews: 388, days_last_30: 17, last_review: iso(-1), sets: [
          { title: 'Memory', total: 42, known: 30 }, { title: 'Social influence', total: 38, known: 21 }] } };
    },
  };

  async function rpc(name, params = {}) {
    if (WRITES.has(name)) throw new Error(PREVIEW_SAVE_MESSAGE);
    const read = Object.hasOwn(reads, name) ? reads[name] : null;
    if (!read) throw new Error(PREVIEW_UNAVAILABLE_MESSAGE);
    return read(params);
  }
  rpc.reads = new Set(Object.keys(reads));
  /** False for calls about the signed-in account itself, which still go to the server. */
  rpc.handles = (name) => !OWN_ACCOUNT.has(name);
  return rpc;
}

