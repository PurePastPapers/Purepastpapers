// Shorten only the leading sitting identity; source metadata keeps its original title.
export function paperDisplayTitle(paper) {
  const title = String(paper.title || '');
  if (!paper.year || paper.is_sample || /^(sample|specimen)\b/i.test(title.trim())) return title;
  const year = String(paper.year).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const prefix = new RegExp(`^(?:January|February|March|April|May|June|July|August|September|October|November|December|Summer|Autumn|Winter|Spring)\\s+${year}(?=\\s|[·:–—-]|$)\\s*(?:[·:–—-]\\s*)?`, 'i');
  const shortened = title.trim().replace(prefix, '');
  return shortened || title;
}
