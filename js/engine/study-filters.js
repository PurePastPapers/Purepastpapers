// A student's way into a task is separate from the points it assesses. Keep
// selections serialisable and apply them alongside the normal coverage gates.
import { createAssessmentFilters } from './assessment-filters.js';
import { aliases, canUse, filmTask, movementOf } from './film-study.js';

const english = 'AQA_GCSE_ENGLANG_8700';
const filmCourses = new Set(['EDUQAS_ALEVEL_FILM_A670QS', 'EDUQAS_GCSE_FILM_C670QS', 'OCR_ALEVEL_FILM_H410']);
const skills = {
  '1.1': 'Identifying information', '1.2': 'Analysing language', '1.3': 'Analysing structure',
  '1.4': 'Critical evaluation', '1.5': 'Descriptive or narrative writing',
  '2.1': 'Identifying true statements', '2.2': 'Summary', '2.3': 'Analysing language',
  '2.4': 'Comparing viewpoints and methods', '2.5': 'Writing to present a viewpoint',
};
const skillLabels = {
  p1: 'Paper 1 · All questions', p2: 'Paper 2 · All questions',
  language: 'Both papers · Analysing language',
  ...Object.fromEntries(Object.entries(skills).map(([id, skill]) => [id, 'Paper ' + id[0] + ' · Q' + id[2] + ' · ' + skill])),
};
const filmTerms = {
  'Cinematography': /cinematograph|camera|lighting/i, 'Editing': /\bedit/i, 'Sound': /\bsound|music/i,
  'Performance': /perform|acting|casting/i, 'Mise-en-scène': /mise.en.sc.ne|costume/i,
  'Narrative': /narrative|plot|storytelling/i, 'Representation': /represent|stereotyp/i,
  'Ideology': /ideolog/i, 'Genre': /genre/i, 'Spectatorship': /spectator|audience/i,
  'Context': /context/i, 'Auteur': /auteur|authorship/i, 'Aesthetics': /aesthetic/i,
  'Realism': /realism|naturalism/i, 'Specialist writing': /specialist film writing/i,
};
const essayTerms = {
  'Compare': /compar|contrast/i, 'Analyse': /analys|analyz/i, 'Discuss': /discuss/i,
  'Evaluate a claim': /how far|how (?:useful|important)|extent|agree|evaluate/i,
  'Explore': /explor/i, 'Explain': /explain/i, 'Identify or describe': /identify|describe|name one/i,
};
const tags = (text, rules) => Object.keys(rules).filter(key => rules[key].test(text));
const unique = values => [...new Set(values.filter(Boolean))];
const tidy = text => text.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase()
  .replace(/[’'.]/g, '').replace(/&(?:amp;)?/g, ' and ').replace(/[^a-z0-9]+/g, ' ').trim();
const option = (value, label = value) => ({ value, label });
const filmKeys = ['film', 'partner', 'third'];
const filmsIn = values => filmKeys.map(key => values[key]).filter(Boolean);
const includesWords = (text, words) => (' ' + text + ' ').includes(' ' + words + ' ');

function filmSearch(text, titles) {
  // Search the eligible lists independently of the wording. Two typed names must
  // work together, even when both appear in the same printed list of choices.
  const names = [];
  let remaining = ' ' + tidy(text) + ' ';
  for (const [words, title] of titles) {
    if (!remaining.includes(' ' + words + ' ')) continue;
    names.push(title);
    remaining = remaining.replaceAll(' ' + words + ' ', ' ');
  }
  if (names.length > 1) remaining = remaining.replace(/\b(?:and|with|vs|versus)\b/g, ' ');
  return { names: unique(names), text: names.length ? remaining.trim() : text };
}

function studyRow(q, paper, isFilm) {
  const row = { material: q.is_official_sample || paper?.is_official_sample ? 'specimen' : 'exam' };
  if (q.subject_id === english) {
    const p = /^8700\/([12])$/.exec(q.component || paper?.component)?.[1];
    row.skill = p + '.' + q.question_number;
    row.number = p;
    row.language = ['1.2', '2.3'].includes(row.skill);
  }
  if (isFilm) {
    const text = (q.content?.question_html || q.preview_text || '').replace(/<[^>]*>/g, ' ');
    const task = filmTask(q, text);
    row.number = q.paper_id.match(/_(?:C|0)?([12])$/)?.[1];
    row.section = task?.section;
    row.choices = task?.choices || [];
    row.wording = tidy(text);
    row.concept = tags(text, filmTerms);
    row.task = tags(text, essayTerms);
  }
  return row;
}

export function createStudyFilters(questions, papersById = new Map(), specIndex, course) {
  const subject = questions[0]?.subject_id;
  const isFilm = filmCourses.has(subject);
  const isEnglish = subject === english;
  const assessment = !isFilm && !isEnglish && createAssessmentFilters(questions, papersById, specIndex, course);
  const rows = new Map(questions.map(q => [q.question_id, studyRow(q, papersById.get(q.paper_id), isFilm)]));
  const all = [...rows.values()];
  const films = unique(all.flatMap(row => row.choices?.flat(2) || [])).sort((a, b) => a.localeCompare(b, 'en'));
  const titles = films.flatMap(name => [name, ...(aliases.get(name) || [])].map(s => [tidy(s), name]))
    .sort(([a], [b]) => b.length - a.length);
  const named = (row, title) => titles.some(([words, name]) => title === name && includesWords(row.wording, words));
  const fields = [];
  function field(key, label, empty, options) {
    if (options.length) fields.push({ key, label, empty, options });
  }
  if (isEnglish) {
    field('skill', 'Paper and question', 'Any question or skill', Object.entries(skillLabels)
      .filter(([id]) => all.some(row => id === row.skill || id === 'p' + row.number || (id === 'language' && row.language)))
      .map(([id, label]) => option(id, label)));
  }
  if (isFilm) {
    field('film', 'Film I can use', 'Any set film', films.map(f => option(f)));
    field('section', 'Section', 'All sections', unique(all.map(r => r.section)).sort().map(s => option(s)));
    for (const [key, label, empty] of [['movement', 'Movement', 'Any movement'], ['concept', 'Concept', 'Any concept'], ['task', 'Task', 'Any task']]) {
      const values = unique(all.flatMap(r => key === 'movement' ? r.choices.map(movementOf) : r[key]));
      if (values.length > 1) field(key, label, empty, values.sort().map(t => option(t)));
    }
  }
  if (all.some(r => r.material === 'specimen') && all.some(r => r.material === 'exam')) {
    field('material', 'Source', 'Exams and specimens', [option('exam', 'Exams only'), option('specimen', 'Specimens only')]);
  }

  function compile(values = {}, input = '') {
    const extra = assessment && assessment.compile(values, input);
    let search = input;
    const selected = filmsIn(values);
    const typed = isFilm && input ? filmSearch(input, titles) : { names: [], text: input };
    const requested = unique(selected.concat(typed.names));
    const duplicate = new Set(selected).size !== selected.length;
    let number, question, skill;
    search = extra ? extra.search : typed.text;
    if (isEnglish || isFilm) {
      search = search.replace(/\b(?:paper|component|p)\s*([12])(?=\b|q\d)/i, (_, p) => { number = p; return ' '; })
        .replace(/\b(?:question|q)\s*0*(\d+)\b/i, (_, n) => { question = n; return ' '; });
    }
    if (isEnglish) {
      search = search.replace(/\b(?:analysing language|language analysis|language techniques)\b/i, () => { skill = 'language'; return ' '; })
        .replace(/\b(?:summary|summarising|summarize)\b/i, () => { skill = '2.2'; return ' '; });
    }
    const fitsSkill = (key, row) => !key || key === 'p' + row.number || (key === 'language' ? row.language : key === row.skill);
    const matches = q => {
      const row = rows.get(q.question_id);
      if (!row || (values.material && values.material !== row.material)) return false;
      if (extra && !extra.matches(q)) return false;
      if (number && row.number !== number) return false;
      if (question && parseInt(q.question_number, 10) !== Number(question)) return false;
      if (isEnglish && (!fitsSkill(values.skill, row) || !fitsSkill(skill, row))) return false;
      if (isFilm) {
        if (values.section && values.section !== row.section) return false;
        if (values.concept && !row.concept.includes(values.concept)) return false;
        if (values.task && !row.task.includes(values.task)) return false;
        if (duplicate || !canUse(row.choices, requested, values.movement)) return false;
        if (values.mention === 'named' && !requested.every(title => named(row, title))) return false;
      }
      return true;
    };
    return { search: search.trim(), matches, text: extra?.text };
  }

  function controls(values = {}, pool = questions) {
    if (assessment) {
      const scoped = values.material ? pool.filter(q => rows.get(q.question_id)?.material === values.material) : pool;
      const sources = values.material || new Set(pool.map(q => rows.get(q.question_id)?.material)).size > 1 ? fields : [];
      return [...assessment.controls(values, scoped), ...sources];
    }
    if (!isFilm) return fields;
    const current = [...fields];
    const allowed = pool.map(q => rows.get(q.question_id)).filter(r => r && (!values.section || r.section === values.section));
    const chosen = [];
    for (const [index, key] of filmKeys.entries()) {
      const valid = films.filter(f => allowed.some(r => canUse(r.choices, [...chosen, f], values.movement)));
      if (films.includes(values[key]) && !valid.includes(values[key])) valid.push(values[key]);
      const control = { key, label: ['Film I can use', 'Second film', 'Third film'][index],
        empty: index ? 'Any valid choice' : 'Any set film', options: valid.map(f => option(f)) };
      current.splice(index, index ? 0 : 1, ...(valid.length ? [control] : []));
      if (!valid.includes(values[key])) break;
      chosen.push(values[key]);
    }
    if (chosen.length && (values.mention || allowed.some(r => chosen.every(title => named(r, title))))) {
      current.splice(chosen.length, 0, { key: 'mention', label: 'Film in question', empty: 'Can be used',
        options: [option('named', 'Named in the task')] });
    }
    return current;
  }

  function change(values, key, value) {
    const next = { ...values };
    if (value) next[key] = value;
    else delete next[key];
    if (filmKeys.includes(key)) {
      for (const later of filmKeys.slice(filmKeys.indexOf(key) + 1)) delete next[later];
      delete next.mention;
    }
    return next;
  }
  return { controls, compile, change, isFilm, isEnglish };
}
