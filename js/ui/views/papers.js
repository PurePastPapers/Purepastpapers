// Paper lists. One view serves every paper section, kept apart by `paperType`:
//   /papers     → Official past papers (Phase 1)
//   /ai-papers  → AI practice papers  (Phase 2, when its feature flag is enabled)
//   /predicted  → AI predicted papers (Phase 3, when its feature flag is enabled)

import { PAPER_TYPES } from '../../config/app.config.js';
import { isEnabled } from '../../config/phases.js';
import { $, html, isSafeUrl, on, setHtml } from '../../core/dom.js';
import { fmtMinutes, groupBy, naturalCompare, plural } from '../../core/utils.js';
import * as api from '../../data/api.js';
import { getSubjects } from '../../data/content-repository.js';
import { isCompletePaper, paperSummaries, ragFor } from '../../engine/analytics.js';
import { catalogueLevel, familyName } from '../../engine/subject-catalogue.js';
import { questionAvailabilityNotice } from '../question-availability.js';
import { icon } from '../icons.js';
import { loadStudent, subjectPills } from '../student.js';
import { saveSubjectSettings, scStyle, tintPage } from '../subject-colours.js';
import { isTiered, savedTier, tierRequired, validTier } from '../../engine/tiers.js';
import { banner, emptyState, meter, pageHead, ragBadge, sourceBadge } from '../ui.js';
import { links, routeOf } from '../../core/links.js';
import { filterPaperLibrary, paperFilterLabel, specimen } from '../../engine/paper-filters.js';
import { isMultiLevel, levelOf, paperCode } from '../../engine/paper-identity.js';
import { moduleScopeBanner } from '../module-scope.js';
import { paperDisplayTitle } from '../paper-title.js';
import { canSitPaper, optionPracticeNote, paperPracticeMinutes, paperSittingOptions, paperPracticeEntries } from '../../engine/paper-choice.js';
import { homeworkRole, setAsHomework, taughtSubjects } from '../teacher-homework-draft.js';

const INTRO = {
  real_past_paper: 'Find exam papers and official resources for your subjects',
  ai_past_paper: 'full practice papers written by AI, each modelled on a real past paper and always kept apart from official ones',
  predicted_paper: 'predicted papers for the next exam series, built from past paper trends',
};

const PAPER_LEVELS = ['GCSE', 'International GCSE', 'A-Level', 'Level 3'];

function guestCatalogueHref(subject) {
  const query = new URLSearchParams({ level: catalogueLevel(subject), family: familyName(subject) });
  return `#/papers?${query}`;
}

