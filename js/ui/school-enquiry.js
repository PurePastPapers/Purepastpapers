// "For schools: get in touch" button and form. A school (teacher, head of department, SLT, business
// manager) asks for details or to be set up. Works signed out. Stored with the site feedback through
// submit_site_feedback (page "school-enquiry"), so the existing feedback email alerts pick it up;
// read them in Supabase (Table editor → site_feedback, page = school-enquiry).
// To set a school up afterwards: Teacher requests → Schools → Add school, then approve its first
// senior leader (docs/teacher-phase1-admin.md).

import { html, on } from '../core/dom.js';
import { getClient } from '../data/adapters/supabase-adapter.js';
import { PRIVACY_CONTACT_EMAIL } from '../config/privacy.config.js';

const EMAIL = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
const WANTS = [
  ['details', 'Send me more details'],
  ['setup', 'Set our school up'],
  ['call', 'Arrange a call or demo'],
];

/** The button. Put it anywhere; wireSchoolEnquiry() on an ancestor makes it open the form. */
export function schoolEnquiryButton({ label = 'For schools: get in touch', className = 'btn' } = {}) {
  return html`<button type="button" class="${className}" data-school-enquiry>${label}</button>`;
}

function formBody() {
  return html`<p>Tell us about your school and we’ll reply by email, usually within two school days. There’s no cost to ask.</p>
    <div class="stack">
      <label class="field"><span class="field__label">Your name</span>
        <input class="input" name="enquiry-name" maxlength="80" autocomplete="name" required placeholder="e.g. Ms Patel" /></label>
      <label class="field"><span class="field__label">Your role</span>
        <input class="input" name="enquiry-role" maxlength="80" placeholder="e.g. Deputy head, Head of science" /></label>
      <label class="field"><span class="field__label">School</span>
        <input class="input" name="enquiry-school" maxlength="120" autocomplete="organization" required placeholder="e.g. Riverside Academy, Reading" /></label>
      <label class="field"><span class="field__label">School email</span>
        <input class="input" name="enquiry-email" type="email" maxlength="254" autocomplete="email" required placeholder="you@yourschool.org.uk" />
        <span class="field__hint">Please use your school address, so we know the request comes from the school.</span></label>
      <label class="field"><span class="field__label">Phone <span class="muted">(optional)</span></span>
        <input class="input" name="enquiry-phone" type="tel" maxlength="30" autocomplete="tel" /></label>
      <fieldset class="field"><legend class="field__label">What would you like?</legend>
        ${WANTS.map(([value, label], i) => html`<label class="check"><input type="radio" name="enquiry-want" value="${value}" ${i === 0 ? 'checked' : ''} /><span>${label}</span></label>`)}
      </fieldset>
      <label class="field"><span class="field__label">Anything else? <span class="muted">(optional)</span></span>
        <textarea class="input" name="enquiry-message" rows="4" maxlength="1200" placeholder="Year groups, subjects and exam boards, number of pupils, questions about data protection…"></textarea></label>
    </div>`;
}

const value = (dialog, name) => String(dialog.querySelector(`[name="${name}"]`)?.value || '').trim();

/** Opens the form and sends it. Resolves true when it was sent. */
export async function openSchoolEnquiry() {
  const { openModal, toast } = await import('./ui.js');
  const answer = await openModal({
    title: 'Bring PurePastPapers to your school',
    body: formBody(),
    wide: true,
    actions: [
      { label: 'Cancel', cancel: true },
      {
        label: 'Send', variant: 'primary',
        validate: (dialog) => {
          if (value(dialog, 'enquiry-name').length < 2) return 'Add your name.';
          if (value(dialog, 'enquiry-school').length < 3) return 'Add your school’s name.';
          const email = value(dialog, 'enquiry-email');
          if (!EMAIL.test(email) || email.length > 254) return 'Check your email address.';
          return null;
        },
        collect: (dialog) => ({
          name: value(dialog, 'enquiry-name'), role: value(dialog, 'enquiry-role'), school: value(dialog, 'enquiry-school'),
          email: value(dialog, 'enquiry-email').toLowerCase(), phone: value(dialog, 'enquiry-phone'),
          want: dialog.querySelector('[name="enquiry-want"]:checked')?.value || 'details', message: value(dialog, 'enquiry-message'),
        }),
      },
    ],
  });
  if (!answer) return false;
  const want = (WANTS.find(([v]) => v === answer.want) || WANTS[0])[1];
  const message = [
    `School enquiry: ${want}.`,
    answer.role && `Role: ${answer.role}.`,
    answer.phone && `Phone: ${answer.phone}.`,
    answer.message && `Message: ${answer.message}`,
  ].filter(Boolean).join('\n').slice(0, 2000);
  try {
    const client = await getClient();
    const { error } = await client.rpc('submit_site_feedback', {
      p_kind: 'other', p_message: message, p_email: answer.email, p_page: 'school-enquiry',
      p_name: answer.name.slice(0, 80), p_school: answer.school.slice(0, 120),
    });
    if (error) throw error;
    toast('Thanks. We’ll email you soon.', { type: 'success' });
    return true;
  } catch (error) {
    console.warn('School enquiry failed', error);
    toast(`That didn’t go through. Please email us at ${PRIVACY_CONTACT_EMAIL}.`, { type: 'error' });
    return false;
  }
}

/** Makes every [data-school-enquiry] button inside root open the form. Returns the unsubscribe. */
export function wireSchoolEnquiry(root) {
  return on(root, 'click', '[data-school-enquiry]', (event) => {
    event.preventDefault();
    openSchoolEnquiry();
  });
}
