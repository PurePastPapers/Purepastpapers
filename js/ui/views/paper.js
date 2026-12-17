// One paper: how to get it, sit it (timed or untimed), log a score, see its questions
// and your attempt history. Works for official, AI and predicted papers alike.

import { GRADE_SCHEMES, PAPER_TYPES } from '../../config/app.config.js';
import { isEnabled } from '../../config/phases.js';
import { $, html, isSafeUrl, on, setHtml } from '../../core/dom.js';
import { links, routeOf } from '../../core/links.js';
import { fmtDate, fmtMinutes, localDayKey, percent, plural, round1 } from '../../core/utils.js';
import * as api from '../../data/api.js';
import { getBundle, specIndex } from '../../data/content-repository.js';
import { loadReportIndex, reportArchiveDetails, reportLabel, reportSourceUrl } from '../../data/examiner-reports.js';
import { createSession } from '../../data/sessions.js';
import { extraTimeOf, withExtraTime } from '../../engine/extra-time.js';
import { gradeFor, isCompletePaper, latestByQuestion, paperHistory, ragFor, TARGET_BANDS, targetBand } from '../../engine/analytics.js';
import { missingSpecPoints, questionStatus } from '../../engine/filter-engine.js';
import { expandLinkedIds } from '../../engine/linked-parts.js';
import { levelLabel, qualificationCode } from '../../engine/paper-identity.js';
import { optionPracticeNote, isPearsonHistoryBooklet, paperPracticeMinutes, DISTINCT_WORKS, paperSittingOptions, paperQuestionSelection, paperSessionQuestionIds, canSitPaper, paperPracticeEntries } from '../../engine/paper-choice.js';
import { doodle } from '../doodles.js';
import { homeworkRole, setAsHomework } from '../teacher-homework-draft.js';
import { icon } from '../icons.js';
import { paperDisplayTitle } from '../paper-title.js';
import { assessmentResourceLinks } from '../assessment-resources.js';
import { linkedRef, marksPill, questionRef, questionSnippet } from '../question-view.js';
import { startSingle } from '../student.js';
import { targetGrade } from '../subject-colours.js';
import { banner, confirmDialog, difficultyBadge, emptyState, fmtPercent, groupDot, openModal, pageHead, sourceBadge, toast } from '../ui.js';