async function mountGuestCatalogue(element, context, head) {
  const subjects = (await getSubjects()).filter(subject => subject.has_written_exam && subject.has_catalogue);
  const initialLevel = PAPER_LEVELS.includes(context.query.level) ? context.query.level : PAPER_LEVELS[0];
  setHtml(element, html`${head()}
    <div class="stack">
      <section class="card ruled stack" aria-label="Browse past papers">
        <p class="muted">Choose your qualification, subject and exam board. You can sit supported papers as a guest. Your answers and marks stay in this tab until you refresh or close it.</p>
        <div class="row">
          <div class="field"><label class="field__label" for="guest-papers-level">Qualification level</label>
            <select class="select" id="guest-papers-level">${PAPER_LEVELS.map(level => html`<option ${level === initialLevel ? 'selected' : ''}>${level}</option>`)}</select>
          </div>
          <div class="field"><label class="field__label" for="guest-papers-subject">Subject</label>
            <select class="select" id="guest-papers-subject"></select>
          </div>
        </div>
      </section>
      <div data-paper-specs></div>
    </div>`);

  const level = $('#guest-papers-level', element);
  const family = $('#guest-papers-subject', element);
  const specs = $('[data-paper-specs]', element);
  const forLevel = () => subjects.filter(subject => catalogueLevel(subject) === level.value);
  function drawSpecs() {
    const matches = forLevel().filter(subject => familyName(subject) === family.value)
      .sort((a, b) => a.board.localeCompare(b.board, 'en-GB') || naturalCompare(a.spec_code, b.spec_code));
    setHtml(specs, matches.length ? html`<section class="stack" aria-labelledby="paper-spec-heading">
      <h2 id="paper-spec-heading" class="h3">Exam board and specification</h2>
      <div class="catalogue">
        ${matches.map(subject => html`<article class="card ruled catalogue-card">
          <h3>${subject.board} ${subject.spec_code}</h3>
          <p class="small muted">${subject.subject}${subject.spec_notes ? ` · ${subject.spec_notes}` : ''}</p>
          <a class="btn btn--primary btn--sm" href="${links.papers(subject.subject_id)}">View ${subject.board} ${subject.spec_code} papers</a>
        </article>`)}
      </div>
    </section>` : '');
  }
  function drawFamilies(selected = '') {
    const names = [...new Set(forLevel().map(familyName))].sort((a, b) => a.localeCompare(b, 'en-GB'));
    setHtml(family, html`<option value="">Choose a subject</option>${names.map(name => html`<option ${name === selected ? 'selected' : ''}>${name}</option>`)}`);
    drawSpecs();
  }
  drawFamilies(context.query.family);
  level.addEventListener('change', () => drawFamilies());
  family.addEventListener('change', drawSpecs);
}

