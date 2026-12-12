// Count what a guest can discover, after pack overlays, scope, linked prerequisites,
// source/mark-scheme checks and parent suppression in questionAvailability.
import { familyName } from '../../js/engine/subject-catalogue.js';
import { isSafeUrl } from '../../js/core/dom.js';

// Crop paths resolve to per-booklet catalogues in js/data/source-images.js.
// A held prompt, context or scheme disqualifies its entire linked entry.
export function landingTotals(published) {
  const checks = new Map();
  function visible(url) {
    const match = /^assets\/([a-z]+)\/([A-Z0-9_]+)\//.exec(url);
    if (!match) return true;
    const path = `${match[1]}-assets/${match[2]}.json`;
    if (!checks.has(path)) checks.set(path, published(path));
    return checks.get(path);
  }
  const visiblePart = ({ content, context }) => [
    content?.question_image_url, content?.mark_scheme_image_url, context?.stem_image_url,
    context?.lead_in_image_url, context?.full_question_image_url, ...(context?.article?.page_image_urls || []),
  ].every(visible);

  const subjects = new Set();
  const points = new Set();
  const papers = new Set();
  const questions = new Set();

  function add(bundle, leaves, { modes, entries }) {
    subjects.add(familyName(bundle.subject));
    for (const id of leaves) points.add(id);

    const byPaper = new Map();
    if (modes.includes('individual') || modes.includes('picker')) {
      for (const entry of entries) {
        const parts = entry.parts || [entry];
        if (!parts.every(visiblePart)) continue;
        for (const part of parts) {
          if (part.source_type !== 'real_past_paper') continue;
          if (!byPaper.has(part.paper_id)) byPaper.set(part.paper_id, new Map());
          byPaper.get(part.paper_id).set(part.question_id, part);
        }
      }
    }
    for (const paper of bundle.papers) {
      if (paper.paper_type !== 'real_past_paper' || paper.is_sample || paper.historical_only) continue;
      const parts = byPaper.get(paper.paper_id);
      const pdf = isSafeUrl(paper.full_paper_pdf_url) && paper.full_paper_pdf_url.split('#')[0];
      const source = paper.question_source_sha256 || parts?.values().next().value?.provenance?.question_source_sha256;
      // Official specimens are useful practice, but are not past exam sittings.
      // Count a real paper only if the site offers the paper itself or scored questions.
      if (!paper.is_official_sample && paper.year && (pdf || parts?.size)) {
        papers.add(source || pdf || paper.paper_id);
      }
      for (const part of parts?.values() || []) {
        const { question_source_sha256: hash, source_regions: regions } = part.provenance || {};
        // Identical printed regions survive re-imports under new ids. Older banks
        // reuse a single prompt image for variants (e.g. Drama set texts).
        if (hash && regions?.length) questions.add(JSON.stringify([hash, regions]));
        else if (part.content?.question_image_url) {
          questions.add(JSON.stringify([part.content.question_image_url, part.question_number, part.part_label]));
        } else questions.add(part.question_id);
      }
    }
  }

  const read = () => ({ subjects: subjects.size, papers: papers.size, spec_points: points.size, questions: questions.size });
  return { add, read };
}
