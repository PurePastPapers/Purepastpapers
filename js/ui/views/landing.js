// Guest landing page. The dashboard has its own route for signed-in visitors.

import { FEATURES, PHASES } from '../../config/phases.js?v=ai-marking-pilot-1';
import { focusSection, html, setHtml } from '../../core/dom.js';
import { getDataManifest, getSubjects } from '../../data/content-repository.js';
import { catalogueLevel, familyName, subjectFamilies } from '../../engine/subject-catalogue.js';
import { icon } from '../icons.js';
import { SUBJECT_SWATCHES } from '../subject-colours.js';
import { liveBadge } from '../ui.js';
import { openWelcome } from '../welcome.js';
import { demoForVisit } from '../demo-subjects.js';
import { links } from '../../core/links.js';
import { boardWaitlist, wireBoardWaitlist } from '../board-waitlist.js';
import { schoolEnquiryButton, wireSchoolEnquiry } from '../school-enquiry.js';

/** The four phases, used on the Account and coming-soon pages. */
export function roadmap() {
  return html`<ol class="roadmap">
    ${PHASES.map(
      (phase) => html`<li class="phase ${phase.status === 'live' ? 'phase--live' : ''}">
        <span class="phase__num" aria-hidden="true">${phase.id}</span>
        <div><p class="row row--tight"><strong>${phase.title}</strong>${phase.status === 'live' ? liveBadge() : phase.status === 'pilot' ? html`<span class="badge badge--live">School pilot</span>` : phase.status === 'partial' ? html`<span class="badge badge--live">Partly live</span>` : html`<span class="badge badge--soon">Coming soon</span>`}</p><p class="muted">${phase.summary}</p></div>
      </li>`,
    )}
  </ol>`;
}

const levels = ['GCSE', 'International GCSE', 'A-Level', 'Level 3'];
const browse = () => html`<a class="btn btn--primary btn--lg" href="${links.subjects({ browse: 1, mode: 'individual' })}">Browse Questions <span aria-hidden="true">→</span></a>`;
const tape = html`<i class="tape tape--c" aria-hidden="true"></i>`;

function illustration() {
  return html`<div class="lp-art" aria-hidden="true">
    <div class="card lp-back"></div>
    <div class="card lp-filter">
      ${tape}
      <div class="lp-caption">GCSE Maths <span>01 / Filter</span></div>
      <strong>✓ Algebra</strong> <strong>✓ Quadratic graphs</strong>
    </div>
    <div class="card lp-sheet">
      <div class="lp-caption">Example question <span>2 marks</span></div>
      <p>Find the roots of <i>x</i>² − 4 = 0.</p>
      <svg viewBox="0 0 320 150" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">
        <path opacity=".65" stroke-width="1.6" d="M12 68H307l-7 -4m7 4-7 4M160 139V8l-4 7m4-7 4 7"/>
        <path stroke="var(--lp-blue)" stroke-width="3.8" d="M55 11Q160 226 265 11"/>
        <g fill="var(--pen)" stroke="none"><circle cx="88" cy="68" r="5"/><circle cx="232" cy="68" r="5"/></g>
        <g class="hand" stroke="none" fill="currentColor"><text x="60" y="94">−2</text><text x="235" y="94">2</text><text x="301" y="91">x</text><text x="171" y="19">y</text></g>
      </svg>
      <div class="hand">x = −2 or x = 2 <svg viewBox="0 0 55 42" fill="none" stroke="var(--good-ink)" stroke-width="5" stroke-linecap="round"><path d="M4 23l12 13Q30 12 51 5"/></svg></div>
    </div>
    <div class="lp-note hand">That’s the one!
      <svg viewBox="0 0 90 53" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"><path d="M4 47Q60 51 79 6m-19 9L80 5l3 22"/></svg>
    </div>
  </div>`;
}

function numbers(totals) {
  const labels = { questions: 'questions & parts', subjects: 'subjects', papers: 'past papers', spec_points: 'spec points' };
  return html`<dl class="card lp-numbers">${Object.entries(labels).map(([key, label]) => html`
    <div><dt>${label}</dt><dd>${totals[key].toLocaleString('en-GB')}${key === 'questions' ? html`
      <svg aria-hidden="true" class="lp-ring" viewBox="0 0 340 104" preserveAspectRatio="none">
        <path pathLength="1" d="M259 10C177 -3 13 7 6 56S226 107 303 82C380 57 300 -6 145 8" />
      </svg>` : ''}</dd></div>`)}</dl>`;
}

