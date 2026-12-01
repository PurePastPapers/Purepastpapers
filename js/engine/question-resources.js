export function officialResourceUrl(value) {
  try {
    return new URL(value).protocol === 'https:' ? value : null;
  } catch {
    return null;
  }
}

export function questionResourceUrl(resource) {
  const url = officialResourceUrl(resource?.url);
  if (!url || resource.kind !== 'audio' || !Number.isFinite(resource.start_seconds)) return url;
  const playback = new URL(url);
  const end = Number.isFinite(resource.end_seconds) ? `,${resource.end_seconds}` : '';
  playback.hash = `t=${resource.start_seconds}${end}`;
  return playback.href;
}

// Reviewed anchors for a question whose official grid lives in the publisher PDF.
export function questionSchemePdfLinks(question) {
  const source = officialResourceUrl(question.provenance?.scheme_source_url);
  const { grid, indicative, end } = question.scheme_pdf_pages || {};
  if (!source || ![grid, indicative, end].every(Number.isInteger) || grid < 1 || grid > indicative || indicative > end) return [];
  const link = (page, label) => ({ url: `${source.split('#')[0]}#page=${page}`, label });
  const reference = `question ${question.scheme_question_number || question.question_number}`;
  return [
    link(grid, `Official assessment grid and levels for ${reference} (PDF page ${grid})`),
    link(indicative, `Official indicative content for ${reference} (PDF ${indicative === end ? `page ${indicative}` : `pages ${indicative}–${end}`})`),
  ];
}

/** Stem URLs that already contain the complete lead-in. The crop build verifies identical pixels. */
export function leadInStems(question) {
  const { lead_in_image_url: lead, stem_image_url: stem } = question.context || {};
  if (!lead) return [];
  const verified = question.lead_in_overlap?.lead === lead ? question.lead_in_overlap.stems || [] : [];
  return [lead, ...verified, ...(stem && question.provenance?.source_lead_in_in_stem ? [stem] : [])];
}
