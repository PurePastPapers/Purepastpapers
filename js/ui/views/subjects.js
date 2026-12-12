// My subjects (approved mockups, inner-pages/4-my-subjects): the subjects a student is
// studying, with colour and target grade, plus the catalogue to add more (PRD section 2).

import { CATEGORY_GROUPS } from '../../config/app.config.js';
import { $, html, on, setHtml } from '../../core/dom.js';
import * as api from '../../data/api.js';
import { getBundle, getPublishedAvailability, getSubjects } from '../../data/content-repository.js';
import { catalogueLevel, familyKey, familyName, specificationCount, subjectFamilies } from '../../engine/subject-catalogue.js';
import { icon } from '../icons.js';
import { addSubject, editSubject } from '../enrol.js';
import { addSubjectButton, addSubjectTile, loadStudent, manageCard, questionAvailability, scopeBundle, subjectSummary, wireColourPicker } from '../student.js';
import { banner, emptyState, openModal, pageHead, toast } from '../ui.js';
import { links } from '../../core/links.js';
import { boardWaitlist, wireBoardWaitlist } from '../board-waitlist.js';
import { allowedSpecs, boardAllowed, schoolBoards } from '../../data/school-boards.js';

const LEVELS = [
  { id: 'gcse', label: 'GCSE', level: 'GCSE' },
  { id: 'igcse', label: 'International GCSE', level: 'International GCSE' },
  { id: 'alevel', label: 'A-Level', level: 'A-Level' },
  { id: 'level3', label: 'Level 3', level: 'Level 3' },
];

// One availability check can fetch hundreds of packs for a single subject.
const MAX_BROWSE_CHECKS = 2;

const shortName = (name) => name.replace(/\s*\(.*\)$/, '');
const listNames = (names) => names.join(', ').replace(/, ([^,]*)$/, ' and $1');

/** Up to three subjects that fit the ones already chosen: same level, same subject group. */
function suggestionsFor(subjects, enrolled) {
  if (!enrolled.length) return [];
  const chosen = new Set(enrolled.map(familyKey));
  const picks = [];
  for (const [key, boards] of subjectFamilies(subjects)) {
    const subject = boards.find(({ has_written_exam }) => has_written_exam);
    if (!subject || chosen.has(key)) continue;
    const partners = enrolled.filter((other) => other.category_group === subject.category_group
      && catalogueLevel(other) === catalogueLevel(subject));
    if (partners.length) picks.push({ subject, partners, boards });
  }
  return picks.sort((a, b) => b.partners.length - a.partners.length).slice(0, 3);
}

