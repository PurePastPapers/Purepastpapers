import { eligibleQualificationCodes, levelOf } from './paper-identity.js';

export const specimen = p => Boolean(p.is_official_sample || p.year == null && /sample|specimen/i.test(p.series || p.title || ''));
const match = (filter, value) => !filter || filter === 'all' || filter === String(value);

export function filterPaperLibrary(papers, filters, subject, statusOf = () => '') {
  const constrained = Object.values(filters).some(value => value && value !== 'all');
  return papers.filter(p => {
    if (p.is_sample) return !constrained;
    if (!match(filters.status, statusOf(p)) || !match(filters.level, levelOf(p, subject))) return false;
    if (filters.qualification && filters.qualification !== 'all' &&
        !eligibleQualificationCodes(p).includes(filters.qualification)) return false;
    return match(filters.year, specimen(p) ? 'specimens' : p.year) && match(filters.series, p.series)
      && match(filters.code, p.paper_code) && match(filters.tier, p.tier);
  });
}

// A paper code can refer to different titles at different levels or in
// adapted sittings. Only attach a title that is common to the visible options.
export function paperFilterLabel(papers, code) {
  const matching = papers.filter(p => p.paper_code === code);
  const titles = new Set(matching.map(p => String(p.title || '')
    .replace(/^(?:(?:january|june|may|november|october|summer|autumn|winter|spring|march|february)\s+\d{4}|(?:official )?(?:sample|specimen)(?: set \d+)?)\s*[·–-]?\s*/i,'')
    .trim()).filter(Boolean));
  if (titles.size !== 1) return code;
  const [title] = titles;
  return title === code || title.startsWith(code + ' ') ? title : code + ' · ' + title;
}
