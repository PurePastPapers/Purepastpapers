// Release gate: fill only after a controlled message is received at the approved inbox.
// Resend sender/domain verification alone is not inbound-delivery evidence.
export const SUPPORT_EMAIL = null;

/** A user-initiated draft. Never takes answers, marks, names, emails or arbitrary URLs. */
export function reportContactHref({ subjectId, paperId, questionId } = {}) {
  if (!SUPPORT_EMAIL) return null;
  const refs = Object.entries({ subjectId, paperId, questionId })
    .filter(([, value]) => typeof value === 'string' && /^[A-Za-z0-9_.:-]{1,120}$/.test(value))
    .map(([key, value]) => `${key}: ${value}`);
  const body = ['Please describe the issue:', '', ...refs].join('\n');
  return `mailto:${SUPPORT_EMAIL}?${new URLSearchParams({ subject: 'Pure Past Papers question report', body })}`;
}