function catalogue(subjects, availability) {
  const families = [...subjectFamilies(subjects).values()].sort(([a], [b]) => familyName(a).localeCompare(familyName(b), 'en'));
  const groups = levels.map(level => families.filter(([s]) => catalogueLevel(s) === level));
  return html`<div class="lp-tools"><div class="lp-levels" role="group" aria-label="Qualification">
    ${levels.map((level, i) => html`<button type="button" data-level="${i}" aria-pressed="${i === 0}" aria-controls="lp-list-${i}">${level}</button>`)}
    </div>
    <input type="search" class="input" aria-label="Find a subject at this level" placeholder="Find a subject…" /></div>
    <p hidden data-no-results role="status">No matching subjects at this level. Try another level or search term.</p>
    ${groups.map((group, i) => html`<ul id="lp-list-${i}" aria-label="${levels[i]} subjects" class="lp-list" ${i ? 'hidden' : ''}>
      ${group.map((members) => {
        const first = members[0];
        const resources = members.every(s => availability?.[s.subject_id]?.modes.length === 0);
        return html`<li data-name="${familyName(first).toLowerCase()}"><a href="${links.subjects({ browse: 1, mode: 'individual', choose: first.subject_id })}">
          <span>${familyName(first)}${resources ? html` <small>Resources only</small>` : ''}</span><span aria-hidden="true">→</span>
        </a></li>`;
      })}
    </ul>`)}`;
}

// The data manifest is already requested by getSubjects. Neither request gates the hero.
async function fillCatalogue(element) {
  const list = element.querySelector('[data-levels]');
  try {
    const [manifest, subjects] = await Promise.all([getDataManifest(), getSubjects()]);
    if (!element.isConnected) return;
    if (manifest?.totals) setHtml(element.querySelector('[data-totals]'), numbers(manifest.totals));
    else element.querySelector('[data-totals]').hidden = true;
    setHtml(list, catalogue(subjects, manifest?.availability));
    const search = list.querySelector('input');
    function filter() {
      const query = search.value.trim().toLowerCase().replace(/^maths$/, 'math');
      const current = list.querySelector('ul:not([hidden])');
      for (const item of current.children) item.hidden = !item.dataset.name.includes(query);
      list.querySelector('[data-no-results]').hidden = Boolean(current.querySelector('li:not([hidden])'));
    }
    search.addEventListener('input', filter);
    list.addEventListener('click', event => {
      const button = event.target.closest('[data-level]');
      if (!button) return;
      for (const tab of list.querySelectorAll('[data-level]')) {
        tab.setAttribute('aria-pressed', String(tab === button));
        list.querySelector('#' + tab.getAttribute('aria-controls')).hidden = tab !== button;
      }
      filter();
    });
  } catch {
    element.querySelector('[data-totals]').hidden = true;
    setHtml(list, html`<p>Couldn’t load the subject list. <a href="/subjects/">Open the subject directory</a>.</p>`);
  }
}

// Animate only the stationery. The page reads in order without this enhancement.
function paperMotion(element) {
  if (!window.matchMedia || !window.requestAnimationFrame) return () => {};
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  if (!reduce.addEventListener) return () => {};
  const art = element.querySelector('.lp-art');
  const totals = element.querySelector('[data-totals]');
  const steps = element.querySelector('.lp-steps');
  const review = element.querySelector('.lp-review');
  let frame;
  const progress = node => Math.max(0, Math.min(1, (innerHeight - node.getBoundingClientRect().top) / (innerHeight * .68)));
  function draw() {
    frame = 0;
    const turn = Math.min(1, Math.max(0, (100 - art.getBoundingClientRect().top) / art.offsetHeight));
    const circle = Math.min(1, progress(totals) * 1.7);
    const align = Math.max(0, 1 - progress(steps) * 1.45);
    const fan = progress(review);
    const visible = steps.getBoundingClientRect().top < innerHeight;
    art.style.setProperty('--turn', turn);
    totals.style.setProperty('--circle', circle);
    steps.style.setProperty('--spread', visible ? align : 0);
    review.style.setProperty('--fan', fan);
  }
  function queue() {
    if (!frame && !reduce.matches) frame = requestAnimationFrame(draw);
  }
  function reset() {
    cancelAnimationFrame(frame);
    frame = 0;
    art.style.removeProperty('--turn');
    totals.style.removeProperty('--circle');
    steps.style.removeProperty('--spread');
    review.style.removeProperty('--fan');
    queue();
  }
  addEventListener('scroll', queue, { passive: true });
  addEventListener('resize', queue);
  reduce.addEventListener('change', reset);
  queue();
  return () => {
    cancelAnimationFrame(frame);
    removeEventListener('scroll', queue);
    removeEventListener('resize', queue);
    reduce.removeEventListener('change', reset);
  };
}

