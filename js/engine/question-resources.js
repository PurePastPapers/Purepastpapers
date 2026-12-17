export function officialResourceUrl(value) {
  try {
    return new URL(value).protocol === 'https:' ? value : null;
  } catch {
    return null;
  }
}

// Some early imports labelled board reports as plain PDFs. These sources
// belong with marking, even when the same link occurs at two levels.
export function isReviewResource(resource) {
  return ['transcript', 'listening_transcript', 'examiner_report', 'mark_scheme'].includes(resource?.kind)
    || /^Official examiner report \(whole paper\)$/i.test(resource?.label || '');
}

const sheets = new Set(['formulae_sheet', 'science_sheet', 'equations_sheet', 'periodic_table', 'data_booklet']);
const materials = new Set(['source_booklet', 'resource_booklet', 'answer_booklet', 'reading_insert',
  'insert', 'erratum', 'preliminary_material', 'candidate_material', 'reference']);

export const isReferenceSheet = resource => sheets.has(resource?.kind);
export const isPaperMaterial = resource => materials.has(resource?.kind);

export function questionResourceUrl(resource) {
  if (isReviewResource(resource)) return null;
  const url = officialResourceUrl(resource?.url);
  if (!url || resource.kind !== 'audio' || !Number.isFinite(resource.start_seconds)) return url;
  const playback = new URL(url);
  const end = Number.isFinite(resource.end_seconds) ? `,${resource.end_seconds}` : '';
  playback.hash = `t=${resource.start_seconds}${end}`;
  return playback.href;
}

// Reviewed anchors for a question whose official grid lives in the publisher PDF.
export function questionSchemePdfLinks(question) {
  const award = question.response_type === 'automatic_credit' && question.official_credit;
  const decision = award && officialResourceUrl(award.url);
  const links = decision ? [{url: decision, label: `Official full-credit decision (PDF page ${award.page})`}] : [];
  const source = officialResourceUrl(question.provenance?.scheme_source_url);
  if (!decision && question.response_type === 'automatic_credit'
      && question.provenance?.scheme_document_kind === 'examiner_report') {
    const page = source?.match?.(/#page=([1-9]\d*)$/)?.[1];
    if (page) links.push({url: source, label: `Official full-credit decision in the examiner report (PDF page ${page})`});
  }
  const { grid, indicative, end } = question.scheme_pdf_pages || {};
  if (!source || ![grid, indicative, end].every(Number.isInteger) || grid < 1 || indicative < 1
    || indicative > end || (grid > indicative && grid <= end)) return links;
  const link = (page, label) => ({ url: `${source.split('#')[0]}#page=${page}`, label });
  const reference = `question ${question.scheme_question_number || question.question_number}`;
  const indicativePages = indicative === end ? `page ${indicative}` : `pages ${indicative}–${end}`;
  if (grid === indicative) return [...links, link(grid, `Official mark scheme for ${reference} (PDF ${indicativePages})`)];
  return [
    ...links,
    link(grid, `Official assessment grid and levels for ${reference} (PDF page ${grid})`),
    link(indicative, `Official indicative content for ${reference} (PDF ${indicativePages})`),
  ];
}

/** Stem URLs that already contain the complete lead-in. The crop build verifies identical pixels. */
export function leadInStems(question) {
  const { lead_in_image_url: lead, stem_image_url: stem } = question.context || {};
  if (!lead) return [];
  const verified = question.lead_in_overlap?.lead === lead ? question.lead_in_overlap.stems || [] : [];
  return [lead, ...verified, ...(stem && question.provenance?.source_lead_in_in_stem ? [stem] : [])];
}

/** A later linked part may introduce new source material after the shared introduction.
 * Legacy composite stems without recorded crop regions belong only in the standalone view.
 */
export function linkedPartStem(part, earlierParts) {
  const stem = part.context?.stem_image_url;
  const regions = part.provenance?.context_regions;
  if (!stem || !Array.isArray(regions) || !regions.length || part.provenance.context_from_linked_part) return null;
  const parent = part.parent_question_id || part.question_number;
  const siblings = earlierParts.filter(other => (other.parent_question_id || other.question_number) === parent);
  if (!siblings.length) return null; // The first part's stem is in the shared introduction.
  const source = part.provenance.question_source_sha256;
  const cropKey = regions => JSON.stringify(regions.map(({page, bbox}) => [page, bbox]));
  const key = cropKey(regions);
  const repeated = siblings.some(other => {
    if (other.content?.question_image_url === stem || other.context?.stem_image_url === stem) return true;
    const prior = other.provenance;
    if (!other.context?.stem_image_url || !source || source !== prior?.question_source_sha256 ||
        !Array.isArray(prior.context_regions)) return false;
    if (cropKey(prior.context_regions) === key &&
        prior.context_includes_stem_image === part.provenance.context_includes_stem_image) return true;
    // A standalone composite can extend the shared introduction through the earlier scored part.
    if (!part.provenance.context_named_parts?.includes(other.question_id) || part.provenance.context_bridge_text) return false;
    return regions.every(({page, bbox}) =>
      prior.context_regions.some(r => r.page === page && r.bbox.slice(0, 3).every((v, i) => v === bbox[i])) &&
      prior.source_regions?.some(r => r.page === page && r.bbox[0] === bbox[0] && r.bbox[2] === bbox[2] &&
        r.bbox[1] <= bbox[3] && bbox[3] <= r.bbox[3]));
  });
  return repeated ? null : stem;
}
