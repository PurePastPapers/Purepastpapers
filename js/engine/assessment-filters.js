// Assessment details belong to the printed task. They never replace spec tags,
// broaden a student's route, or count towards topic coverage.
import { naturalCompare } from '../core/utils.js';
import { qualificationCode } from './paper-identity.js';
import { questionOptions } from './set-texts.js';
import { questionResourceUrl } from './question-resources.js';
import { printedChoice } from './printed-choices.js';
import { activities, sciencePractice, topics } from './aqa-science-practice-data.js';

const distinct = list => [...new Set(list.filter(Boolean))];
const languageTasks = new Set(['1EN0', 'C700QS', 'J351', '9EN0', 'H470', 'J282', '9FR0', '9GN0']);
const setWorks = new Set(['1ET0', 'H472']);
const textRoutes = new Set(['C720QS', '4EA1', '4XEA1', '4ET1', '4XET1', '9ET0']);
const religionOptions = new Set(['1RA0', '1RB0']);
const practical = /\b(?:core practical|practical skills assessed|practical skills to be assessed|required practical)\b/i;
const playback = r => questionResourceUrl(r) && (r.kind === 'audio' || /\.mp3([?#]|$)/i.test(r.url));
const labelFor = {
  work: ['Text or set work', 'All works'], poem: ['Named poem', 'Any named poem'], route: ['Study option', 'All options'],
  task: ['Task or skill', 'Any task'],
  calculator: ['Calculator', 'Either setting'], science: ['Science', 'All sciences'],
  scienceTopic: ['Science topic', 'All topics'], practical: ['Required practical', 'All practicals'],
  family: ['Paper or component', 'All papers'], section: ['Section', 'All sections'], format: ['Question type', 'All types'],
  eligibility: ['Resit texts', 'Include all texts'],
};

function paperDetails(p, course) {
  if (!p?.paper_code) return {};
  let code = String(p.paper_code);
  if (course.startsWith('4')) code = code.replace(/R$/, '');
  // 1F can be an untiered History option. Never infer a tier from the letter.
  if (p.tier) code = code.replace(/[FH]$/, '');
  if (course === 'J587') code = code.replace(/^P(\d)$/, '0$1');
  if (course === '0520') code = code.replace(/^([24])1$/, '$1');
  if (course === '0411' && code === '11') code = '1';
  const qualification = qualificationCode(p) || course;
  let title = String(p.title || '')
    .replace(/^(?:(?:january|june|may|november|october|summer|autumn|winter|spring|march|february)\s+\d{4}|(?:official )?(?:sample|specimen)(?: set \d+)?)\s*[·–-]?\s*/i, '')
    .replace(/ *\((?:foundation|higher)(?: tier)?\)| *· *variant R$| *\(specimen[^)]*\)$/gi, '').trim();
  const printed = title.match(/\b(?:paper|unit|component)\s*0*(\d+)/i);
  let number = printed?.[1] || code.match(/^[PC]?0*(\d+)[A-Z]*$/)?.[1];
  if (course === '1HI0' && printed) {
    // Pearson issued the period and British depth studies as combined papers
    // and as separate booklets. Use the actual study option within Paper 2.
    code = number;
    title = {1: 'Paper 1 · Thematic study and historic environment', 2: 'Paper 2 · Period study and British depth study',
      3: 'Paper 3 · Modern depth study'}[number] || title;
  }
  if (course === '8062' && printed) {
    code = number;
    title = number === '1' ? 'Paper 1 · Religions' : 'Paper 2 · Themes';
  }
  if (course === 'C120QS') {
    // U60 is Component 3 for Route A and for Route B.
    number = ({U10:'1', U20:'2', U80:'1', U90:'2'})[code] || '3';
  }
  if (religionOptions.has(course)) {
    code = code[0];
    title = title.split(' · ')[0];
  }
  if (course === '9FM0' && qualification === '9FM0') {
    code = code.replace(/^P([12])$/, '0$1').replace(/^P/, '');
    // The same second options were labelled 4E–G in the specimen series.
    const topic = title.match(/(?:Core Pure|Further Pure|Further Statistics|Further Mechanics|Decision)(?: Mathematics)? [12]\b/i);
    if (topic) {
      code = ({'4E':'4B','4F':'4C','4G':'4D'})[code] || code;
      title = 'A-Level · ' + topic[0];
    }
  }
  if (course === '9MA0' && /^(?:21|22|31|32)$/.test(code)) {
    number = code[0];
    title = 'Paper ' + number + ' · ' + (code.endsWith('1') ? 'Statistics' : 'Mechanics');
  }
  return { family: qualification + '/' + code, title, code, number, qualification, level: p.level };
}

function paperLabels(info) {
  const names = new Map();
  const choices = new Map();
  const multiple = new Set([...info.values()].map(d => d.qualification).filter(Boolean)).size > 1;
  for (const {family, title} of info.values()) {
    if (!family) continue;
    if (!choices.has(family)) choices.set(family, new Map());
    const counts = choices.get(family);
    if (title) counts.set(title, (counts.get(title) || 0) + 1);
  }
  for (const {family, level, qualification, code} of info.values()) {
    if (!family || names.has(family)) continue;
    let title = [...choices.get(family)].sort(([a,n], [b,m]) => m - n || naturalCompare(a,b))[0]?.[0] || code;
    if (multiple && !/^(?:AS |A[ -]?Level )/i.test(title)) title = (level || qualification) + ' · ' + title;
    names.set(family, title);
  }
  const labels = [...names.values()];
  for (const [family,name] of names) {
    if (labels.indexOf(name) !== labels.lastIndexOf(name)) names.set(family, family + ' · ' + name);
  }
  return names;
}

function calculator(q, p, code) {
  if (['1MA1', '8300'].includes(code) && typeof q.calculator === 'boolean') return q.calculator;
  if (code === 'J560' && /^0[1-6]$/.test(p?.paper_code)) return !['02', '05'].includes(p.paper_code);
  if (code === '8365' && /^[12]$/.test(p?.paper_code)) return p.paper_code === '2';
}

// Only a poem the task actually names qualifies. The rest of a printed
// anthology list and a free choice of another poem are not title matches.
function namedPoems(q, code, lineage) {
  if (q.named_poems) return q.named_poems;
  if (code === '9ET0') return lineage.flatMap(([point]) =>
    /^EDX_ENGLIT_(?:MODERN_PD|POET_R)\./.test(point?.id) ? [point.title] : []);
  if (code === '1ET0' && /anthology/i.test(q.section)) {
    return [q.preview_text?.match(/Re-read (.+?) *\. *Choose /)?.[1]];
  }
  if (code === 'A720QS' && q.component === '1' && q.study_option) {
    const title = q.preview_text?.match(/Re-read (?!lines?\b)(.+?) on pages?\b/)?.[1];
    return [title?.match(/[‘“](.+?)[’”](?= |$)/)?.[1] || title];
  }
  return [];
}

function sectionOf(q, code) {
  if (!q.section || q.assessment_section || ['7042', 'H505', 'J411', '1ET0'].includes(code)) return '';
  const title = q.section.trim().replace(/:$/, '').replace(/^([A-H1-9])$/, 'Section $1')
    .replace(/^Section ([A-Z]) - /, 'Section $1 – ');
  if (code === '7152') return title.replace(/US government, politics and comparative theory/i,
    'US Government, politics and comparative theory');
  if (code === '1DT0') return title.split(' – ')[0];
  if (['9SP0', '7692'].includes(code) && !title.includes(' · ')) return 'Paper 2 · ' + title;
  return title;
}

// These are the assessment structures of the named qualifications, including
// the historical options actually present in this bank. Never classify a source
// exercise just because a question mentions the word "source".
function historyTasks(q, p, code) {
  if (code === '7042') {
    if (q.section === 'Section B') return ['Essays'];
    if (q.section === 'Section A' && /^[12]/.test(q.option)) return [q.option.startsWith('1') ? 'Interpretations' : 'Sources'];
  }
  if (code === 'H505') {
    if (q.section === 'B') return ['Essays'];
    if (q.section === 'A' && /^Y1/.test(p?.paper_code)) return ['Sources'];
    if (q.section === 'A' && /^Y3/.test(p?.paper_code)) return ['Interpretations'];
    if (/^Y2/.test(p?.paper_code)) return [q.marks === 10 ? 'Short comparisons' : 'Essays'];
  }
  if (code === '9HI0' && ['1H', '2H', '33'].includes(p?.paper_code)) {
    if (p.paper_code === '1H') return [q.section === 'Section C' ? 'Interpretations' : 'Essays'];
    return [q.section === 'Section A' ? 'Sources' : 'Essays'];
  }
  if (code === '4HI1') {
    if (q.section === 'Paper 1: Depth Studies' && q.part_label === '(a)') return ['Author’s impression'];
    if (q.section === 'Section A: Historical Investigation' && q.part_label === '(b)') return ['Compare sources'];
    if (q.part_label?.startsWith('(c)')) return [q.section === 'Section A: Historical Investigation' ? 'Sources and own knowledge' : 'Essays'];
    if (/^\([ab]\)$/.test(q.part_label)) return ['Describe or explain'];
  }
  return [];
}

function assessmentRow(q, p, details, index, subject, code, resits) {
  const lineage = (q.primary_spec_points || []).map(id => index?.lineage?.(id) || []);
  const leaves = distinct(lineage.map(a => a[0]?.title));
  const options = distinct(questionOptions(subject, q).map(x => x.option.title));
  const row = { family: [details.family], format: [], task: historyTasks(q, p, code), route: [], work: [],
    poem: namedPoems(q, code, lineage), section: [sectionOf(q, code)] };
  const calc = calculator(q, p, code);
  if (calc != null) row.calculator = [calc ? 'yes' : 'no'];
  if (['8464', 'J250', 'J260'].includes(code)) {
    row.science = [q.science || details.title?.match(/\b(Biology|Chemistry|Physics|Combined science)\b/i)?.[1]];
  }

  if (q.practice_work_options?.length) row.work = q.practice_work_options.map(o => o.title);
  else if (q.practice_work || q.study_option || q.work?.title) row.work = [q.practice_work || q.study_option || q.work.title];
  else if (setWorks.has(code)) row.work = leaves;
  else if (textRoutes.has(code)) row.work = options.length ? options : [q.route_title];
  else if (code === '1HI0') row.route = distinct(lineage.map(a => a.at(-1)?.title));
  else if (religionOptions.has(code)) row.route = distinct(lineage.map(a => a.at(-1)?.title.split(' · ')[1]));
  else if (code === '9PL0') row.route = [q.option];
  else if (code !== '9HI0') row.route = options.length ? options : [q.route_title];

  if (resits) row.eligibility = [q.resit_only ? 'resit' : 'ordinary'];
  if (languageTasks.has(code)) row.task = leaves;
  if (q.assessment_section) row.task = [q.assessment_section];
  if (code === 'C120QS' && /^U[1-9]0$/.test(q.component)) {
    const unit = q.component;
    row.route = unit === 'U60' ? ['Route A', 'Route B'] : [/^U[89]/.test(unit) ? 'Route B' : 'Route A'];
    const task = { a: '(a) Define', b: '(b) Describe', c: '(c) Explain', d: '(d) Discuss' };
    row.task = [task[q.part_label?.[1]]];
  }
  if (q.multiple_choice === true || q.question_type === 'multiple_choice' || printedChoice(q)) row.format.push('choice');
  if (q.extended_response === true || q.question_type === 'extended_response') row.format.push('extended');
  const edition = sciencePractice[q.paper_id];
  if (Array.isArray(edition) && edition[0] === q.provenance?.scheme_source_sha256
      && q.question_id.startsWith(q.paper_id + '_') && activities[code]) {
    const record = edition[1][q.question_id.slice(q.paper_id.length + 1)];
    if (record && record[0] === q.marks) {
      row.practical = record[1].map(String);
      row.scienceTopic = record[2];
    }
  }
  if (row.practical?.length || lineage.some(a => a.some(n => practical.test(n.title)))) row.format.push('practical');
  if (q.context?.official_resources?.some(playback)) row.format.push('audio');
  if (q.context?.official_resources?.some(r => ['recording_download', 'audio_archive'].includes(r.kind) && questionResourceUrl(r))) {
    row.format.push('archive');
  }
  if (q.translation_direction === 'es-en') row.format.push('to-en');
  if (q.translation_direction === 'en-es') row.format.push('to-es');
  return row;
}

const captions = {
  format: { choice: 'Multiple choice', extended: 'Extended response', practical: 'Practical skills',
    audio: 'Listening with audio', archive: 'Audio download (ZIP)', 'to-en': 'Spanish to English', 'to-es': 'English to Spanish' },
  calculator: { yes: 'Calculator allowed', no: 'Non-calculator' },
  eligibility: { ordinary: 'Exclude resit-only texts', resit: 'Resit-only texts' },
};

export function createAssessmentFilters(questions, papers, index, subject = questions[0]?.subject_id) {
  const code = (questions[0]?.subject_id || '').split('_').at(-1);
  const resits = questions.some(q => q.resit_only);
  const info = new Map(distinct(questions.map(q => q.paper_id)).map(id => [id, paperDetails(papers.get(id), code)]));
  const names = paperLabels(info);
  const rows = new Map(questions.map(q => [q.question_id,
    assessmentRow(q, papers.get(q.paper_id), info.get(q.paper_id) || {}, index, subject, code, resits)]));
  function label(key, value) {
    if (key === 'family') return names.get(value);
    if (key === 'scienceTopic') return topics[value] + ' · ' + value;
    if (key === 'practical') return value + ' · ' + activities[code][Number(value) - 1];
    if (code === '8365' && key === 'calculator') return value === 'no' ? 'Paper 1 · Non-calculator' : 'Paper 2 · Calculator';
    return captions[key]?.[value] || value;
  }
  const all = [...rows.values()];
  const keys = Object.keys(labelFor).filter(k => all.some(v => v[k]?.some(Boolean)));
  const fits = (row, values, except) => keys.every(k => k === except || !values[k] || row?.[k]?.includes(values[k]));
  const text = q => {
    const row = rows.get(q.question_id);
    if (!row) return '';
    return keys.flatMap(k => {
      const values = k === 'work' && q.practice_work ? [q.practice_work] : row[k] || [];
      return values.filter(Boolean).map(value => label(k, value));
    }).join(' ');
  };

  // Compare actual membership, not counts. If two controls split this pool in
  // exactly the same way, show just the first. Keep a saved choice clearable.
  function controls(values, pool) {
    const fields = [], shown = new Set();
    const allowed = pool.map(q => rows.get(q.question_id)).filter(Boolean);
    for (const key of keys) {
      const members = new Map();
      let total = 0;
      for (const row of allowed) {
        if (!fits(row, values, key)) continue;
        for (const value of row[key] || []) if (value) {
          if (!members.has(value)) members.set(value, []);
          members.get(value).push(total);
        }
        total++;
      }
      const selected = values[key];
      if (selected && !members.has(selected) && all.some(row => row[key]?.includes(selected))) members.set(selected, []);
      const useful = [...members].filter(([value, ids]) => ids.length < total || value === selected);
      if (!useful.length) continue;
      const signature = useful.map(([,ids]) => ids.join(',')).sort().join('|');
      if (!selected && shown.has(signature)) continue;
      shown.add(signature);
      const options = useful.map(([value]) => ({value, label: label(key, value)}))
        .sort((a,b) => naturalCompare(key === 'family' ? a.value : a.label, key === 'family' ? b.value : b.label));
      let [title,empty] = labelFor[key];
      if (key === 'work' && code === 'A680QS') [title,empty] = ['Media product', 'All products'];
      if (key === 'work' && code === 'A660QS') [title,empty] = ['Set work or essay', 'All tasks'];
      if (key === 'work' && code === '9MU0') [title,empty] = ['Essay on a set work', 'All works'];
      if (key === 'route' && religionOptions.has(code)) [title,empty] = ['Religion or text', 'Any religion or text'];
      if (key === 'route' && code === 'C120QS') [title,empty] = ['Route', 'Both routes'];
      if (key === 'section' && code === 'C120QS') [title,empty] = ['Section or theme', 'All sections and themes'];
      if (key === 'family' && ['7042','8145','H505','C100QS','9HI0'].includes(code)) title = 'History option';
      fields.push({ key, label: title, empty, options });
    }
    return fields;
  }

  function compile(values, input) {
    // A bare P1 can be a spec code. Recognise the shorthand only in a pair.
    let paper, number, activity;
    const query = activities[code] ? input.replace(/\b(?:rpa?|(?:required\s+)?practical(?:\s+activity)?)\s*0*(\d+)\b/i,
      (_, n) => { activity = n; return ' '; }) : input;
    const search = query.replace(/\b(?:paper|component|unit|p)\s*0*(\d+)\s*[,·-]?\s*(?:question|q)\s*0*(\d+)\b/i,
      (_, p, n) => { paper = p; number = Number(n); return ' '; });
    const matches = q => fits(rows.get(q.question_id), values)
      && (!activity || rows.get(q.question_id)?.practical?.includes(activity)) && (!paper ||
      (info.get(q.paper_id)?.number === paper && parseInt(q.question_number, 10) === number));
    return { search, matches, text };
  }
  return { controls, compile };
}
