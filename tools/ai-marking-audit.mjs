import { aiMarkingEvidenceGap } from '../js/data/ai-marking-evidence.js';

const provenanceGap = 'source review, provenance or tariff incomplete';
const validHash = value => /^[a-f0-9]{64}$/i.test(value || '');

function sourceUrl(value) {
  if (typeof value !== 'string') return null;
  try {
    const url = new URL(value);
    if (url.protocol !== 'https:' || url.username || url.password) return null;
    url.hash = '';
    return url.href;
  } catch {
    return null;
  }
}

function catalogueSourcePair(question, paper) {
  const p = question.provenance || {};
  const pairs = [
    [p.question_source_url, paper?.full_paper_pdf_url, p.question_source_sha256, paper?.question_source_sha256],
    [p.scheme_source_url, paper?.full_mark_scheme_pdf_url, p.scheme_source_sha256, paper?.scheme_source_sha256],
  ];
  if (pairs.some(([, href]) => !sourceUrl(href))) return 'missing';
  if (sourceUrl(pairs[0][1]) === sourceUrl(pairs[1][1])) return 'conflict';
  for (const [unitUrl, paperUrl, unitHash, paperHash] of pairs) {
    if ((unitUrl && sourceUrl(unitUrl) !== sourceUrl(paperUrl)) ||
        (validHash(unitHash) && validHash(paperHash) && unitHash.toLowerCase() !== paperHash.toLowerCase())) {
      return 'conflict';
    }
  }
  return pairs.every(([unitUrl, , unitHash, paperHash]) =>
    sourceUrl(unitUrl) || (validHash(unitHash) && validHash(paperHash))) ? 'matched' : 'links only';
}

function stimulusReason(question) {
  const note = question.context?.required_stimulus_unavailable;
  if (typeof note !== 'string') return 'required stimulus unavailable; reason unspecified';
  if (/copyright|permission/i.test(note)) return 'required stimulus redacted or permission unconfirmed';
  if (/recording|audio/i.test(note)) {
    return /not public|available to centres/i.test(note)
      ? 'required audio restricted to centres'
      : 'required audio unavailable';
  }
  if (/video/i.test(note)) return 'required video unavailable';
  return 'required stimulus unavailable; reason unspecified';
}

// Inspection only. The review probe below never enters the generated routing
// table. A catalogue URL or a successful probe is not a source or rights review.
export const matchedSourceReviewReason = 'review flag only; source pair declared and matched';

export function auditEvidenceReason(question, paper, gap, probeRoute) {
  if (gap === 'required stimulus unavailable') return stimulusReason(question);
  if (gap === 'non-written evidence or automatic credit') {
    if (question.response_type === 'automatic_credit') return 'automatic credit';
    return question.provenance?.recording_archive_sha256 ? 'recording required' : 'other response format';
  }
  if (gap === 'scheme scope does not establish the selected part') {
    return question.provenance?.context_basis === 'grouped_dependency'
      ? 'grouped dependency with unverified combined rubric'
      : 'part scheme missing or scope unverified';
  }
  if (gap === 'question or scheme crop missing') {
    if (catalogueSourcePair(question, paper) !== 'missing') return 'crop missing; both paper links recorded';
    return 'crop missing; paper links incomplete';
  }
  if (gap !== provenanceGap) return gap;

  const p = question.provenance || {};
  if (!Number.isSafeInteger(question.marks) || question.marks < 1 || question.marks > 60) return 'tariff outside supported range';
  if (p.part_scheme_tariff_discrepancy) return 'documented part tariff discrepancy';
  if (p.scheme_fallback || p.scheme_document_kind) return 'fallback or alternate scheme document';
  const pair = catalogueSourcePair(question, paper);
  if (pair === 'conflict') return 'question or scheme provenance conflicts with catalogue';
  if (!validHash(p.question_source_sha256) || !validHash(p.scheme_source_sha256)) {
    return pair === 'missing'
      ? 'source hashes missing; paper links incomplete'
      : 'source hashes missing; both paper links recorded';
  }
  const probe = { ...question, provenance: { ...p, review_status: 'model_reviewed' } };
  const furtherGap = aiMarkingEvidenceGap(probe);
  if (furtherGap) return furtherGap;
  if (!probeRoute(probe)) return 'pack route, crop path or prerequisite incomplete';
  return pair === 'matched'
    ? matchedSourceReviewReason
    : 'review flag missing; source pair unconfirmed';
}