export async function mount(element, context) {
  const browsing = context.query.browse === '1';
  context.setTitle(browsing ? 'Choose a subject' : 'My subjects');
  const subjects = await getSubjects();
  // The pupil's school's exam boards (schools step 4). Only adding subjects follows them;
  // browsing for questions stays open to every board.
  const rules = browsing ? null : await schoolBoards();
  const pickable = (subject) => browsing || boardAllowed(rules, subject);
  const availability = new Map();
  const published = browsing ? await getPublishedAvailability() : null;
  const personalScope = (subjectId) => {
    let preferences = null;
    try { preferences = api.getProgress().preferences; } catch { return false; }
    return Boolean(preferences?.moduleRoutes?.[subjectId] || preferences?.setTexts?.[subjectId]);
  };
  const pending = new Set();
  let disposed = false;
  const enrolledAtStart = api.getProgress().enrolled_subjects;
  const chooserSubject = browsing ? subjects.find((subject) => subject.subject_id === context.query.choose) : null;
  const startSubject = chooserSubject || subjects.find((subject) => subject.subject_id === (context.query.subject || enrolledAtStart[0]));
  const startLevel = startSubject && catalogueLevel(startSubject);
  const inferredLevel = LEVELS.find((option) => option.level === startLevel)?.id;
  let level = (chooserSubject ? inferredLevel : LEVELS.find((option) => option.id === context.query.level)?.id)
    || inferredLevel || 'alevel';
  let group = 'all';
  let board = '';
  let search = '';
  let stopPicker = null;
  let browseDialog = null;
  let visibleFamilies;

  const boardOptions = () => {
    const wanted = LEVELS.find(option => option.id === level).level;
    const boards = [...new Set(subjects.filter(subject => catalogueLevel(subject) === wanted && pickable(subject)).map(subject => subject.board))].sort();
    return html`<option value="">All exam boards</option>${boards.map(name => html`<option value="${name}" ${name === board ? 'selected' : ''}>${name}</option>`)}`;
  };

  const catalogue = (enrolledIds) => {
    const wanted = LEVELS.find((option) => option.id === level).level;
    const words = search.trim().toLowerCase();
    const list = subjects.filter(
      (subject) =>
        catalogueLevel(subject) === wanted &&
        pickable(subject) &&
        (group === 'all' || subject.category_group === group) &&
        (!board || subject.board === board) &&
        (!words || `${subject.subject} ${familyName(subject)} ${subject.board} ${subject.spec_code} ${subject.subject_category}`.toLowerCase().includes(words)),
    );
    for (const subject of list) {
      if (!browsing) break;
      if (availability.has(subject.subject_id) || pending.has(subject.subject_id)) continue;
      // Worked out when the site was published, unless this pupil has chosen modules or set texts.
      if (published?.[subject.subject_id] && !personalScope(subject.subject_id)) {
        availability.set(subject.subject_id, published[subject.subject_id]);
        continue;
      }
      if (pending.size >= MAX_BROWSE_CHECKS) continue;
      pending.add(subject.subject_id);
      getBundle(subject.subject_id).then(bundle => {
        availability.set(subject.subject_id, questionAvailability(scopeBundle(bundle)));
      }).catch(() => availability.set(subject.subject_id, { state: 'error', modes: [] })).finally(() => {
        pending.delete(subject.subject_id);
        if (disposed || !element.isConnected || !$('[data-catalogue]', element)) return;
        redrawCatalogue();
        const boardChoice = browseDialog?.querySelector(`[data-board-choice="${CSS.escape(subject.subject_id)}"]`);
        if (boardChoice) {
          boardChoice.href = browseLink(subject);
          $('[data-board-status]', boardChoice).textContent = browseStatus(subject);
        }
      });
    }
    visibleFamilies = subjectFamilies(list);
    if (!list.length) return emptyState({ iconName: 'search', title: 'No subjects match', text: 'Try another level, exam board, group or search. If your exam board isn’t here yet, join the list below and we’ll email you when it’s added.' });
    return html`<div class="catalogue">
      ${[...visibleFamilies].map(([key, members], index) => {
        const subject = members[0];
        const count = members.length;
        const added = members.filter((member) => enrolledIds.has(member.subject_id));
        const others = members.filter((member) => !enrolledIds.has(member.subject_id));
        const contextSubject = others.find((member) => member.subject_id === context.query.subject);
        return html`<article class="card ruled catalogue-card tilt-${[3, 2, 4][index % 3]}">
          <i class="tape tape--c" aria-hidden="true"></i>
          <p class="catalogue-card__cat">${CATEGORY_GROUPS[subject.category_group]?.label || subject.subject_category}</p>
          <h3>${familyName(subject)}</h3>
          ${count > 1 ? html`<p class="small muted">${specificationCount(members)}</p>` : ''}
          <p class="board-chips">${members.map((member) => html`<a class="board-chip${enrolledIds.has(member.subject_id) ? ' is-added' : ''}" data-catalogue-focus="board:${member.subject_id}" href="${browsing ? browseLink(member) : links.subject(member.subject_id)}" aria-label="${member.board} ${member.spec_code} · ${browsing ? browseStatus(member) : 'View topics'}">${member.board} <span>${member.spec_code}</span></a>`)}</p>
          ${count === 1 ? html`<p class="muted small">${subject.spec_notes}</p>
            ${subject.board_note ? html`<p class="small note">${icon('info', { size: 15 })} <span>${subject.board_note}</span></p>` : ''}` : ''}
          ${members.some((member) => member.has_written_exam) ? '' : html`<p class="small warn-note">${subject.no_written_exam}</p>`}
          <footer class="row row--tight">
            ${browsing ? browseAction(members, key) : html`
              ${added.length ? html`<span class="btn btn--sm is-added" aria-disabled="true">${icon('check', { size: 15 })} ${count > 1 ? `Added · ${added.map((member) => `${member.board} ${member.spec_code}`).join(', ')}` : 'Added'}</span>` : ''}
              ${others.length ? html`<button type="button" class="btn btn--sm ${added.length ? '' : 'btn--primary'}" data-enrol="${(contextSubject || others[0]).subject_id}" data-filtered-enrol ${others.length > 1 && !contextSubject ? 'data-choose-in-window' : ''}>${added.length ? '+ Another board' : '+ Add subject'}</button>` : ''}
              ${count === 1 ? html`<a class="btn btn--sm" href="${links.subject(subject.subject_id)}">${subject.has_written_exam === false ? 'Assessment resources' : 'View topics'}</a>` : ''}
            `}
          </footer>
        </article>`;
      })}
    </div>`;
  };

  const hasQuestions = (subject) => availability.get(subject.subject_id)?.modes.length > 0;
  const browseLink = (subject) => hasQuestions(subject)
    ? links.practice({
      subject: subject.subject_id,
      mode: context.query.mode,
      tier: context.query.subject === subject.subject_id ? context.query.tier : null,
    })
    : links.subject(subject.subject_id);

  function browseStatus(subject) {
    if (hasQuestions(subject)) return 'Find questions';
    if (subject.has_written_exam === false) return 'Assessment resources';
    const answer = availability.get(subject.subject_id);
    if (!answer) return 'Checking questions…';
    if (answer.state === 'error') return 'Could not load questions · View subject';
    if (answer.state === 'scope-empty') return 'Check your selection';
    return 'Questions coming soon';
  }

  function browseAction(members, key) {
    const available = members.filter(hasQuestions);
    if (available.length === 1 || members.length === 1) {
      const choice = available[0] || members[0];
      return html`<a class="btn btn--sm ${available.length ? 'btn--primary' : ''}" data-catalogue-focus="action:${key}" href="${browseLink(choice)}">${browseStatus(choice)}</a>`;
    }
    return html`<button type="button" class="btn btn--sm ${available.length ? 'btn--primary' : ''}" aria-haspopup="dialog" data-browse-family="${key}" data-catalogue-focus="action:${key}">${available.length ? 'Find questions' : 'View exam boards'}</button>`;
  }

  async function draw() {
    stopPicker?.();
    const student = browsing ? null : await loadStudent();
    const enrolledIds = new Set(student?.progress.enrolled_subjects);
    const enrolled = student?.progress.enrolled_subjects.map((id) => student.bundles.get(id)).filter(Boolean) || [];
    const suggestions = suggestionsFor(subjects.filter(pickable), enrolled.map((bundle) => bundle.subject));
    // Subjects the pupil studies on a board their school did not choose: offer the switch.
    const offBoard = enrolled.map((bundle) => bundle.subject).filter((subject) => !boardAllowed(rules, subject))
      .map((subject) => ({ subject, options: [...allowedSpecs(rules, subject)].map((id) => subjects.find((s) => s.subject_id === id)).filter(Boolean) }));

    setHtml(
      element,
      html`${pageHead({
          title: browsing ? 'Choose a subject' : 'My subjects',
          sub: browsing ? 'Choose a qualification, subject and exam board to find questions.' : 'what you study, your target grades and the topics you’ve learned',
          crumbs: [{ label: 'Home', href: links.home() }, { label: browsing ? 'Choose a subject' : 'My subjects' }],
        })}
        ${context.query.welcome && !enrolled.length
          ? banner(html`<strong>Welcome.</strong> Start by adding your subjects below. Next you will tick the topics you have learned so far.`)
          : ''}
        ${!browsing && !api.isSignedIn() ? banner(html`Browse and filter for free. Your guest choices last until you refresh or close this page. <a href="${links.signup()}">Create a free account</a> to save progress across your devices.`) : ''}
        ${offBoard.map(({ subject, options }) => banner(html`<strong>${rules.school} uses ${options.map((s) => `${s.board} ${s.spec_code}`).join(' or ')} for ${subject.level} ${subject.subject.replace(/\s+[A-Z]$/, '')}.</strong>
          You’re studying ${subject.board} ${subject.spec_code}. Switching keeps all your ${subject.board} progress, so you can switch back.
          <span class="row row--tight" style="margin-top:8px">${options.map((s) => html`<button type="button" class="btn btn--sm btn--primary" data-switch-from="${subject.subject_id}" data-switch-to="${s.subject_id}">Switch to ${s.board} ${s.spec_code}</button>`)}</span>`, { type: 'warn' }))}
        ${browsing ? '' : html`<section class="dash-block" style="margin-top:10px" aria-labelledby="now-title">
          <div class="section-title">
            <h2 id="now-title">Studying now</h2>
            ${enrolled.length ? addSubjectButton('#add-title') : ''}
            ${enrolled.length ? html`<span class="hand">tap the dot to change a subject’s colour</span>` : ''}
          </div>
          ${enrolled.length
            ? html`<div class="dash-subjects">
                ${enrolled.map((bundle, index) => manageCard(bundle, subjectSummary(bundle, student), student.progress, { tilt: [1, 2, 3, 4][index % 4] }))}
                ${addSubjectTile('#add-title', { tilt: [1, 2, 3, 4][enrolled.length % 4] })}
              </div>`
            : html`<div class="empty">
                <h3 class="empty__title">No subjects yet</h3>
                <p class="empty__text">Pick the subjects you study from the list below. Each one is matched to its exam board and specification.</p>
              </div>`}
          ${enrolled.length ? html`<div class="row" style="margin-top:16px"><button type="button" class="btn" data-add-another>Add another subject</button><a class="btn btn--primary" href="${links.practice({ mode: 'individual' })}">Finish setup · Find questions</a></div>` : ''}
        </section>`}

        <section class="dash-block" aria-labelledby="add-title">
          <div class="section-title"><h2 id="add-title">${browsing ? 'Subjects' : 'Add subjects'}</h2>${browsing ? '' : html`<span class="hand">each one is matched to its exam board and specification</span>`}</div>
          ${suggestions.length
            ? html`<div class="section-title" style="margin-top:6px"><h3 class="h3">Suggested for you</h3><span class="hand">based on ${listNames(enrolled.map((bundle) => shortName(bundle.subject.subject)))}</span></div>
                <div class="suggestions">
                  ${suggestions.map(
                    ({ subject, partners, boards }, index) =>
                      html`<article class="card suggestion tilt-${[2, 3, 1][index]}">
                        <div><h3>${familyName(subject)}</h3><p class="muted small">${catalogueLevel(subject)} · ${boards.length > 1 ? [...new Set(boards.map(item => item.board))].join(', ') : `${subject.board} · ${subject.spec_code}`}</p></div>
                        <button type="button" class="btn btn--sm btn--primary" data-enrol="${subject.subject_id}" ${boards.length > 1 ? 'data-choose-in-window' : ''}>+ Add</button>
                        <p class="hand">fits with ${listNames(partners.map((partner) => shortName(partner.subject)))}</p>
                      </article>`,
                  )}
                </div>`
            : ''}
          <div class="catalogue-bar">
            <div class="seg" role="tablist" aria-label="Level">
              ${LEVELS.map((option) => html`<button type="button" role="tab" class="seg__opt" id="catalogue-level-${option.id}" aria-controls="catalogue-results" aria-selected="${option.id === level}" tabindex="${option.id === level ? 0 : -1}" data-level="${option.id}">${option.label}</button>`)}
            </div>
            <label class="searchbox catalogue-bar__search">${icon('search', { size: 16 })}<input class="input" type="search" placeholder="Search subjects or spec codes" value="${search}" data-search aria-label="Search subjects" /></label>
            <select class="select" aria-label="Filter by exam board" data-board>${boardOptions()}</select>
            <div class="chips" role="radiogroup" aria-label="Subject group">
              ${[['all', 'All'], ...Object.entries(CATEGORY_GROUPS).map(([id, entry]) => [id, entry.label])].map(
                ([id, label]) => html`<button type="button" class="chip chip--sm" role="radio" aria-checked="${group === id}" tabindex="${group === id ? 0 : -1}" data-group="${id}">${label}</button>`,
              )}
            </div>
          </div>
          ${rules?.byCourse.size ? html`<p class="small muted">${rules.school} has chosen exam boards for some courses, so only those boards are listed.</p>` : ''}
          <div id="catalogue-results" role="tabpanel" aria-labelledby="catalogue-level-${level}" tabindex="0" data-catalogue>${catalogue(enrolledIds)}</div>
          ${boardWaitlist({ source: browsing ? 'subjects-browse' : 'my-subjects', title: 'Can’t find your exam board?', text: 'Tell us the board and subject you need and we’ll email you when they’re added. Just your email, no account needed.', compact: true })}
        </section>`,
    );
    stopPicker = wireColourPicker(element);
  }

  const focusCatalogue = (key) => $(`[data-catalogue-focus="${CSS.escape(key)}"]`, element)?.focus({ preventScroll: true });
  const redrawCatalogue = () => {
    const focused = document.activeElement?.dataset.catalogueFocus;
    setHtml($('[data-catalogue]', element), catalogue(new Set(api.getProgress().enrolled_subjects)));
    if (focused) focusCatalogue(focused);
  };

  async function chooseExamBoard(key) {
    const members = visibleFamilies.get(key);
    if (!members) return;
    await openModal({
      title: `Choose an exam board for ${familyName(members[0])}`,
      body: html`<div class="board-picks">${members.map((member) => html`
        <a class="tier-pick__card" data-board-choice="${member.subject_id}" href="${browseLink(member)}">
          <span class="board-pick__name"><b>${member.board}</b> ${member.spec_code} · <span data-board-status>${browseStatus(member)}</span></span>
          ${member.spec_notes ? html`<small>${member.spec_notes}</small>` : ''}
        </a>`)}</div>`,
      onOpen(dialog) {
        browseDialog = dialog;
        on(dialog, 'click', 'a', (event) => {
          if (!event.ctrlKey && !event.metaKey && !event.altKey && !event.shiftKey) dialog.close();
        });
      },
    });
    browseDialog = null;
    if (!disposed) focusCatalogue(`action:${key}`);
  }
  on(element, 'click', '[data-browse-family]', (event, button) => chooseExamBoard(button.dataset.browseFamily));

  function wireCatalogueChoice(selector, ariaState, select) {
    const activate = (button) => {
      for (const option of element.querySelectorAll(selector)) {
        option.setAttribute(ariaState, String(option === button));
        option.tabIndex = option === button ? 0 : -1;
      }
      select(button);
      redrawCatalogue();
    };
    on(element, 'click', selector, (event, button) => activate(button));
    on(element, 'keydown', selector, (event, button) => {
      const options = [...element.querySelectorAll(selector)];
      const index = options.indexOf(button);
      const radio = ariaState === 'aria-checked';
      let next;
      if (event.key === 'Home') next = options[0];
      else if (event.key === 'End') next = options.at(-1);
      else if (event.key === 'ArrowRight' || (radio && event.key === 'ArrowDown')) next = options[(index + 1) % options.length];
      else if (event.key === 'ArrowLeft' || (radio && event.key === 'ArrowUp')) next = options[(index - 1 + options.length) % options.length];
      if (!next) return;
      event.preventDefault();
      activate(next);
      next.focus();
    });
  }

  wireCatalogueChoice('[data-level]', 'aria-selected', (button) => {
    level = button.dataset.level;
    board = '';
    setHtml($('[data-board]', element), boardOptions());
    $('[data-catalogue]', element).setAttribute('aria-labelledby', button.id);
  });
  wireCatalogueChoice('[data-group]', 'aria-checked', (button) => {
    group = button.dataset.group;
  });
  on(element, 'change', '[data-board]', (event, select) => {
    board = select.value;
    redrawCatalogue();
  });
  on(element, 'input', '[data-search]', (event, input) => {
    search = input.value;
    redrawCatalogue();
  });
  const goToAdd = () => {
    $('#add-title', element)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    $('[data-search]', element)?.focus({ preventScroll: true });
  };
  on(element, 'click', '[data-add-another], [data-add-subject]', (event) => {
    event.preventDefault();
    goToAdd();
  });
  on(element, 'click', '[data-enrol]', async (event, button) => {
    const subject = subjects.find((candidate) => candidate.subject_id === button.dataset.enrol);
    const subjectIds = 'filteredEnrol' in button.dataset
      ? new Set(visibleFamilies.get(familyKey(subject)).map((member) => member.subject_id))
      : null;
    const added = await addSubject(subject, {
      initialTier: context.query.subject === subject.subject_id ? context.query.tier || null : null,
      board: !('chooseInWindow' in button.dataset),
      subjectIds,
    });
    if (!added) return;
    await draw();
    $('[data-search]', element)?.focus();
    toast(`${added.subject} (${added.board} ${added.spec_code}) added.`, { type: 'success' });
  });
  on(element, 'click', '[data-edit]', async (event, button) => {
    const subject = subjects.find((candidate) => candidate.subject_id === button.dataset.edit);
    const now = await editSubject(subject);
    if (!now) return;
    await draw();
    if (now.subject_id !== subject.subject_id) toast(`Switched to ${now.board} ${now.spec_code}. Your ${subject.board} progress is kept.`, { type: 'success' });
  });
  on(element, 'click', '[data-switch-to]', async (event, button) => {
    const from = subjects.find((s) => s.subject_id === button.dataset.switchFrom);
    const to = subjects.find((s) => s.subject_id === button.dataset.switchTo);
    if (!(await addSubject(to))) return;
    await api.setEnrolled(from.subject_id, false);
    await draw();
    toast(`Switched to ${to.board} ${to.spec_code}. Your ${from.board} progress is kept.`, { type: 'success' });
  });
  on(element, 'click', '[data-unenrol]', async (event, button) => {
    button.disabled = true;
    const subject = subjects.find((candidate) => candidate.subject_id === button.dataset.unenrol);
    await api.setEnrolled(subject.subject_id, false);
    await draw();
    toast(`${subject.subject} removed. Your progress in it is kept.`);
  });

  const stopWaitlist = wireBoardWaitlist(element);
  await draw();
  if (chooserSubject) chooseExamBoard(familyKey(chooserSubject));
  if (context.query.add) requestAnimationFrame(goToAdd);
  return () => {
    disposed = true;
    browseDialog?.close();
    stopWaitlist();
    stopPicker?.();
  };
}
