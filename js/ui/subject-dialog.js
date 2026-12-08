// The "Add <subject>" / "Edit <subject>" dialog (My subjects mockups): choose the exam board,
// pick a colour, choose a tier (tiered GCSEs, owner choice 2026-11-17: option A cards), set a
// target grade, and (when adding) choose what to do about learned topics.
// The exam board step (owner request 2026-12-04) replaces one catalogue card per board: a
// subject offered by several boards is one card, and the board is chosen here, next to the
// target grade. Changing the board redraws the board-specific steps (tier, modules, set texts,
// learned topics) and keeps the colour and target grade.
// A small preview card on the right shows how the subject will look.
// Subjects with `tier_required` (the GCSE sciences) must be saved with Foundation or Higher:
// there is no "Not decided yet" card and no silent default.

import { html, setHtml } from '../core/dom.js';
import { gradesIn } from '../engine/analytics.js';
import { GRADE_SCHEMES } from '../config/app.config.js';
import { SUBJECT_SWATCHES, subjectSwatchId, subjectTier, targetGrade } from './subject-colours.js';
import { openModal } from './ui.js';
import { patternMark } from './patterns.js';
import { tierRequired } from '../engine/tiers.js';
import { hasModuleRoutes } from '../engine/module-routes.js';
import { readRouteFields, routeFields, savedModuleChoice, wireRouteFields } from './module-scope.js';
import { choiceNoun, hasSetTexts } from '../engine/set-texts.js';
import { readTextFields, savedTextChoice, textFields, textQuestionCounts, wireTextFields } from './set-text-scope.js';

/** The subject's name without its board's letter or bracket ("English Literature A" stays). */
export const familyName = (subject) => subject.subject_family || subject.subject.replace(/\s*\(.*\)$/, '');

const swatchHex = (id) => SUBJECT_SWATCHES.find((s) => s.id === id)?.hex || SUBJECT_SWATCHES[0].hex;

const preview = (subject, hex, target, leaves, learningUnit, coveredCount, tier, pending) =>
  html`<p class="hand subject-dialog__how">how it will look</p>
    <div class="card subject-card" style="--sc:${hex}" data-preview>
      <header class="subject-card__band">${patternMark(subject)}<h3>${pending ? familyName(subject) : subject.subject}</h3><span class="cdot" aria-hidden="true"></span></header>
      <div class="subject-card__body">
        <p class="subject-card__meta">${subject.level} · ${pending ? 'Exam board not chosen' : `${subject.board} ${subject.spec_code}`}${!pending && Array.isArray(subject.tiers) ? html` · <span data-preview-tier>${tier ? `${tier} tier` : 'Tier not chosen'}</span>` : ''}</p>
        <div class="target"><span class="target__grade" data-preview-grade>${target || '–'}</span><span><span class="target__label">Target grade</span>Last paper: <b>none yet</b></span></div>
        <span class="segbar" aria-hidden="true">${Array.from({ length: 8 }, () => html`<i></i>`)}</span>
        ${!pending && subject.has_written_exam && leaves ? html`<p class="subject-card__meta"><span data-preview-covered>${coveredCount}</span>/<span data-preview-leaves>${leaves}</span> ${learningUnit} learned</p>` : ''}
      </div>
    </div>`;

/** One board card's lines: board and spec code, then what sets this spec apart. */
const boardCard = (subject, checked, boards) => {
  const sameBoard = boards.filter((other) => other.board === subject.board).length > 1;
  return html`<label class="tier-pick board-pick"><input type="radio" name="board" value="${subject.subject_id}" ${checked ? 'checked' : ''} /><span class="tier-pick__card"><span class="board-pick__name"><b>${subject.board}</b> ${sameBoard ? `${subject.subject.replace(familyName(subject), '').trim() || subject.subject} · ` : ''}${subject.spec_code}</span>${subject.spec_notes ? html`<small>${subject.spec_notes}</small>` : ''}</span></label>`;
};

