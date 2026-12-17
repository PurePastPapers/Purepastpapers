/**
 * Home screen greetings. The heading on Home used to always read "Hello, <name>";
 * this picks a different, friendly line each time Home opens.
 *
 * Each line is a function of the pupil's first name. Some lines only make sense at
 * certain times (a morning, a weekend, a late night, December), so each entry can
 * carry a `when` test on the current date. Lines stay calm and short: they greet,
 * they don't nag or tell the pupil what to do next.
 */

const hour = (date) => date.getHours();
const day = (date) => date.getDay(); // 0 Sunday … 6 Saturday
const month = (date) => date.getMonth(); // 0 January … 11 December

const morning = (date) => hour(date) >= 5 && hour(date) < 12;
const afternoon = (date) => hour(date) >= 12 && hour(date) < 17;
const evening = (date) => hour(date) >= 17 && hour(date) < 22;
const lateNight = (date) => hour(date) >= 22 || hour(date) < 5;
const weekend = (date) => day(date) === 0 || day(date) === 6;

/** Lines that suit any time. */
const ANYTIME = [
  (name) => `Hello, ${name}`,
  (name) => `Hi, ${name}`,
  (name) => `Hey, ${name}`,
  (name) => `Hiya, ${name}`,
  (name) => `Welcome back, ${name}`,
  (name) => `Good to see you, ${name}`,
  (name) => `Nice to see you, ${name}`,
  (name) => `Great to have you back, ${name}`,
  (name) => `Look who’s here: ${name}`,
  (name) => `There you are, ${name}`,
  (name) => `Back again, ${name}?`,
  (name) => `Hey there, ${name}`,
  (name) => `Hello again, ${name}`,
  (name) => `Ahoy, ${name}`,
  (name) => `Howdy, ${name}`,
  (name) => `Greetings, ${name}`,
  (name) => `Well hello, ${name}`,
  (name) => `Oh hi, ${name}`,
  (name) => `Ready when you are, ${name}`,
  (name) => `Pull up a chair, ${name}`,
  (name) => `Kettle on, ${name}?`,
  (name) => `Pens at the ready, ${name}`,
  (name) => `Fresh page, ${name}`,
  (name) => `Your desk is ready, ${name}`,
  (name) => `Let’s get going, ${name}`,
  (name) => `Back at it, ${name}`,
  (name) => `Good to have you here, ${name}`,
  (name) => `Hello hello, ${name}`,
  (name) => `Welcome in, ${name}`,
  (name) => `The papers missed you, ${name}`,
  (name) => `Your revision HQ, ${name}`,
  (name) => `Step right in, ${name}`,
  (name) => `Brain warmed up, ${name}?`,
  (name) => `Ready for a few questions, ${name}?`,
  (name) => `One question at a time, ${name}`,
  (name) => `Little and often, ${name}`,
  (name) => `Every mark counts, ${name}`,
  (name) => `Small steps, ${name}`,
  (name) => `You’ve got this, ${name}`,
  (name) => `Nice one for showing up, ${name}`,
  (name) => `Welcome back to your notebook, ${name}`,
  (name) => `Sharpen those pencils, ${name}`,
  (name) => `Highlighters out, ${name}`,
  (name) => `Fancy a past paper, ${name}?`,
  (name) => `Salut, ${name}`,
  (name) => `Hola, ${name}`,
  (name) => `Ciao, ${name}`,
  (name) => `Hallo, ${name}`,
  (name) => `Bonjour, ${name}`,
  (name) => `G’day, ${name}`,
];

/** Lines that only show when `when(date)` is true. */
const TIMED = [
  { when: morning, line: (name) => `Good morning, ${name}` },
  { when: morning, line: (name) => `Morning, ${name}` },
  { when: morning, line: (name) => `Rise and shine, ${name}` },
  { when: morning, line: (name) => `Early bird, ${name}?` },
  { when: morning, line: (name) => `Breakfast and past papers, ${name}?` },
  { when: morning, line: (name) => `Fresh start, ${name}` },
  { when: afternoon, line: (name) => `Good afternoon, ${name}` },
  { when: afternoon, line: (name) => `Afternoon, ${name}` },
  { when: afternoon, line: (name) => `Afternoon session, ${name}?` },
  { when: afternoon, line: (name) => `Post-lunch revision, ${name}?` },
  { when: evening, line: (name) => `Good evening, ${name}` },
  { when: evening, line: (name) => `Evening, ${name}` },
  { when: evening, line: (name) => `Evening session, ${name}?` },
  { when: evening, line: (name) => `Winding down, ${name}?` },
  { when: lateNight, line: (name) => `Burning the midnight oil, ${name}?` },
  { when: lateNight, line: (name) => `Night owl mode, ${name}` },
  { when: lateNight, line: (name) => `Still up, ${name}?` },
  { when: lateNight, line: (name) => `Late one tonight, ${name}?` },
  { when: (date) => day(date) === 1, line: (name) => `Happy Monday, ${name}` },
  { when: (date) => day(date) === 1, line: (name) => `New week, ${name}` },
  { when: (date) => day(date) === 2, line: (name) => `Happy Tuesday, ${name}` },
  { when: (date) => day(date) === 3, line: (name) => `Happy Wednesday, ${name}` },
  { when: (date) => day(date) === 3, line: (name) => `Halfway through the week, ${name}` },
  { when: (date) => day(date) === 4, line: (name) => `Happy Thursday, ${name}` },
  { when: (date) => day(date) === 5, line: (name) => `Happy Friday, ${name}` },
  { when: (date) => day(date) === 5, line: (name) => `Friday already, ${name}` },
  { when: weekend, line: (name) => `Happy weekend, ${name}` },
  { when: weekend, line: (name) => `Weekend revision, ${name}?` },
  { when: (date) => day(date) === 0, line: (name) => `Sunday session, ${name}?` },
  { when: (date) => month(date) === 11, line: (name) => `Cosy revision weather, ${name}` },
  { when: (date) => month(date) === 11 && date.getDate() >= 20, line: (name) => `Happy holidays, ${name}` },
  { when: (date) => month(date) === 0 && date.getDate() <= 7, line: (name) => `Happy New Year, ${name}` },
  { when: (date) => month(date) === 0, line: (name) => `New year, fresh notes, ${name}` },
  { when: (date) => month(date) >= 4 && month(date) <= 5, line: (name) => `Exam season, ${name}. You’ve got this` },
  { when: (date) => month(date) >= 5 && month(date) <= 7, line: (name) => `Sunny revision, ${name}?` },
  { when: (date) => month(date) === 8, line: (name) => `New school year, ${name}` },
  { when: (date) => month(date) === 9 && date.getDate() === 31, line: (name) => `Happy Halloween, ${name}` },
];

/** Every line that suits `date`. */
export function greetingsFor(date = new Date()) {
  return [...ANYTIME, ...TIMED.filter((entry) => entry.when(date)).map((entry) => entry.line)];
}

let lastLine = '';

/**
 * A greeting for `name` at `date`, never the same as the one shown last time Home
 * opened in this tab (so going back to Home always says something new).
 */
export function pickGreeting(name, date = new Date(), random = Math.random) {
  const lines = greetingsFor(date).map((line) => line(name));
  const fresh = lines.filter((line) => line !== lastLine);
  lastLine = fresh[Math.floor(random() * fresh.length)] ?? lines[0];
  return lastLine;
}
