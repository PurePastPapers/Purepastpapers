// Placeholder page for a section that belongs to a later phase (PRD sections 5–7), in the
// approved index-card layout (inner-pages/8-coming-soon-ai). The owner removed the
// "tell me when it opens" switch and the sneak peeks from these pages, so they only say
// what the section will do, what is available now, and when it is coming.
// The route, navigation entry and data model already exist; flipping the feature flag in
// js/config/phases.js replaces this page with the real section.

import { FEATURES, isEnabled, PHASES, phaseOf } from '../../config/phases.js?v=ai-marking-pilot-1';
import { html, setHtml } from '../../core/dom.js';
import * as api from '../../data/api.js';
import { icon } from '../icons.js';
import { pageHead } from '../ui.js';
import { links } from '../../core/links.js';

const ICONS = { aiPastPapers: 'sparkle', predictedPapers: 'target', aiMarking: 'check' };
const STATUS = { live: ['Live', 'live'], pilot: ['School pilot', 'live'], partial: ['Partly live', 'live'], coming_soon: ['Coming later', 'soon'] };

export async function mount(element, context) {
  const key = context.options.feature;
  const feature = FEATURES[key];
  const phase = phaseOf(key);
  context.setTitle(feature.title);
  const signedIn = api.isSignedIn();
  if (key === 'aiMarking') {
    setHtml(element, html`${pageHead({
      crumbs: [{ label: 'Home', href: links.home() }, { label: 'AI marking' }],
      title: 'AI marking',
      badge: html`<span class="badge badge--live">School pilot</span>`,
      sub: 'Available to accounts at selected schools and approved developer accounts.',
    })}
    <section class="card ruled stack">
      <h2 class="card__title">Get a suggested mark</h2>
      <p>Open a supported question in Practice, type your answer or save your handwriting, then choose <strong>Mark with AI</strong>. For handwriting, check the image and choose <strong>Mark handwriting</strong>.</p>
      <p>For a custom test or digital past paper, choose <strong>Finish and mark</strong> to review your answers. Check the feedback before saving the marks to your progress.</p>
      <div class="row"><a class="btn btn--primary" href="${links.practice()}">Open Practice</a><a class="btn" href="${links.papers()}">Past papers</a></div>
    </section>`);
    return;
  }
  const live = isEnabled(key);
  const before = PHASES.find((entry) => entry.id === phase.id - 1);

  setHtml(
    element,
    html`${pageHead({
        crumbs: [{ label: 'Home', href: links.home() }, { label: 'Coming later' }, { label: feature.title }],
        title: feature.title,
        badge: live ? html`<span class="badge badge--live">Live</span>` : html`<span class="stamp-soon">Coming in Phase ${phase.id}</span>`,
        sub: feature.lead.replace(/\.$/, '').replace(/^./, (letter) => letter.toLowerCase()),
      })}
      <div class="soon-layout">
        <section class="card ruled tilt-2 soon-main">
          <i class="tape tape--l" aria-hidden="true"></i><i class="tape tape--r" aria-hidden="true"></i>
          <header class="soon-main__head">
            <span class="soon-main__icon" aria-hidden="true">${icon(ICONS[key] || 'sparkle', { size: 30 })}</span>
            <div>
              <h2 class="card__title">What it will do</h2>
              <p class="muted">${live ? `Part of Phase ${phase.id}.` : before ? `Opens once Phase ${before.id} is up and running.` : `Coming in Phase ${phase.id}.`}</p>
            </div>
          </header>
          <ul class="soon-points">
            ${feature.points.map((point) => html`<li>${icon('check', { size: 20 })}<span>${point}</span></li>`)}
          </ul>
        </section>
        <aside class="stack soon-side">
          <section class="card ruled tilt-3">
            <i class="tape tape--r" aria-hidden="true"></i>
            <h2 class="card__title">Available now</h2>
            <p class="muted">Official past papers and customisable practice are live.</p>
            <div class="row" style="margin-top:16px">
              ${signedIn
                ? html`<a class="btn btn--primary" href="${links.practice()}">Practice</a><a class="btn" href="${links.papers()}">Past papers</a>`
                : html`<a class="btn btn--primary" href="${links.signup()}">Create a free account</a><a class="btn" href="${links.login()}">Log in</a>`}
            </div>
          </section>
          <section class="card ruled tilt-1">
            <i class="tape tape--l" aria-hidden="true"></i>
            <h2 class="card__title">Site roadmap</h2>
            <p class="muted small">Explore what’s live, in a pilot or planned.</p>
            <ol class="phases">
              ${PHASES.map(
                (entry) =>
                  html`<li class="${entry.id === phase.id ? 'is-here' : ''}">
                    <span class="phases__num" data-status="${STATUS[entry.status]?.[1]}">${entry.id}</span>
                    <div>
                      <p class="phases__title">${entry.title} ${entry.id === phase.id ? html`<span class="hand">this page</span>` : ''}</p>
                      <p class="small muted">${entry.summary}</p>
                    </div>
                    <span class="badge ${entry.status !== 'coming_soon' ? 'badge--live' : 'badge--soon'}">${STATUS[entry.status]?.[0] || ''}</span>
                  </li>`,
              )}
            </ol>
          </section>
          <p class="hand soon-note">AI content is always labelled, and kept apart from official papers</p>
        </aside>
      </div>`,
  );
}