export function mount(element, context) {
  context.setTitle('Past papers and practice');
  const demo = demoForVisit();
  const swatch = SUBJECT_SWATCHES.find(({ id }) => id === demo.swatch);
  element.classList.add('view--landing');
  setHtml(element, html`<section class="lp-hero" aria-labelledby="lp-title">
      <div>
        <p class="lp-eyebrow">GCSE · International GCSE · A-Level · Level&nbsp;3</p>
        <h1 id="lp-title" tabindex="-1">Past paper questions, by <span>spec point.</span></h1>
        <p class="lp-lede">Choose your exam board and the topics you’ve covered. Get straight to the questions that match.</p>
        <div class="lp-actions">${browse()}
          <a class="btn btn--lg lp-demo" style="--demo-colour:${swatch.hex}" href="${links.practice({ starter: 1, subject: demo.id })}">Try a ${demo.name} demo</a>
        </div>
        <p class="lp-free">Free to browse and filter. No account needed.</p>
      </div>
      ${illustration()}
    </section>
    <div data-totals></div>
    <section class="lp-section" id="subjects" aria-labelledby="subjects-title">
      <div class="lp-row">
        <div><h2 id="subjects-title">Pick your subject</h2>
        <p>Choose a level and subject, then select your exam board.</p></div>
        ${browse()}
      </div>
      <div class="card lp-directory">${tape}<div data-levels><a href="/subjects/">Browse all subjects</a></div></div>
      <p class="lp-resources"><a href="/subjects/">Subject directory</a> · <a href="/papers/">Past papers &amp; mark schemes</a></p>
    </section>
    <section class="lp-section" id="how" aria-labelledby="how-title">
      <h2 id="how-title">How it works</h2>
      <ol class="lp-steps">
        <li class="card">${tape}<span class="lp-eyebrow">01 / Choose</span><h3>Find your board</h3><p>Check the code against your course so you’re practising the right specification.</p><div class="hand">GCSE Maths · Edexcel 1MA1</div></li>
        <li class="card">${tape}<span class="lp-eyebrow">02 / Filter</span><h3>Tick a topic</h3><p>Pick a whole topic or narrow it down to a single spec point. Filter by year, marks or difficulty.</p><div class="hand">✓ Quadratic graphs</div></li>
        <li class="card">${tape}<span class="lp-eyebrow">03 / Practise</span><h3>Try a question</h3><p>Work through one question at a time, then check your answer against the mark scheme.</p><div class="hand">x = −2 or x = 2 ✓</div></li>
      </ol>
      <div class="lp-actions">${browse()}<button type="button" class="btn" data-open-welcome>Show the quick tour</button></div>
    </section>
    <section class="lp-section" id="features" aria-labelledby="features-title">
      <h2 id="features-title">More ways to revise</h2>
      <div class="lp-features">
        <article>${icon('file')}<h3>Full papers</h3><p>Browse available papers and mark schemes for your exam board.</p><a href="${links.papers()}">Explore past papers →</a></article>
        <article>${icon('clock')}<h3>Build a test</h3><p>Mix questions from different years and topics into a timed practice session.</p></article>
        <article>${icon('chart')}<h3>Data Hub</h3><p>Save marks, track mistakes and see your progress across devices with a free account.</p></article>
      </div>
      <div class="lp-review card ruled">
        ${tape}
        <div><p class="lp-eyebrow">Coming soon</p><h3>Examki</h3>
        <p>Examki brings back questions you got wrong for spaced review. Try them again after a break, then revisit them at longer intervals as you improve.</p>
        <p><strong>Public access is coming soon.</strong></p></div>
        <div class="lp-deck" aria-hidden="true"><span class="card"></span><span class="card"></span><span class="card hand">Review again<br>↻</span></div>
      </div>
      <div class="lp-links"><a href="${links.aiMarking()}">About the AI marking pilot</a>
        <a href="assets/promo/purepastpapers-promo.mp4">Watch the site tour (8 MB)</a>
      </div>
      ${!FEATURES.aiQuestionPool?.enabled && !FEATURES.predictedPapers?.enabled ? html`<p class="lp-free">Also coming soon · AI practice questions and predicted papers, kept separate from official papers.</p>` : ''}
    </section>
    <div class="lp-section">${boardWaitlist({ source: 'home' })}</div>
    <section class="lp-section" id="schools" aria-labelledby="schools-title">
      <div class="lp-row">
        <div><h2 id="schools-title">For schools</h2>
        <p>We work with partner schools on homework from real past papers, with results by class and spec point. Ask us for details or to set your school up.</p></div>
        ${schoolEnquiryButton({ label: 'Get in touch', className: 'btn btn--primary btn--lg' })}
      </div>
    </section>
    <section class="lp-section lp-close" aria-labelledby="close-title">
      <h2 id="close-title">Ready for a question?</h2>
      <div class="lp-actions">${browse()}<a class="btn btn--lg" href="${links.signup()}">Create a free account</a></div>
    </section>`);
  const catalogueReady = fillCatalogue(element);
  const section = context.query.section && document.getElementById(context.query.section);
  if (section) catalogueReady.then(() => {
    if (element.isConnected) { section.scrollIntoView({ block: 'start' }); focusSection(section); }
  });
  const stopWaitlist = wireBoardWaitlist(element);
  const stopEnquiry = wireSchoolEnquiry(element);
  element.querySelector('[data-open-welcome]').addEventListener('click', () => openWelcome({ navigate: context.navigate }));
  const stopMotion = paperMotion(element);
  return () => { stopWaitlist(); stopEnquiry?.(); stopMotion(); };
}