/**
 * Everything the window needs to know about one board's subject. Built by the caller (it may
 * load the subject's questions), once per board the pupil picks.
 * @typedef {{ subject: object, leaves?: number, learningUnit?: string, coveredCount?: number,
 *   initialTier?: string|null, papers?: object[], tierCounts?: Record<string, { leaves: number, covered: number }>,
 *   spec?: object, questions?: object[] }} BoardInfo
 */

/**
 * @param {BoardInfo & { mode: 'add'|'edit', boards?: object[], loadBoard?: (subject: object) => Promise<BoardInfo> }} options
 *   subject      the chosen board's subject, or null when the pupil still has to choose one
 *   boards       every board the pupil may pick for this subject (one entry = no board step)
 *   loadBoard    builds the BoardInfo for another board when the pupil picks it
 *   initialTier  preselected tier (e.g. chosen on the subject page before adding)
 *   papers       the subject's papers, to list each tier's paper codes
 *   tierCounts   learning counts per tier ('' = every tier), so the counts follow the tier picked
 *   spec         the full specification, for subjects with module routes (live topic counts)
 *   questions    the whole bank, for set-text subjects (question counts per text)
 * @returns {Promise<null | { subjectId: string, swatch: string, tier: string|null|undefined, target: string|null, learned: 'tick'|'all'|'skip', modules?: object, texts?: object }>}
 */