export async function mount(element, context) {
  const [bundle] = await Promise.all([getBundle(context.params.subjectId), loadReportIndex()]);
  const { subject } = bundle;
  const paper = bundle.papersById.get(context.params.paperId);
  if (!paper) {
    setHtml(element, emptyState({ iconName: 'file', title: 'Paper not found', text: 'It may have been removed.', action: html`<a class="btn" href="${links.papers()}">Back to past papers</a>` }));
    return;
  }
  context.setTitle(paper.title);
  const progress = api.getProgress();
  const learned = api.learnedSet();
  const latest = latestByQuestion(progress.question_attempts);
  const questions = paper.question_ids.map((id) => bundle.questionsById.get(id)).filter(Boolean);
  const practiceQuestions = paperPracticeEntries(questions, bundle.questionsById);
  const hasUnavailableQuestions = questions.some(question => question.context?.required_stimulus_unavailable);
  const unavailableReasons = [...new Set(questions.map(question => question.context?.required_stimulus_unavailable).filter(Boolean))];
  const unavailableReason = unavailableReasons.some(reason => /recording/i.test(reason))
    ? `They need ${paper.board || 'the exam board'}'s listening recording, which is not public. Use the official paper with your teacher's copy of the recording.`
    : unavailableReasons.length === 1 && typeof unavailableReasons[0] === 'string' ? unavailableReasons[0] : 'The original materials they need could not be included.';
  const locked = practiceQuestions.filter((question) => missingSpecPoints(question, learned, specIndex).length > 0);
  const openSession = api.resumableSessions().find((session) => session.paper_id === paper.paper_id);
  const pdf = isSafeUrl(paper.full_paper_pdf_url) ? paper.full_paper_pdf_url : null;
  const examinerReport = reportSourceUrl(paper);
  const reportArchive = reportArchiveDetails(paper);
  const markScheme = isSafeUrl(paper.full_mark_scheme_pdf_url) ? paper.full_mark_scheme_pdf_url : null;
  const sourceLinks = assessmentResourceLinks(paper, { className: 'btn btn--block btn--left' });
  const markingLinks = assessmentResourceLinks({
    ...paper,
    assessment_resources: (paper.assessment_resources || []).filter(item => item.url !== examinerReport && item.url !== markScheme),
  }, { review: true, className: 'btn btn--block btn--left' });

  const target = targetGrade(subject);
  const schemeBands = subject.grade_policy === 'raw_marks_only' ? [] : GRADE_SCHEMES[subject.grade_scheme]?.bands || [];
  const bounds = paper.grade_boundaries?.length
    ? [...paper.grade_boundaries].sort((a, b) => b.min_percentage - a.min_percentage).map((b) => [b.grade, b.min_percentage])
    : schemeBands;
  const officialBounds = Boolean(paper.grade_boundaries?.length);
  const SHOW_FIRST = 7;
  let showAll = false;

  function attemptsCard() {
    const attempts = paperHistory(progress.paper_attempts).filter((attempt) => attempt.paper_id === paper.paper_id);
    return html`<section class="card ruled tilt-2 paper-attempts">
      <i class="tape tape--c" aria-hidden="true"></i>
      <h2 class="card__title">Your attempts</h2>
      ${attempts.length
        ? html`<ul class="attempt-list">
              ${attempts.map((attempt, index) => {
                const showGrade = attempt.grade && (subject.grade_policy !== 'raw_marks_only' || paper.grade_boundaries?.length);
                const band = target && showGrade ? targetBand(attempt.grade, target, subject.grade_scheme) : null;
                const session = attempt.session_id && api.getSession(attempt.session_id);
                return html`<li>
                  <span>${fmtDate(attempt.timestamp)}</span>
                  <b class="attempt-list__score">${attempt.marks_awarded}/${attempt.max_marks}</b>
                  <span class="rag-dot" data-rag="${ragFor(attempt.percentage)}" title="${fmtPercent(attempt.percentage)}"></span>
                  ${showGrade ? html`<span class="grade-stamp grade-stamp--sm" data-band="${band || ''}" title="${band ? TARGET_BANDS[band].label : `Grade ${attempt.grade}`}">${attempt.grade}</span>` : html`<span></span>`}
                  <span class="attempt-list__act">
                    ${session ? html`<a class="btn btn--sm" href="${links.session(attempt.session_id)}">Review</a>` : html`<span class="muted small">${attempt.session_kind === 'logged' ? 'logged' : ''}</span>`}
                    <button type="button" class="btn btn--sm btn--ghost btn--icon" data-delete-attempt="${index}" aria-label="Delete the attempt from ${fmtDate(attempt.timestamp)}">${icon('trash', { size: 15 })}</button>
                  </span>
                </li>`;
              })}
            </ul>
            <p class="small muted">${officialBounds ? 'Grades use this paper’s official grade boundaries.' : subject.grade_policy === 'raw_marks_only' ? 'This qualification’s available sample papers are tracked by raw marks; grade boundaries are not available.' : `Grades are indicative (${GRADE_SCHEMES[subject.grade_scheme]?.label}). Real boundaries change with every paper.`}</p>`
        : html`<div class="empty-doodle">${doodle('blankPaper')}<div>
              <p class="muted small">No attempts yet. Sit the paper here, or log a score if you have already done it on paper.</p>
              <p class="hand empty-doodle__note">your first go will show up here</p>
            </div></div>`}
    </section>`;
  }

  function questionRows() {
    const shown = showAll ? practiceQuestions : practiceQuestions.slice(0, SHOW_FIRST);
    return html`<ol class="paper-questions">
        ${shown.map((question) => {
          const missing = missingSpecPoints(question, learned, specIndex);
          const attempts = (question.part_ids || [question.question_id]).map((id) => latest.get(id));
          const marked = attempts.every(Boolean);
          const awarded = marked ? attempts.reduce((sum, attempt) => sum + attempt.marks_awarded, 0) : 0;
          const status = question.is_linked_group ? ragFor(percent(awarded, question.marks)) : questionStatus(question, latest);
          return html`<li>
            <span class="paper-questions__num ${question.is_linked_group || question.part_label ? 'paper-questions__num--part' : ''}">${question.is_linked_group ? linkedRef(question) : questionRef(question)}</span>
            <div style="min-width:0">
              <p class="paper-questions__text">${questionSnippet(question, 120)}</p>
              <p class="row row--tight small">
                ${difficultyBadge(question.difficulty)}
                ${[...new Set(question.primary_spec_points.map((id) => specIndex.topicOf(id)?.title || specIndex.label(id)))].map((topic) => html`<span class="tag">${topic}</span>`)}
                ${missing.length && !teacherView ? html`<span class="tag tag--locked" title="${missing.map((id) => specIndex.label(id)).join('; ')}">${icon('lock', { size: 13 })} needs ${plural(missing.length, 'topic')} you have not learned yet</span>` : ''}
                ${marked && !teacherView ? html`<span class="lasttime"><span class="rag-dot" data-rag="${status}"></span>last time ${awarded}/${question.marks}</span>` : ''}
              </p>
            </div>
            <span class="row row--tight row--nowrap">${marksPill(question.marks)}${teacherView ? '' : html`<button type="button" class="btn btn--sm" data-open="${question.question_id}">Practise</button>`}</span>
          </li>`;
        })}
      </ol>
      ${practiceQuestions.length > SHOW_FIRST
        ? html`<p class="center" style="margin-top:14px"><button type="button" class="btn btn--sm" data-more>${showAll ? 'Show fewer questions' : `Show ${practiceQuestions.length - SHOW_FIRST} more questions`}</button></p>`
        : ''}`;
  }

  const time = `${paper.duration_label || fmtMinutes(paper.duration_minutes)}${paper.component_of ? ' practice' : ''}`;
  const optionPractice = optionPracticeNote(paper);
  const practiceMinutes = paperPracticeMinutes(paper);
  const extraPct = extraTimeOf(progress.preferences);
  const timedLabel = extraPct && practiceMinutes
    ? `${fmtMinutes(withExtraTime(practiceMinutes, extraPct))}, with ${extraPct}% extra time`
    : optionPractice ? fmtMinutes(practiceMinutes) : time;
  const availableMarks = Number.isFinite(paper.available_marks) ? paper.available_marks : null;
  const incomplete = !isCompletePaper(paper);
  const replacement = paper.historical_only && bundle.papersById.get(paper.replaced_by);
  const { groups, interactive } = paperSittingOptions(paper, bundle.questionsById);
  const settable = !paper.is_sample && interactive;
  const sourceOnly = !interactive && !incomplete && !paper.resources_only && !paper.historical_only && Boolean(pdf);
  const canSit = !paper.historical_only && canSitPaper(paper, {
    hasQuestions: interactive,
    hasPaperPdf: Boolean(pdf),
  });
  // Teacher accounts can set this paper as homework: teachers in place of sitting it,
  // administrators as well as sitting it. Pupils see no change.
  const hwRole = await homeworkRole();
  // Teachers (not administrators) look a paper over to set it; they don't sit or practise it.
  const teacherView = hwRole === 'teacher';
  const hwButton = hwRole !== 'none' && settable ? html`<button type="button" class="btn ${hwRole === 'teacher' ? 'btn--primary' : ''}" data-hw-paper>${icon('cap', { size: 16 })} Set as homework</button>` : '';
  // AI practice papers (ExamKI): the official paper they are modelled on, and their sibling versions.
  const isAiPaper = paper.paper_type === 'ai_past_paper';
  const officialPaper = isAiPaper ? bundle.papersById.get(paper.shadow_of_paper) : null;
  const officialLink = officialPaper
    ? html`<a href="${links.paper(subject.subject_id, officialPaper.paper_id)}">${officialPaper.title}</a>`
    : paper.shadow_of_title || 'past paper';
  const aiVersions = isAiPaper && paper.shadow_of_paper
    ? bundle.papers.filter((other) => other.paper_type === 'ai_past_paper' && other.shadow_of_paper === paper.shadow_of_paper)
    : [];
  // An official paper with AI versions points to them (they are listed separately under AI practice papers).
  const aiPractice = !isAiPaper && isEnabled('aiPastPapers') ? bundle.papers.filter((other) => other.paper_type === 'ai_past_paper' && other.shadow_of_paper === paper.paper_id) : [];
  const facts = [levelLabel(paper, subject, bundle.papers), subject.board, paper.official_paper_code || `${qualificationCode(paper, subject)}${paper.paper_code ? `/${paper.paper_code}` : ''}`, paper.pearson_series || (paper.year ? `${paper.series} ${paper.year}` : null), `${paper.total_marks} marks`, isPearsonHistoryBooklet(paper) ? 'one Paper 2 booklet' : optionPractice ? 'one Paper 3 option' : time, paper.tier ? `${paper.tier} tier` : null]
    .filter(Boolean)
    .join(' · ');

  setHtml(
    element,
    html`${pageHead({
        crumbs: [
          { label: 'Home', href: links.home() },
          { label: PAPER_TYPES[paper.paper_type]?.plural === 'Official past papers' ? 'Past papers' : PAPER_TYPES[paper.paper_type]?.plural || 'Papers', href: links.papers(null, paper.paper_type) },
          { label: subject.subject, href: links.papers(subject.subject_id, paper.paper_type, progress.enrolled_subjects.includes(subject.subject_id) ? null : paper.tier) },
          ...(paper.year ? [{ label: `${paper.series} ${paper.year}` }] : []),
        ],
        title: paperDisplayTitle(paper),
        actions: hwRole === 'teacher'
          ? hwButton
          : openSession
          ? html`<a class="btn btn--primary" href="${links.session(openSession.session_id)}">${icon('play', { size: 16 })} Resume paper</a>
              <button type="button" class="btn" data-discard-open>${icon('x', { size: 16 })} Discard attempt</button>`
          : paper.resources_only ? '' : html`${hwButton}${canSit ? html`<button type="button" class="btn btn--primary" data-start="timed">${icon('clock')} ${optionPractice ? 'Practise option timed' : 'Sit timed'} (${timedLabel})</button>
              <button type="button" class="btn" data-start="untimed">${optionPractice ? 'Practise option untimed' : 'Sit untimed'}</button>` : ''}
              <button type="button" class="btn" data-log>Log a score</button>`,
      })}
      <p class="row row--tight paper-facts">
        <span class="tag">${groupDot(subject)} ${paper.level || subject.level} ${subject.subject}</span>
        ${sourceBadge(paper)}
        <span class="muted">${facts}</span>
      </p>
      ${canSit && hwRole !== 'teacher' && !openSession && !paper.resources_only ? html`<p class="small muted paper-script-hint">Writing on paper? You can attach photos or a PDF of your script while you sit it.</p>` : ''}
      ${optionPractice ? html`<p class="small muted">${optionPractice}</p>` : ''}
      ${paper.duration_note ? html`<p class="small muted">${paper.duration_note}</p>` : ''}
      ${paper.is_sample ? banner(paper.sample_note || 'Demo content.', { type: 'demo' }) : ''}
      ${isAiPaper ? banner(html`<strong>AI-written practice paper.</strong> Each question is modelled on the matching question in the official ${officialLink}, with new numbers and contexts. The questions, diagrams and mark schemes were written by AI and checked automatically, not by ${subject.board}, so treat the marks and grade as a guide.`, { type: 'info', iconName: 'sparkle' }) : ''}
      <div class="split paper-layout">
        <section class="card ruled tilt-1 paper-qs">
          <i class="tape tape--c" aria-hidden="true"></i>
          <div class="section-title">
            <h2 class="card__title">${paper.resources_only ? 'Assessment resources' : 'Questions'}</h2>
            ${practiceQuestions.length ? html`<span class="hand">${teacherView ? 'the questions on this paper' : 'choose a question to practise'}</span><span class="small muted paper-qs__count">${plural(practiceQuestions.length, 'question')} · ${availableMarks != null ? `${availableMarks} of ${paper.total_marks}` : incomplete ? `partial of ${paper.total_marks}` : sourceOnly ? `${paper.total_marks} full paper` : paper.total_marks} marks</span>` : ''}
          </div>
          ${incomplete ? banner(`This source paper is only partly available here${availableMarks != null ? ` (${availableMarks} of ${paper.total_marks} marks)` : ''}. ${teacherView ? 'Only the listed questions are on the site.' : 'Practise the listed questions or log a score from the complete source.'}`, { type: 'warn' }) : ''}
          ${sourceOnly && paper.question_ids.length ? banner(teacherView
            ? 'The questions here do not make up a complete sitting. You can set individual questions as homework.'
            : 'You need your own complete copy and any required resources for the full paper. You can use the timer and enter a total score, or practise the available questions below.', { type: 'warn' }) : ''}
          ${replacement ? html`<a class="btn" href="${links.paper(subject.subject_id, replacement.paper_id)}">Open ${replacement.title}</a>` : ''}
          ${paper.choice_note ? html`<p class="small muted">${paper.choice_note}</p>` : ''}
          ${practiceQuestions.length && paper.assessment_note ? html`<p class="muted">${paper.assessment_note}</p>` : ''}
          ${paper.practice_coverage_note ? html`<p class="small muted">${paper.practice_coverage_note}</p>` : ''}
          ${hasUnavailableQuestions ? banner(`Some questions are unavailable for interactive practice. ${unavailableReason}`, { type: 'warn' }) : ''}
          ${practiceQuestions.length
            ? html`${locked.length && !teacherView
                  ? banner(html`${plural(locked.length, 'question')} on this paper ${locked.length === 1 ? 'needs a topic' : 'need topics'} you have not marked as learned. <a href="${links.subject(subject.subject_id)}">Update learned topics</a>`, { type: 'warn' })
                  : ''}
                <div data-questions>${questionRows()}</div>`
            : paper.assessment_note ? html`<p class="muted">${paper.assessment_note}</p>` : paper.component_of ? html`<div class="empty paper-qs__whole">
                <h3 class="empty__title">Practise this component from the PDF</h3>
                <p class="empty__text">Open the question paper, then log your score for this component. Individual questions will appear here once they are available in Practice.</p>
              </div>` : html`<div class="empty paper-qs__whole">
                <h3 class="empty__title">${pdf ? 'Sit from the PDF' : 'Find this paper in the official collection'}</h3>
                <p class="empty__text">${pdf
                  ? 'Open the question paper and enter one total after you mark it.'
                  : 'Use the exam board’s collection to find this paper. If you have completed it, log your score here.'}</p>
              </div>`}
        </section>
        <aside class="stack">
          <section class="card ruled tilt-3">
            <i class="tape tape--c" aria-hidden="true"></i>
            <h2 class="card__title">${paper.resources_only ? 'Official links' : isAiPaper ? 'About this paper' : 'Get the paper'}</h2>
            ${isAiPaper ? html`<div class="stack stack--sm">
                <p class="muted">This AI paper is here question by question, with its own mark scheme.</p>
                ${officialPaper ? html`<a class="btn btn--block btn--left" href="${links.paper(subject.subject_id, officialPaper.paper_id)}">${icon('file')} The official paper it is modelled on</a>` : ''}
                ${aiVersions.length > 1 ? html`<p class="field__label" style="margin-top:8px">AI versions</p>
                  <div class="row row--tight">${aiVersions.map((other) => other.paper_id === paper.paper_id
                    ? html`<span class="btn btn--sm" aria-current="page">Version ${other.ai_version}</span>`
                    : html`<a class="btn btn--sm btn--ghost" href="${links.paper(subject.subject_id, other.paper_id)}">Version ${other.ai_version}</a>`)}</div>` : ''}
              </div>` : ''}
            ${paper.source_bundle_url ? html`<a class="btn btn--block btn--left" href="${paper.source_bundle_url}" target="_blank" rel="noopener">Official assessment source bundle (ZIP)</a>` : ''}
            ${isAiPaper ? '' : pdf || markScheme || examinerReport || sourceLinks.length || markingLinks.length
              ? html`<div class="stack stack--sm">
                  ${pdf ? html`<a class="btn btn--block btn--left" href="${pdf}" target="_blank" rel="noopener">${icon('file')} Question paper (PDF)</a>` : ''}
                  ${sourceLinks}
                  ${markingLinks.length ? html`<details><summary>After answering</summary>${markingLinks}</details>` : ''}
                  ${examinerReport ? html`<a class="btn btn--block btn--left" href="${examinerReport}" target="_blank" rel="noopener">${reportArchive ? 'Archived' : 'Official'} ${reportLabel(paper).toLowerCase()} (PDF)</a>` : ''}
                  ${reportArchive?.publisherSummaryUrl ? html`<a class="btn btn--block btn--left" href="${reportArchive.publisherSummaryUrl}" target="_blank" rel="noopener">OCR qualification summary (PDF)</a>` : ''}
                  ${markScheme ? html`<a class="btn btn--block btn--left" href="${markScheme}" target="_blank" rel="noopener">${icon('check')} Mark scheme (PDF)</a>` : ''}
                </div>`
              : questions.length
                ? html`<p class="muted">This paper is here question by question, with its mark scheme.</p>`
                : html`${paper.resources_only ? '' : html`<p class="muted">
                      Open ${subject.board}’s past papers page and look for the <strong>${paper.series} ${paper.year}</strong> series,
                      <strong>${paperDisplayTitle(paper)}</strong>.
                    </p>`}
                    ${paper.official_source_url
                      ? html`<p style="margin-top:12px"><a class="btn btn--block" href="${paper.official_source_url}" target="_blank" rel="noopener">Open ${subject.board} past papers ${icon('external', { size: 15 })}</a></p>`
                      : ''}`}
          ${aiPractice.length ? html`<p class="field__label" style="margin-top:20px">${icon('sparkle', { size: 15 })} AI practice versions</p>
              <p class="small muted">AI-written papers modelled on this one, question by question, with mark schemes.</p>
              <div class="row row--tight" style="margin-top:6px">${aiPractice.map((other) => html`<a class="btn btn--sm btn--ghost" href="${links.paper(subject.subject_id, other.paper_id)}">Version ${other.ai_version}</a>`)}</div>` : ''}
          ${bounds.length && !paper.resources_only
              ? html`<p class="field__label" style="margin-top:20px">${officialBounds ? `Grade boundaries${paper.year ? ` · ${paper.series} ${paper.year}` : ''}` : 'Indicative grade boundaries'}</p>
                  <div class="boundaries">
                    ${bounds.map(([grade, minimum]) => html`<span>${grade}<b>${Math.ceil((minimum / 100) * paper.total_marks)}</b></span>`)}
                  </div>
                  <p class="small muted" style="margin-top:8px">
                    Out of ${paper.total_marks}. ${officialBounds ? `From ${subject.board}, used for ${teacherView ? 'grades' : 'your grade'} on this paper.` : 'Typical boundaries for the level, not this paper’s official ones.'}
                  </p>`
              : ''}
          </section>
          ${teacherView || paper.resources_only && !paperHistory(progress.paper_attempts).some(attempt => attempt.paper_id === paper.paper_id) ? '' : html`<div data-attempts>${attemptsCard()}</div>`}
        </aside>
      </div>`,
  );

  on(element, 'click', '[data-hw-paper]', () => {
    setAsHomework({ subjectId: subject.subject_id, kind: 'paper', paperId: paper.paper_id, title: paper.title,
      back: { href: location.hash, label: 'Back to the paper' } }, context.navigate);
  });

  on(element, 'click', '[data-more]', () => {
    showAll = !showAll;
    setHtml($('[data-questions]', element), questionRows());
  });

  async function chooseQuestions() {
    if (!interactive || !groups.length) return paper.question_ids;
    const workChoices = paper.choice_rule === DISTINCT_WORKS;
    const choices = (dialog) => groups.map((_, index) =>
      [...dialog.querySelectorAll(`[name="paper-option-${index}"]:checked`)].map(input => Number(input.value)));
    return openModal({
      title: 'Choose your paper questions',
      body: html`<div class="stack">
        ${paper.choice_note ? html`<p>${paper.choice_note}</p>` : ''}
        ${workChoices ? '' : html`<p>Compulsory questions are included. Choose the optional questions you will answer before you start.</p>`}
        ${pdf ? html`<a href="${pdf}" target="_blank" rel="noopener">Open the original question paper (PDF)</a>` : ''}
        ${groups.map(({ options, count }, index) => {
          const units = options.map(ids => ids.map(id => bundle.questionsById.get(id)).filter(Boolean));
          const numbers = units.map(option => [...new Set(option.map(question => question.question_number))].join(', '));
          const sections = [...new Set(units.flat().map(question => question.section))];
          const section = sections.length === 1 ? sections[0] : null;
          const groupLabel = paper.choice_group_labels?.[index];
          return html`<fieldset class="stack stack--sm">
            <legend>${groupLabel || (workChoices ? 'Choose two essay questions' : `${section || `Choice ${index + 1}`} · Choose ${count}`)}</legend>
            ${units.map((option, optionIndex) => {
              const number = numbers[optionIndex];
              const ambiguous = numbers.some((other, otherIndex) => otherIndex !== optionIndex && other === number);
              const work = option[0]?.work;
              const fallbackLabel = workChoices && work ? `${questionRef(option[0])} · ${work.title} (${work.type})`
                : ambiguous ? option.map(question => questionRef(question)).join(', ') : number ? `Question ${number}` : `Option ${optionIndex + 1}`;
              const label = paper.choice_option_labels?.[index]?.[optionIndex] || fallbackLabel;
              if (!groups[index].available.has(optionIndex)) {
                return html`<span class="muted small">${label} · Unavailable for a full interactive sitting</span>`;
              }
              return html`<label class="check">
                <input type="${count === 1 ? 'radio' : 'checkbox'}" name="paper-option-${index}" value="${optionIndex}" />
                <span>${label}</span>
              </label>`;
            })}
          </fieldset>`;
        })}
      </div>`,
      actions: [
        {label: 'Cancel', cancel: true},
        {
          label: 'Continue',
          variant: 'primary',
          validate: (dialog) => {
            const selections = choices(dialog);
            const missing = groups.findIndex(({ count }, index) => selections[index].length !== count);
            if (missing >= 0) return workChoices ? 'Choose exactly two essay questions.' : `Choose exactly ${groups[missing].count} in choice ${missing + 1}.`;
            const ids = paperQuestionSelection(paper, groups, selections, bundle.questionsById);
            if (ids) return paperSessionQuestionIds(paper, ids, bundle.questionsById).length
              ? null : 'This combination needs missing material. Choose another option.';
            return workChoices ? 'Choose two different texts, or one text and one film.'
              : 'Choose two different depth studies, with one part (c) option from each.';
          },
          collect: (dialog) => paperQuestionSelection(paper, groups, choices(dialog), bundle.questionsById),
        },
      ],
    });
  }

  async function start(timed) {
    if (!canSit) return;
    const selection = await chooseQuestions();
    if (!selection) return;
    const questionIds = interactive ? paperSessionQuestionIds(paper, selection, bundle.questionsById) : [];
    if (selection.length && !questionIds.length && !pdf) {
      toast('This selection needs materials that are missing from the interactive paper. Use the official source to find the complete paper and log your score.', { type: 'info' });
      return;
    }
    if (selection.length && !questionIds.length && !(await confirmDialog({
      title: 'Sit the complete paper from its source',
      message: `Some questions needed for this sitting are missing here. Only continue if you have a complete copy, including any extracts and recordings. Enter your score out of ${paper.total_marks}.`,
      confirmLabel: 'Sit from source',
    }))) return;
    const session = createSession({
      kind: 'full_paper',
      subject_id: subject.subject_id,
      title: paper.title,
      question_ids: questionIds,
      paper_id: paper.paper_id,
      paper_type: paper.paper_type,
      time_limit_minutes: timed ? practiceMinutes : null,
      timer: timed ? 'countdown' : 'off',
      extra_time_pct: timed ? extraTimeOf(progress.preferences) : 0,
      mark_mode: 'end',
      total_marks: paper.total_marks,
    });
    await api.saveSession(session, { silent: true });
    context.navigate(routeOf(links.session(session.session_id)));
  }

  on(element, 'click', '[data-discard-open]', async () => {
    const confirmed = await confirmDialog({
      title: 'Discard your unfinished attempt?',
      message: 'Its answers and timing are removed and nothing is recorded. Results you have already saved for this paper are not affected.',
      confirmLabel: 'Discard',
      danger: true,
    });
    if (!confirmed) return;
    await api.deleteSession(openSession.session_id);
    toast('Unfinished attempt discarded.', { type: 'info' });
    context.refresh();
  });

  on(element, 'click', '[data-start]', (event, button) => start(button.dataset.start === 'timed'));
  // Practising one question opens the whole paper as a mark-as-you-go set, starting on that
  // question, so the number row and Next move straight on without returning here.
  on(element, 'click', '[data-open]', async (event, button) => {
    const question = practiceQuestions.find((item) => item.question_id === button.dataset.open);
    if (!question) return;
    if (practiceQuestions.length < 2) return startSingle(question, context.navigate);
    const branchRoot = question.linked_group?.root_id;
    const chosen = branchRoot ? practiceQuestions.filter((item) => item === question || item.linked_group?.root_id !== branchRoot) : practiceQuestions;
    const questionIds = expandLinkedIds(chosen.map((item) => item.question_id), bundle.questionsById);
    const session = createSession({
      kind: 'question_set',
      subject_id: subject.subject_id,
      title: `${paper.title}: questions`,
      question_ids: questionIds,
      paper_type: 'user_custom_test',
      mark_mode: 'each',
    });
    session.current_index = Math.max(0, questionIds.indexOf(question.part_ids?.[0] || question.question_id));
    session.source_paper_id = paper.paper_id; // where "Save and exit" falls back to
    await api.saveSession(session, { silent: true });
    context.navigate(routeOf(links.session(session.session_id)));
  });

  on(element, 'click', '[data-log]', async () => {
    const entry = await openModal({
      title: 'Log a score',
      body: html`<div class="stack">
        <p class="muted">${api.isSignedIn() ? 'Already sat this paper on paper? Record your mark to add it to your Data Hub.' : 'Already sat this paper on paper? Record your mark temporarily, then create a free account to save it across your devices.'}</p>
        <label class="field">
          <span class="field__label">Marks out of ${paper.total_marks}</span>
          <input class="input" type="number" name="marks" min="0" max="${paper.total_marks}" step="1" inputmode="numeric" required />
        </label>
        <label class="field">
          <span class="field__label">Date sat</span>
          <input class="input" type="date" name="date" value="${localDayKey(new Date())}" max="${localDayKey(new Date())}" required />
        </label>
      </div>`,
      actions: [
        { label: 'Cancel', cancel: true },
        {
          label: 'Save score',
          variant: 'primary',
          validate: (dialog) => {
            const marks = Number($('[name="marks"]', dialog).value);
            if ($('[name="marks"]', dialog).value === '' || !Number.isInteger(marks) || marks < 0 || marks > paper.total_marks) {
              return `Enter a whole number of marks from 0 to ${paper.total_marks}.`;
            }
            return $('[name="date"]', dialog).value ? null : 'Choose the date you sat the paper.';
          },
          collect: (dialog) => ({ marks: Number($('[name="marks"]', dialog).value), date: $('[name="date"]', dialog).value }),
        },
      ],
    });
    if (!entry) return;
    const percentage = round1(percent(entry.marks, paper.total_marks));
    await api.addPaperAttempt({
      paper_id: paper.paper_id,
      paper_type: paper.paper_type,
      marks_awarded: entry.marks,
      max_marks: paper.total_marks,
      percentage,
      timestamp: new Date(`${entry.date}T12:00:00`).toISOString(),
      subject_id: subject.subject_id,
      title: paper.title,
      session_kind: 'logged',
      grade: gradeFor(percentage, subject.grade_scheme, paper.grade_boundaries, subject.grade_policy),
    });
    setHtml($('[data-attempts]', element), attemptsCard());
    toast(`${api.isSignedIn() ? 'Saved' : 'Recorded temporarily'}: ${entry.marks}/${paper.total_marks} (${fmtPercent(percentage)}).`, { type: 'success' });
  });

  on(element, 'click', '[data-delete-attempt]', async (event, button) => {
    const attempts = paperHistory(progress.paper_attempts).filter((attempt) => attempt.paper_id === paper.paper_id);
    const attempt = attempts[Number(button.dataset.deleteAttempt)];
    if (!attempt) return;
    const confirmed = await confirmDialog({
      title: 'Delete this attempt?',
      message: `Your score of ${attempt.marks_awarded}/${attempt.max_marks} from ${fmtDate(attempt.timestamp)} will be removed from your history.`,
      confirmLabel: 'Delete',
      danger: true,
    });
    if (!confirmed) return;
    await api.deletePaperAttempt(attempt);
    setHtml($('[data-attempts]', element), attemptsCard());
  });
}