export async function mount(element, context) {
  const paperType = context.options.paperType || 'real_past_paper';
  const typeInfo = PAPER_TYPES[paperType];
  context.setTitle(paperType === 'real_past_paper' ? 'Past papers' : typeInfo.plural);

  const requested = context.query.subject;
  const browsingAsGuest = paperType === 'real_past_paper' && !api.isSignedIn();
  const pageTitle = paperType === 'real_past_paper' ? 'Past papers' : typeInfo.plural;
  const head = (crumb) =>
    pageHead({ title: pageTitle, sub: browsingAsGuest ? 'Find exam papers and official resources' : INTRO[paperType], crumbs: [{ label: 'Home', href: links.home() }, { label: pageTitle, href: `#${context.path}` }, ...(crumb ? [{ label: crumb }] : [])] });

  if (browsingAsGuest && !requested) return mountGuestCatalogue(element, context, head);

  // The teacher version lists the subjects the teacher teaches; pupils see the subjects they study.
  const taught = browsingAsGuest ? null : await taughtSubjects();
  const ownIds = taught ?? api.getProgress().enrolled_subjects;
  const student = await loadStudent(requested ? [...ownIds, requested] : taught);
  const { progress, bundles } = student;
  const enrolled = ownIds.map((id) => bundles.get(id)).filter((bundle) => bundle?.subject.has_written_exam);
  const requestedBundle = bundles.get(requested);
  const bundle = requestedBundle
    ? requestedBundle
    : enrolled.find((candidate) => candidate.subject.subject_id === progress.preferences.lastSubject) || enrolled[0];
  if (!bundle) {
    if (browsingAsGuest) return mountGuestCatalogue(element, context, head);
    setHtml(
      element,
      html`${head()}${taught ? emptyState({
        iconName: 'cap',
        title: 'Choose the subjects you teach',
        text: 'Papers are listed for the subjects you teach.',
        action: html`<a class="btn btn--primary" href="${links.account()}">Choose subjects</a>`,
      }) : emptyState({
        iconName: 'cap',
        title: 'Add a subject first',
        text: 'Papers are listed for the subjects you study.',
        action: html`<a class="btn btn--primary" href="${links.subjects()}">Choose subjects</a>`,
      })}`,
    );
    return;
  }

  const { subject } = bundle;
  if (subject.has_written_exam === false) {
    setHtml(element, html`${head(subject.subject)}${questionAvailabilityNotice(bundle, 'no-written')}`);
    return;
  }
  // Teachers browse their subjects without saving study settings (tier, last subject) to their account.
  const isEnrolled = !taught && enrolled.includes(bundle);
  const visibleSubjects = enrolled.includes(bundle) ? enrolled : [...enrolled, bundle];
  if (isEnrolled && progress.preferences.lastSubject !== subject.subject_id) api.setPreference('lastSubject', subject.subject_id);

  const papers = bundle.papers.filter((paper) => paper.paper_type === paperType);
  const aiPaperCount = isEnabled('aiPastPapers') ? bundle.papers.filter((paper) => paper.paper_type === 'ai_past_paper').length : 0;
  // Teacher accounts can set a paper as homework. Teachers see that in place of sitting it;
  // administrators see both. Pupils see no change.
  const hwRole = await homeworkRole();
  const hwButton = (paper, primary) => html`<button type="button" class="btn btn--sm ${primary ? 'btn--primary' : ''}" data-hw-paper="${paper.paper_id}">${icon('cap', { size: 15 })} Set as homework</button>`;
  const summaries = paperSummaries(progress.paper_attempts);
  const inProgress = new Set(api.resumableSessions().map((session) => session.paper_id).filter(Boolean));
  const official = papers.filter(p => !p.is_sample);
  const years = [...new Set(official.filter(p => !specimen(p)).map(p => p.year).filter(Boolean))].sort((a, b) => b - a);
  const hasSpecimens = official.some(specimen);
  const series = [...new Set(official.filter(p => !specimen(p)).map(p => p.series).filter(Boolean))].sort(naturalCompare);
  const tiers = [...new Set(papers.map((paper) => paper.tier).filter(Boolean))];
  // Tiered GCSEs list the student's saved tier by default (owner request 2026-11-19). The other
  // tier appears only when they switch the visible Tier control (or a link names a tier).
  // A science with no saved tier asks for one before listing papers.
  const tieredSubject = isTiered(subject) && tiers.length > 1;
  const chosenTier = isEnrolled ? savedTier(subject, progress) : null;
  const requestedTier = validTier(subject, context.query.tier);
  const linkTier = context.query.tier === 'all' ? 'all' : requestedTier;
  const needsTier = tieredSubject && tierRequired(subject) && !(linkTier || chosenTier);
  const levels = [...new Set(papers.filter((paper) => !paper.is_sample).map((paper) => levelOf(paper, subject)).filter(Boolean))];
  const qualifications = papers.some(paper => paper.eligible_qualification_codes?.length > 1)
    ? subject.qualifications || [] : [];
  const references = paperType === 'real_past_paper'
    ? (subject.assessment_references || []).filter(reference => isSafeUrl(reference.url)) : [];
  const filters = { qualification: 'all', year: 'all', series: 'all', code: 'all', status: 'all', level: 'all', tier: linkTier || (tiers.includes(chosenTier) ? chosenTier : 'all') };
  const codesFor = (tier) => [...new Set(papers.filter((paper) => !paper.is_sample && (tier === 'all' || paper.tier === tier)).map((paper) => paper.paper_code))].sort(naturalCompare);
  let codes = codesFor(filters.tier);

  const statusOf = (paper) => {
    const summary = summaries.get(paper.paper_id);
    if (summary) return 'done';
    if (inProgress.has(paper.paper_id)) return 'progress';
    return paper.resources_only ? 'resources' : 'todo';
  };

  const storageKey = ['ppp:papers', api.currentUser()?.id || 'guest', subject.subject_id, paperType].join(':');
  const statuses = [['todo', 'Not started'], ['progress', 'In progress'], ['done', 'Completed'], ['resources', 'Resources only']]
    .filter(([value]) => official.some(p => statusOf(p) === value));
  const remember = () => {
    try { sessionStorage.setItem(storageKey, JSON.stringify(filters)); } catch { /* Storage is optional. */ }
  };
  try {
    const saved = JSON.parse(sessionStorage.getItem(storageKey) || 'null');
    if (saved && saved.tier === filters.tier) {
      const choices = { code: codes, qualification: qualifications.map(q => q.code), level: levels,
        year: [...years.map(String), ...(hasSpecimens ? ['specimens'] : [])], series,
        status: hwRole === 'teacher' ? [] : statuses.map(([id]) => id) };
      for (const [key, allowed] of Object.entries(choices)) {
        if (allowed.length > 1 && allowed.includes(saved[key])) filters[key] = saved[key];
      }
    }
  } catch { /* Ignore obsolete saved selections. */ }

  const resumeFor = new Map(api.resumableSessions().filter((session) => session.paper_id).map((session) => [session.paper_id, session]));
  const paperHref = (paper) => links.paper(subject.subject_id, paper.paper_id);
  const shortTitle = (paper) => (paper.title.includes(': ') ? paper.title.split(': ').slice(1).join(': ') : paper.title);
  // Level and code come from each paper's own metadata (AS 8PH0 vs A-Level 9PH0), so they
  // survive title shortening and never borrow the subject's A-Level code.
  const multiLevel = isMultiLevel(subject, papers);
  const levelTag = (paper) => {
    const level = multiLevel && !paper.is_sample ? levelOf(paper, subject) : '';
    return level ? html`<span class="paper-card__level" data-level="${level}">${level}</span> ` : '';
  };
  const codeLine = (paper) =>
    paper.is_sample ? 'Demo paper' : html`${levelTag(paper)}${paperCode(paper, subject)}${paper.tier ? ` · ${paper.tier}` : ''}${paper.component_of ? ` · ${paper.component_of} component` : ''}`;

  function card(paper, index) {
    const summary = summaries.get(paper.paper_id);
    const status = statusOf(paper);
    const session = resumeFor.get(paper.paper_id);
    const questions = paper.question_ids.map(id => bundle.questionsById.get(id)).filter(Boolean);
    const questionCount = paperPracticeEntries(questions, bundle.questionsById).length;
    const incomplete = !isCompletePaper(paper);
    const { interactive } = paperSittingOptions(paper, bundle.questionsById);
    const settable = !paper.is_sample && interactive;
    const canSit = canSitPaper(paper, {
      hasQuestions: interactive,
      hasPaperPdf: isSafeUrl(paper.full_paper_pdf_url),
    });
    const optionPractice = optionPracticeNote(paper);
    const practiceTime = optionPractice ? `${fmtMinutes(paperPracticeMinutes(paper))} suggested option practice`
      : `${paper.duration_label || fmtMinutes(paper.duration_minutes)}${paper.component_of ? ' practice' : ''}`;
    const action = canSit ? !interactive && paper.question_ids.length ? 'Sit with your copy' : optionPractice ? 'Practise option' : paper.component_of ? 'Sit component' : 'Sit paper'
      : questionCount ? 'View available questions'
        : isSafeUrl(paper.official_source_url) ? 'Find official source' : 'View paper details';
    return html`<li class="card ruled paper-card tilt-${[3, 2, 4, 1][index % 4]}">
      <i class="tape tape--c" aria-hidden="true"></i>
      <p class="paper-card__code">${codeLine(paper)}</p>
      <h3><a href="${paperHref(paper)}">${shortTitle(paper)}</a></h3>
      <p class="paper-card__meta">
        ${paper.total_marks} marks${incomplete ? html` · ${Number.isFinite(paper.available_marks) ? `${paper.available_marks} available` : 'partial coverage'}` : ''} · ${practiceTime}${questionCount ? html` · ${plural(questionCount, 'question')}` : ''}
      </p>
      ${paper.is_sample || paper.paper_type === 'ai_past_paper' ? html`<p style="margin-top:8px">${sourceBadge(paper)}${paper.shadow_of_title ? html` <span class="small muted">modelled on the official ${paperDisplayTitle({ ...paper, title: paper.shadow_of_title })}</span>` : ''}</p>` : ''}
      ${hwRole === 'teacher' ? html`<div class="paper-card__foot">
        ${settable ? html`<a class="btn btn--sm btn--ghost" href="${paperHref(paper)}">View</a>${hwButton(paper, true)}`
          : html`<span class="paper-card__status" title="Some of this paper's questions are not on the site yet, so it can't be set as homework.">Not all questions on the site yet</span><a class="btn btn--sm" href="${paperHref(paper)}">View</a>`}
      </div>` : html`<div class="paper-card__foot">
        ${status === 'done'
          ? html`<span class="paper-card__score"><b>${Math.round(summary.best.percentage)}%</b>${summary.best.grade && subject.grade_policy !== 'raw_marks_only'
                ? html`<span class="grade-stamp" data-rag="${ragFor(summary.best.percentage)}" title="Indicative grade">${summary.best.grade}</span>`
                : ragBadge(ragFor(summary.best.percentage), null, { label: false })}</span>
              <a class="btn btn--sm" href="${paperHref(paper)}">Review</a>`
          : status === 'progress'
            ? html`<span class="paper-card__status is-progress">In progress</span>
                <a class="btn btn--sm btn--primary" href="${session ? links.session(session.session_id) : paperHref(paper)}">Resume</a>`
            : paper.resources_only
              ? html`<span class="paper-card__status">${paper.catalogue_verified ? 'Source resources' : 'Source unavailable'}</span><a class="btn btn--sm" href="${paperHref(paper)}">View resources</a>`
              : html`<span class="paper-card__status">Not started</span><a class="btn btn--sm" href="${paperHref(paper)}">${action}</a>`}
      </div>${hwRole === 'admin' && settable ? html`<div class="paper-card__hw">${hwButton(paper, false)}</div>` : ''}`}
    </li>`;
  }

  function list() {
    const visible = filterPaperLibrary(papers, filters, subject, statusOf);
    const demo = visible.filter((paper) => paper.is_sample);
    const bySeries = groupBy(visible.filter((paper) => !paper.is_sample), (paper) => `${paper.year}|${paper.series || ''}`);
    if (!visible.length) {
      return emptyState({
        iconName: 'file',
        title: papers.length ? 'No papers match these filters' : 'No papers here yet',
        text: papers.length ? 'Change the filters to see more.' : paperType === 'ai_past_paper' ? 'AI practice papers are available for Edexcel GCSE Maths (1MA1 Higher) and A-level Maths (9MA0) so far.' : subject.catalogue_note || 'Papers for this subject have not been added.',
      });
    }
    // Undated official samples (year null) sort last under their own heading, never "null".
    const keys = [...bySeries.keys()].sort((a, b) => {
      const [yearA, seriesA] = a.split('|');
      const [yearB, seriesB] = b.split('|');
      return (Number(yearB) || 0) - (Number(yearA) || 0) || seriesA.localeCompare(seriesB);
    });
    return html`${keys.map((key) => {
        const [year, series] = key.split('|');
        const dated = Number(year) > 0;
        const heading = dated ? year : 'Official samples';
        const note = dated ? (series ? `${series} series` : '') : 'specimen papers from the board';
        return html`<section class="paper-group">
          <div class="paper-group__head"><h2>${heading}</h2>${note ? html`<span class="hand">${note}</span>` : ''}</div>
          <ul class="paper-cards">${bySeries.get(key).map(card)}</ul>
        </section>`;
      })}
      ${demo.length
        ? html`<section class="paper-group">
            <div class="paper-group__head"><h2>Demo papers</h2><span class="hand">sample content to try question-by-question</span></div>
            <ul class="paper-cards">${demo.map(card)}</ul>
          </section>`
        : ''}`;
  }

  // Progress counts the papers of the tier on show.
  const tierPapers = () => papers.filter((paper) => filters.tier === 'all' || paper.tier === filters.tier);
  const hasUnverifiedCatalogue = papers.some((paper) => paper.catalogue_generated && !paper.catalogue_verified);
  const filterGroup = (key, label, options) =>
    html`<div class="filter-group" role="radiogroup" aria-label="${label}">
      <p class="field__label">${label}</p>
      <div class="chips">
        ${options.map(([value, text]) => html`<button type="button" class="chip chip--sm" role="radio" aria-checked="${filters[key] === value}" tabindex="${filters[key] === value ? 0 : -1}" data-filter="${key}" data-value="${value}">${text}</button>`)}
      </div>
    </div>`;
  const hasSideFilters = () => qualifications.length > 1 || levels.length > 1 || (tiers.length > 1 && !tieredSubject)
    || years.length + Number(hasSpecimens) > 1 || series.length > 1 || codes.length > 1
    || (hwRole !== 'teacher' && statuses.length > 1);
  const sidebar = () => html`<div class="card ruled tilt-3 side-subject">
      <i class="tape tape--c" aria-hidden="true"></i>
      <div class="side-subject__band"></div>
      <h2 class="h3">${subject.subject}</h2>
      <p class="muted">${subject.level} · ${subject.board} ${subject.spec_code}</p>
      <p class="muted small" style="margin-top:10px">
        ${paperType === 'real_past_paper'
          ? html`Question papers and mark schemes are published by ${subject.board}. ${hwRole === 'teacher' ? 'Open the paper there, or set it as homework for a class.' : 'Open the paper there, sit it here against the clock, then log your marks.'}`
          : paperType === 'ai_past_paper' ? `${plural(papers.length, 'paper')}: AI versions of official papers, question by question, with mark schemes. Written by AI, not by ${subject.board}.` : `${plural(papers.length, 'paper')} available.`}
        ${hasUnverifiedCatalogue ? ' Paper details come from the specification, so check them against the board if something looks wrong.' : ''}
      </p>
      ${paperType === 'real_past_paper' && subject.official_url
        ? html`<a class="btn btn--sm" style="margin-top:14px" href="${subject.official_url}" target="_blank" rel="noopener">${subject.board} past papers ${icon('external', { size: 15 })}</a>`
        : ''}
      ${paperType === 'real_past_paper' && aiPaperCount
        ? html`<p style="margin-top:10px"><a class="btn btn--sm" href="${links.papers(subject.subject_id, 'ai_past_paper', linkTier)}">${icon('sparkle', { size: 15 })} AI practice papers (${aiPaperCount})</a></p>`
        : paperType === 'ai_past_paper'
          ? html`<p style="margin-top:10px"><a class="btn btn--sm" href="${links.papers(subject.subject_id, 'real_past_paper', linkTier)}">Official past papers</a></p>`
          : ''}
    </div>
    ${hasSideFilters() ? html`<div class="card tilt-2 side-filters">
      <i class="tape tape--l" aria-hidden="true"></i>
      <h2 class="h3">Find a paper</h2>
      ${qualifications.length > 1 ? filterGroup('qualification', 'Qualification', [['all', 'Both'], ...qualifications.map(({code, label}) => [code, label])]) : ''}
      ${levels.length > 1 ? filterGroup('level', 'Level', [['all', 'Both'], ...levels.map((level) => [level, level])]) : ''}
      ${tiers.length > 1 && !tieredSubject ? filterGroup('tier', 'Tier', [['all', 'Both'], ...tiers.map((tier) => [tier, tier])]) : ''}
      ${years.length + Number(hasSpecimens) > 1 ? filterGroup('year', 'Year', [['all', 'All'],
        ...years.map(year => [String(year), String(year)]), ...(hasSpecimens ? [['specimens', 'Specimens']] : [])]) : ''}
      ${series.length > 1 ? filterGroup('series', 'Exam series', [['all', 'All'], ...series.map(v => [v,v])]) : ''}
      ${codes.length > 6 ? html`<label class="field"><span class="field__label">Paper or option</span>
        <select class="select select--sm" data-paper-code>
          <option value="all">All papers</option>
          ${codes.map(code => html`<option value="${code}" ${filters.code === code ? 'selected' : ''}>${paperFilterLabel(official, code)}</option>`)}
        </select></label>`
        : codes.length > 1 ? filterGroup('code', 'Paper', [['all', 'All'], ...codes.map(code => [code, /^P\d+$/.test(code) ? 'Paper ' + code.slice(1) : code])]) : ''}
      ${hwRole !== 'teacher' && statuses.length > 1 ? filterGroup('status', 'Status', [['all','All'], ...statuses]) : ''}
      <button type="button" class="linkbtn small" data-clear-papers ${Object.entries(filters).some(([k,v]) => k !== 'tier' && v !== 'all') ? '' : 'hidden'}>Clear paper filters</button>
    </div>` : ''}
    ${hwRole === 'teacher' ? '' : html`<div class="card tilt-1 side-progress">
      <i class="tape tape--r" aria-hidden="true"></i>
      <h2 class="h3">Completed</h2>
      ${(() => {
        const shown = tierPapers().filter(paper => !paper.resources_only);
        const completed = shown.filter((paper) => summaries.has(paper.paper_id)).length;
        return html`<p class="side-progress__row"><span class="muted small">papers sat${tieredSubject && filters.tier !== 'all' ? ` · ${filters.tier}` : ''}</span><b>${completed} <span>of ${shown.length}</span></b></p>
          ${meter(shown.length ? (completed / shown.length) * 100 : 0, 'accent', `${completed} of ${shown.length} papers completed`)}`;
      })()}
    </div>`}`;

  // The visible tier control above the list (tiered GCSEs).
  const tierBar = () => (tieredSubject && !needsTier
    ? html`<div class="tier-switch tier-switch--papers" data-tier-bar>
        <span class="tier-switch__label" id="papers-tier-label">Tier</span>
        <div class="seg" role="radiogroup" aria-labelledby="papers-tier-label">
          ${[...tiers.map((tier) => [tier, tier]), ['all', 'Both tiers']].map(([value, label]) => html`<button type="button" class="seg__opt" role="radio" aria-checked="${filters.tier === value}" tabindex="${filters.tier === value ? 0 : -1}" data-filter="tier" data-value="${value}">${label}</button>`)}
        </div>
        <span class="small muted tier-switch__note">${chosenTier
          ? filters.tier === chosenTier ? `Showing your saved tier. Switch to see ${tiers.filter((tier) => tier !== chosenTier).join(' or ')} papers.` : `Your saved tier is ${chosenTier}.`
          : browsingAsGuest ? '' : isEnrolled ? 'Choose a tier in your subject settings to start on it.' : 'Add the subject to save your preferred tier.'}</span>
      </div>`
    : '');
  const tierPrompt = () => html`<section class="card ruled tier-prompt" data-tier-prompt>
      <h2 class="card__title">Choose Foundation or Higher</h2>
      <p class="muted">${subject.subject} papers are set at Foundation (grades 1 to 5) and Higher (grades 4 to 9). Choose your tier to list its papers.${isEnrolled ? ' Your saved marks and history are kept.' : ''}</p>
      <div class="row row--tight">${subject.tiers.map((tier) => html`<button type="button" class="btn" data-save-tier="${tier}">${tier}</button>`)}</div>
    </section>`;

  tintPage(subject);
  setHtml(
    element,
    html`${head(subject.subject)}
      <div class="stack stack--lg" style="${scStyle(subject)}">
        ${browsingAsGuest
          ? html`<div><a class="btn btn--sm" href="${guestCatalogueHref(subject)}">Choose another subject or board</a></div>`
          : subjectPills(visibleSubjects, subject.subject_id, (id) => links.papers(id, paperType, id === subject.subject_id ? requestedTier : null), taught ? links.account() : undefined)}
        ${subject.catalogue_note ? banner(subject.catalogue_note) : ''}
        ${moduleScopeBanner(bundle)}
        <div class="with-side">
          <aside class="with-side__side" data-side>${sidebar()}</aside>
          <div class="stack" style="min-width:0">${tierBar() ? html`<div data-tier-holder>${tierBar()}</div>` : ''}<div data-list>${needsTier ? tierPrompt() : list()}</div>
            ${references.length ? html`<section class="card ruled stack stack--sm" aria-label="Coursework and teacher references">
              <h2 class="card__title">Coursework and teacher references</h2>
              ${references.map(({label, url}) => html`<a href="${url}" target="_blank" rel="noopener">${label}</a>`)}
            </section>` : ''}
          </div>
        </div>
      </div>`,
  );

  on(element, 'keydown', '[data-filter]', (event, chip) => {
    const chips = [...chip.closest('[role="radiogroup"]').querySelectorAll('[data-filter]')];
    const index = chips.indexOf(chip);
    let next;
    if (event.key === 'Home') next = chips[0];
    else if (event.key === 'End') next = chips.at(-1);
    else if (event.key === 'ArrowRight' || event.key === 'ArrowDown') next = chips[(index + 1) % chips.length];
    else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') next = chips[(index - 1 + chips.length) % chips.length];
    if (!next) return;
    event.preventDefault();
    if (next === chip) return;
    next.focus();
    next.click();
  });
  on(element, 'click', '[data-hw-paper]', (event, button) => {
    const paper = bundle.papersById.get(button.dataset.hwPaper);
    if (!paper || hwRole === 'none') return;
    setAsHomework({ subjectId: subject.subject_id, kind: 'paper', paperId: paper.paper_id, title: paper.title,
      back: { href: location.hash, label: 'Back to Past papers' } }, context.navigate);
  });

  function applyFilters() {
    remember();
    const clear = $('[data-clear-papers]', element);
    if (clear) clear.hidden = !Object.entries(filters).some(([k,v]) => k !== 'tier' && v !== 'all');
    setHtml($('[data-list]', element), list());
  }
  on(element, 'change', '[data-paper-code]', (_, select) => {
    filters.code = select.value;
    applyFilters();
  });
  on(element, 'click', '[data-clear-papers]', () => {
    for (const key of Object.keys(filters)) if (key !== 'tier') filters[key] = 'all';
    setHtml($('[data-side]', element), sidebar());
    applyFilters();
  });
  on(element, 'click', '[data-filter]', (event, chip) => {
    filters[chip.dataset.filter] = chip.dataset.value;
    if (filters.year === 'specimens' && filters.series !== 'all') {
      filters[chip.dataset.filter === 'year' ? 'series' : 'year'] = 'all';
    }
    if (chip.dataset.filter === 'tier') {
      // Paper codes follow the tier; a code from the other tier no longer applies.
      codes = codesFor(filters.tier);
      if (!codes.includes(filters.code)) filters.code = 'all';
      setHtml($('[data-side]', element), sidebar());
      const holder = $('[data-tier-holder]', element);
      if (holder) setHtml(holder, tierBar());
    }
    for (const other of element.querySelectorAll('[data-filter]')) {
      const selected = other.dataset.value === filters[other.dataset.filter];
      other.setAttribute('aria-checked', String(selected));
      other.tabIndex = selected ? 0 : -1;
    }
    if (chip.dataset.filter === 'tier') {
      $(`[data-filter="tier"][data-value="${CSS.escape(filters.tier)}"]`, element)?.focus();
    }
    applyFilters();
  });
  on(element, 'click', '[data-save-tier]', async (event, button) => {
    const tier = validTier(subject, button.dataset.saveTier);
    if (!isEnrolled) {
      context.navigate(routeOf(links.papers(subject.subject_id, paperType, tier)));
      return;
    }
    await saveSubjectSettings(subject.subject_id, { tier });
    context.refresh();
  });
}