export function subjectDialog({ mode, boards = null, loadBoard = null, ...first }) {
  const options = boards?.length ? boards : [first.subject];
  const family = first.subject || options[0];
  const original = mode === 'edit' ? first.subject : null;
  const showBoards = options.length > 1;
  const startSwatch = subjectSwatchId(family) || SUBJECT_SWATCHES[0].id;
  const startTarget = mode === 'edit' ? targetGrade(family) : null;
  // The board-specific part of the window; replaced whenever the pupil picks another board.
  let board = null;

  const stepsFor = (info, firstStep, target) => {
    const pending = !info;
    const subject = info?.subject || family;
    const { leaves = 0, learningUnit = 'spec points', coveredCount = 0, initialTier = null, papers = null, tierCounts = null, spec = null, questions = null } = info || {};
    const routed = !pending && hasModuleRoutes(subject);
    const texted = !pending && hasSetTexts(subject);
    const startModules = routed ? savedModuleChoice(subject) || { levels: [], routes: {}, extra: {} } : null;
    const grades = gradesIn(subject.grade_scheme).filter((grade) => grade !== 'U');
    const tiers = !pending && Array.isArray(subject.tiers) ? subject.tiers : [];
    const required = !pending && tierRequired(subject);
    const savedTier = subjectTier(subject);
    const editing = mode === 'edit' && subject.subject_id === original?.subject_id;
    const startTier = [initialTier, editing || required ? savedTier : null].find((tier) => tiers.includes(tier)) || '';
    const countsFor = (tier) => tierCounts?.[tier || ''] || { leaves, covered: coveredCount };
    const tierCodes = (tier) => {
      const codes = [...new Set((papers || []).filter((paper) => paper.tier === tier && !paper.is_sample).map((paper) => paper.paper_code))]
        .sort((a, b) => a.localeCompare(b, 'en', { numeric: true }));
      return codes.length ? `Papers ${codes.join(', ')}` : null;
    };
    const combined = subject.grade_scheme === 'gcse_combined';
    // Raw-mark subjects have no paper grades to rate, but a target can still be set (owner request 2026-12-02).
    const rawOnly = subject.grade_policy === 'raw_marks_only';
    const TIER_INFO = {
      Foundation: { grades: combined ? 'Grades 1-1 to 5-5' : 'Grades 1 to 5', papers: 'F' },
      Higher: { grades: combined ? 'Grades 4-4 to 9-9' : 'Grades 4 to 9', papers: 'H' },
    };
    const tierCard = (value, title, line1, line2) =>
      html`<label class="tier-pick"><input type="radio" name="tier" value="${value}" ${value === startTier ? 'checked' : ''} /><span class="tier-pick__card"><b>${title}</b><span>${line1}</span><small>${line2}</small></span></label>`;
    const below = (grade, steps) => grades[grades.indexOf(grade) + steps];
    const key = (grade) =>
      html`<ul class="band-key">
        <li><span class="band" data-band="exceeding">Exceeding target</span>${grade ? `a paper above ${grade}` : 'a paper above your target'}</li>
        <li><span class="band" data-band="secure">Secure</span>${grade ? `a paper at ${grade}, your target` : 'a paper at your target'}</li>
        <li><span class="band" data-band="developing">Developing</span>${grade && below(grade, 1) ? `one grade below (${below(grade, 1)})` : 'one grade below'}</li>
        <li><span class="band" data-band="needs_work">Needs work</span>two or more grades below</li>
      </ul>`;
    const keep = grades.includes(target) ? target : '';
    // Learned topics are per specification, so a new board asks again, even when editing.
    const askLearned = !pending && subject.has_written_exam && (mode === 'add' || subject.subject_id !== original?.subject_id);
    let step = firstStep;

    const steps = html`${tiers.length
        ? html`<fieldset class="step">
            <legend><i>${step++}</i>Choose your tier</legend>
            <p class="step__hint">${required
              ? 'Choose Foundation or Higher. It sets the specification points, questions, tests and past papers you see. You can change it later.'
              : 'Practice and past papers start with this tier’s questions. Questions printed on both tiers appear in both.'}</p>
            <div class="tier-picks" role="radiogroup" aria-label="Tier" ${required ? 'aria-required="true"' : ''}>
              ${tiers.map((tier) => tierCard(tier, tier, TIER_INFO[tier]?.grades || '', tierCodes(tier) || (TIER_INFO[tier] ? `Papers ${[1, 2, 3].map((n) => `${n}${TIER_INFO[tier].papers}`).join(', ')}` : '')))}
              ${required ? '' : tierCard('', 'Not decided yet', 'Both tiers', 'You can choose later')}
            </div>
          </fieldset>`
        : ''}
      ${routed
        ? html`<fieldset class="step">
            <legend><i>${step++}</i>Choose your qualification and modules</legend>
            <p class="step__hint">Choose one of the combinations permitted by ${subject.board}. Your topic list and questions follow your choices. Ticks in other modules are kept if you change later.</p>
            ${routeFields(subject, startModules)}
          </fieldset>`
        : ''}
      ${texted
        ? html`<fieldset class="step">
            <legend><i>${step++}</i>Choose your ${choiceNoun(subject).plural}</legend>
            <p class="step__hint">Practice and tests only show questions on these ${choiceNoun(subject).one === 'text' ? 'texts' : 'options'}. Ask your teacher if you are not sure, and change them any time.</p>
            ${textFields(subject, savedTextChoice(subject), questions ? textQuestionCounts(subject, questions) : null, swatchHex(startSwatch))}
          </fieldset>`
        : ''}
      <fieldset class="step">
        <legend><i>${step++}</i>Set your target grade</legend>
        <p class="step__hint">${combined
          ? 'Combined Science is one double award, so set one grade for all three sciences, from 9-9 down to 1-1. Your papers are rated against it.'
          : rawOnly
            ? 'Official grade boundaries are not published for these papers yet, so papers show your marks rather than a grade. Your target is saved and shown with this subject.'
            : 'Your papers are rated against this instead of fixed percentages.'}${GRADE_SCHEMES[subject.grade_scheme]?.key ? ` ${GRADE_SCHEMES[subject.grade_scheme].key}` : ''}</p>
        <div class="grade-picks${combined ? ' grade-picks--double' : ''}" role="radiogroup" aria-label="Target grade">
          ${grades.map((grade) => html`<label class="grade-pick"><input type="radio" name="target" value="${grade}" ${grade === keep ? 'checked' : ''} /><span>${grade}</span></label>`)}
          <label class="grade-pick grade-pick--unsure"><input type="radio" name="target" value="" ${keep ? '' : 'checked'} /><span>Not sure yet</span></label>
        </div>
        ${rawOnly ? '' : html`<div data-key>${key(keep)}</div>`}
      </fieldset>
      ${askLearned
        ? html`<fieldset class="step">
            <legend><i>${step++}</i>What have you learned so far?</legend>
            <p class="step__hint">${mode === 'edit'
              ? `${subject.board} has its own specification points, so tick what you’ve covered for it. Your ${original.board} ticks are kept if you switch back.`
              : 'Use the learned-topic filter in practice to limit questions to the topics you’ve ticked.'}</p>
            <div class="opts">
              <label class="opt"><input type="radio" name="learned" value="tick" checked /><span>Choose what I’ve covered</span><small>opens the topic list next</small></label>
              <label class="opt"><input type="radio" name="learned" value="all" /><span>I’ve covered everything</span><small>ticks all <span data-all-count>${countsFor(startTier).leaves}</span> ${learningUnit}${tiers.length ? html`<span data-all-tier>${startTier ? ` on ${startTier}` : ''}</span>` : ''}${routed ? ' in your chosen modules' : ''}</small></label>
              <label class="opt"><input type="radio" name="learned" value="skip" /><span>Skip for now</span></label>
            </div>
          </fieldset>`
        : ''}`;

    return {
      pending, subject, routed, texted, startModules, tiers, required, countsFor, key, spec, steps, startTier, keep,
      previewHtml: preview(subject, swatchHex(startSwatch), keep, countsFor(startTier).leaves, learningUnit, countsFor(startTier).covered, startTier, pending),
    };
  };

  // Sits under the preview card on the left (owner request 2026-12-04), so the board, the card
  // and the steps are all in view at once.
  const boardStep = showBoards
    ? html`<fieldset class="board-side">
        <legend>Exam board</legend>
        <p class="board-side__hint">${mode === 'edit'
          ? 'Switching keeps your progress on this board, so you can switch back.'
          : 'Check the front of a past paper or ask your teacher.'}</p>
        <div class="board-picks" role="radiogroup" aria-label="Exam board" aria-required="true">
          ${options.map((subject) => boardCard(subject, subject.subject_id === first.subject?.subject_id, options))}
        </div>
      </fieldset>`
    : '';
  const colourStep = (n) => html`<fieldset class="step">
      <legend><i>${n}</i>Pick a colour</legend>
      <p class="step__hint">Used for the subject’s header, its tint and its charts.</p>
      <div class="swatches swatches--row" role="radiogroup" aria-label="Colour">
        ${SUBJECT_SWATCHES.map(
          (swatch) =>
            html`<label class="swatch-pick" title="${swatch.label}"><input type="radio" name="swatch" value="${swatch.id}" ${swatch.id === startSwatch ? 'checked' : ''} /><span class="swatch" style="--sc:${swatch.hex}"></span><span class="sr-only">${swatch.label}</span></label>`,
        )}
      </div>
    </fieldset>`;
  const firstBoardStep = 2;
  board = stepsFor(first.subject ? first : null, firstBoardStep, startTarget || '');
  const intro = showBoards
    ? `${family.level} ${familyName(family)}. You can change all of this later.`
    : `${family.level} · ${family.board} ${family.spec_code}. You can change all of this later.`;

  const body = html`<div class="subject-dialog${showBoards ? ' subject-dialog--boards' : ''}">
    <aside class="subject-dialog__preview"><div data-preview-holder>${board.previewHtml}</div>${boardStep}</aside>
    <div class="subject-dialog__steps">
      <p class="muted">${intro}</p>
      ${colourStep(1)}
      <div class="subject-dialog__board" data-board-steps>
        ${board.pending ? html`<p class="board-wait" data-board-wait>Choose your exam board on the left first. Its tiers, set texts and topics appear here.</p>` : ''}
        ${board.steps}
      </div>
    </div>
  </div>`;

  const title = `${mode === 'add' ? 'Add' : 'Edit'} ${showBoards ? familyName(family) : family.subject}`;
  return openModal({
    title,
    wide: true,
    body,
    actions: [
      { label: 'Cancel', cancel: true },
      {
        label: mode === 'add' ? `Add ${showBoards ? familyName(family) : family.subject}` : 'Save',
        variant: 'primary',
        validate: (dialog) => {
          if (board.pending || dialog.querySelector('[data-board-loading]')) return 'Choose your exam board for this subject.';
          return board.required && !dialog.querySelector('input[name="tier"]:checked')?.value ? 'Choose Foundation or Higher for this subject.' : null;
        },
        collect: (dialog) => ({
          subjectId: board.subject.subject_id,
          swatch: dialog.querySelector('input[name="swatch"]:checked')?.value || startSwatch,
          tier: board.tiers.length ? dialog.querySelector('input[name="tier"]:checked')?.value || null : undefined,
          target: dialog.querySelector('input[name="target"]:checked')?.value || null,
          learned: dialog.querySelector('input[name="learned"]:checked')?.value || 'skip',
          ...(board.routed ? { modules: readRouteFields(dialog, board.subject, board.startModules) } : {}),
          ...(board.texted ? { texts: readTextFields(dialog, board.subject) } : {}),
        }),
      },
    ],
    onOpen: (dialog) => {
      dialog.classList.add('modal--subject');
      const currentSwatch = () => dialog.querySelector('input[name="swatch"]:checked')?.value || startSwatch;
      const wireBoard = () => {
        const holder = dialog.querySelector('[data-board-steps]');
        if (board.texted) wireTextFields(holder);
        if (board.routed) wireRouteFields(holder, board.subject, board.spec, (choice, scope, count) => {
          const counter = dialog.querySelector('[data-all-count]');
          if (counter && board.spec) counter.textContent = String(count);
        });
        holder.querySelector('[data-text-fields]')?.style.setProperty('--sc', swatchHex(currentSwatch()));
        dialog.querySelector('[data-preview]')?.style.setProperty('--sc', swatchHex(currentSwatch()));
      };
      wireBoard();
      let picking = 0;
      dialog.addEventListener('change', async (event) => {
        const input = event.target;
        if (input.name === 'board') {
          const ticket = ++picking;
          const target = dialog.querySelector('input[name="target"]:checked')?.value || '';
          const subject = options.find((option) => option.subject_id === input.value);
          const holder = dialog.querySelector('[data-board-steps]');
          setHtml(holder, html`<p class="board-wait" data-board-loading>Loading ${subject.board} ${subject.spec_code}…</p>`);
          const info = loadBoard ? await loadBoard(subject).catch(() => ({ subject })) : { subject };
          if (ticket !== picking) return;
          board = stepsFor(info, firstBoardStep, target);
          setHtml(holder, board.steps);
          setHtml(dialog.querySelector('[data-preview-holder]'), board.previewHtml);
          wireBoard();
          const error = dialog.querySelector('.modal__error');
          if (error) error.hidden = true;
          return;
        }
        if (input.name === 'swatch') {
          dialog.querySelector('[data-preview]').style.setProperty('--sc', swatchHex(input.value));
          dialog.querySelector('[data-text-fields]')?.style.setProperty('--sc', swatchHex(input.value));
        }
        const set = (selector, text) => { const node = dialog.querySelector(selector); if (node) node.textContent = text; };
        // The card's "learned" count follows "I've covered everything" as well as the tier.
        const coveredFor = (counts) => String(dialog.querySelector('input[name="learned"]:checked')?.value === 'all' ? counts.leaves : counts.covered);
        if (input.name === 'learned') {
          set('[data-preview-covered]', coveredFor(board.countsFor(dialog.querySelector('input[name="tier"]:checked')?.value ?? board.startTier)));
        }
        if (input.name === 'tier') {
          const counts = board.countsFor(input.value);
          set('[data-preview-tier]', input.value ? `${input.value} tier` : 'Tier not chosen');
          set('[data-preview-leaves]', String(counts.leaves));
          set('[data-preview-covered]', coveredFor(counts));
          set('[data-all-count]', String(counts.leaves));
          set('[data-all-tier]', input.value ? ` on ${input.value}` : '');
          const error = dialog.querySelector('.modal__error');
          if (error && input.value) error.hidden = true;
        }
        if (input.name === 'target') {
          dialog.querySelector('[data-preview-grade]').textContent = input.value || '–';
          const keyHolder = dialog.querySelector('[data-key]');
          if (keyHolder) setHtml(keyHolder, board.key(input.value));
        }
      });
    },
  });
}
