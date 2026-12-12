// International GCSE entries use the GCSE grade scale in the registry.
export function catalogueLevel(subject) {
  return subject.qualifications?.some(({ label }) => /^(International GCSE|IGCSE)$/i.test(label))
    ? 'International GCSE'
    : subject.level;
}

export const familyName = (subject) => subject.subject_family || subject.subject.replace(/\s*\(.*\)$/, '');

export const familyKey = (subject) => JSON.stringify([catalogueLevel(subject), familyName(subject)]);

export function subjectFamilies(subjects) {
  const families = new Map();
  for (const subject of subjects) {
    const key = familyKey(subject);
    if (!families.has(key)) families.set(key, []);
    families.get(key).push(subject);
  }
  return families;
}

export function specificationCount(subjects) {
  const boards = new Set(subjects.map(({ board }) => board)).size;
  const boardCount = `${boards} exam board${boards === 1 ? '' : 's'}`;
  return boards === subjects.length ? boardCount : `${subjects.length} specifications · ${boardCount}`;
}
