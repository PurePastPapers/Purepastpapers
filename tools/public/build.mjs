// Deterministic public browse HTML, using the same merged registry/packs as the app.
// Run after content changes: node tools/public/build.mjs (or --check in CI).
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { getSubjects, getBundle, invalidateContent } from '../../js/data/content-repository.js';
import { PPP_PATH, PPP_VIEWBOX } from '../../js/core/brand-mark.js';
import { esc } from '../../js/core/dom.js';
import { catalogueLevel, familyName, subjectFamilies } from '../../js/engine/subject-catalogue.js';
const ROOT = new URL('../../', import.meta.url);
const ORIGIN = 'https://purepastpapers.com';
const check = process.argv.includes('--check');
// Read only the checked-in content; never include a browser's local content pack.
globalThis.fetch = async url => {
  if (url.protocol !== 'file:' || !url.pathname.startsWith(new URL('data/', ROOT).pathname)) throw new Error('Public build only reads repository data');
  return new Response(await readFile(url));
};
const subjects = await getSubjects();
const rows = [];
for (const subject of subjects) {
  const bundle = await getBundle(subject.subject_id);
  const questions = bundle.questions.filter(q => q.source_type === 'real_past_paper');
  const ids = new Set(questions.map(q => q.question_id));
  const indexed = bundle.papers.filter(p => p.paper_type === 'real_past_paper' && p.question_ids.some(id => ids.has(id)));
  rows.push({ subject, questions: questions.length, indexed: indexed.length, papers: bundle.papers.filter(p => p.paper_type !== 'ai_past_paper').length });
  invalidateContent();
}
const brand = `<span class="public-mark" aria-hidden="true"><svg viewBox="${PPP_VIEWBOX}"><path fill="currentColor" fill-rule="evenodd" d="${PPP_PATH}"/></svg></span>Pure Past Papers`;
const nav = `<header class="public-header"><a class="brand" href="/">${brand}</a><nav aria-label="Main navigation"><a href="/">Home</a><a href="/papers/">Past papers</a><a href="/#/practice">Practice</a><a href="/subjects/">Subjects</a><a href="/#/flashcards">Flashcards</a><a href="/#/hub">Data Hub</a><a href="/#/login">Log in</a><a href="/#/signup">Sign up</a></nav></header>`;
const footer = `<footer class="public-footer"><nav aria-label="Information"><a href="/privacy/">Privacy policy</a></nav><p>Pure Past Papers is an independent revision project, unaffiliated with AQA, Pearson Edexcel, OCR or WJEC Eduqas. Exam materials remain the copyright of their owners.</p></footer>`;
export function metadata(path, title, description, noindex = false) {
  return `<title>${esc(title)} · Pure Past Papers</title>
    <meta name="description" content="${esc(description)}" />
    ${noindex ? '<meta name="robots" content="noindex, nofollow" />' : `<link rel="canonical" href="${ORIGIN}${path}" />`}
    <meta property="og:type" content="website" /><meta property="og:site_name" content="Pure Past Papers" />
    <meta property="og:url" content="${ORIGIN}${path}" /><meta property="og:title" content="${esc(title)} · Pure Past Papers" />
    <meta property="og:description" content="${esc(description)}" /><meta property="og:image" content="${ORIGIN}/assets/brand/share-v1.png" />
    <meta property="og:image:width" content="1200" /><meta property="og:image:height" content="630" /><meta property="og:image:alt" content="Pure Past Papers — past papers and practice" />
    <meta name="twitter:card" content="summary_large_image" /><meta name="twitter:title" content="${esc(title)} · Pure Past Papers" /><meta name="twitter:description" content="${esc(description)}" /><meta name="twitter:image" content="${ORIGIN}/assets/brand/share-v1.png" />
    <meta name="theme-color" content="#fffdf8" /><link rel="manifest" href="/manifest.webmanifest" />
    <link rel="icon" href="/favicon.ico?v=ppp-2" type="image/x-icon" sizes="16x16 32x32 48x48" />
    <link rel="apple-touch-icon" href="/assets/brand/apple-touch-v1.png" sizes="180x180" />`;
}
function page(path, title, description, body, noindex = false) {
  return `<!doctype html>\n<html lang="en-GB"><head><meta charset="utf-8" /><meta name="viewport" content="width=device-width, initial-scale=1" />
    ${metadata(path, title, description, noindex)}
    <link rel="stylesheet" href="/css/base.css" /><link rel="stylesheet" href="/css/public-pages.css?v=public-1" /></head>
<body><a class="skip-link" href="#content">Skip to content</a>${nav}<main id="content" class="public-content">${body}</main>${footer}</body></html>\n`;
}
function specCoverage({ subject, questions, indexed, papers }) {
  const query = encodeURIComponent(subject.subject_id);
  const availability = subject.has_written_exam === false ? 'No written exam question bank'
    : questions ? `${questions.toLocaleString('en-GB')} question units from ${indexed} indexed papers and official samples`
    : 'Question bank in preparation';
  const actions = questions
    ? `<a href="/#/papers?subject=${query}">Browse papers</a><a href="/#/practice?subject=${query}">Practise questions</a>`
    : '';
  return `<p>${esc(subject.spec_notes || '')}</p><p><strong>${availability}</strong></p><p class="public-muted">${papers} catalogue entries. Catalogue entries can include resources or papers awaiting extraction.</p><div class="public-actions"><a href="/#/subject/${query}">Subject details</a>${actions}</div>`;
}

function catalogue() {
  const coverage = new Map(rows.map(row => [row.subject.subject_id, row]));
  const specLabel = subject => esc(`${subject.board} · ${subject.spec_code}`);
  return ['GCSE', 'International GCSE', 'A-Level', 'Level 3'].map(level => {
    const families = subjectFamilies(subjects.filter(subject => catalogueLevel(subject) === level));
    const cards = [...families.values()].map(members => {
      const name = familyName(members[0]);
      const specs = members.length === 1
        ? `<p class="public-eyebrow">${specLabel(members[0])}</p>${specCoverage(coverage.get(members[0].subject_id))}`
        : members.map(subject => `<details><summary>${specLabel(subject)}</summary>${subject.subject === name ? '' : `<p>${esc(subject.subject)}</p>`}${specCoverage(coverage.get(subject.subject_id))}</details>`).join('');
      return `<article class="public-card"><h3>${esc(name)}</h3>${specs}</article>`;
    });
    return `<section><h2>${level}</h2><div class="public-grid">
${cards.join('\n')}
</div></section>`;
  }).join('');
}
const homeBody = `<p class="public-eyebrow">GCSE · A-Level · Level 3</p><h1>Past papers. Your topics. Your pace.</h1><p class="public-lead">Browse official exam materials, practise questions by specification point and mark your work with the scheme. Start as a guest; an account lets you save progress across your devices.</p><div class="public-actions"><a href="/papers/">Browse past papers</a><a href="/subjects/">Explore subjects</a><a href="/#/practice">Open practice</a></div><section><h2>Choose how you revise</h2><div class="public-grid"><article class="public-card"><h3>Official papers</h3><p>Find papers for your exam board and specification, with mark schemes where available. Check each subject’s coverage before you start.</p></article><article class="public-card"><h3>Questions by topic</h3><p>Select the specification points you have learned, then practise individual questions or build a test.</p></article><article class="public-card"><h3>Track your progress</h3><p>Sign in to save marks, review mistakes and use your Data Hub. Interactive practice needs JavaScript.</p></article></div></section><section><h2>Find your subject</h2><p>Browse GCSE, A-Level and Level 3 subjects with clear availability. A listed specification does not always have an extracted question bank.</p><a href="/subjects/">View subjects and availability</a></section>`;
const outputs = new Map();
const index = await readFile(new URL('index.html', ROOT), 'utf8');
const fallback = `<div id="app">\n      <!-- PUBLIC-FALLBACK:START -->\n      ${nav}<main id="content" class="public-content">${homeBody}</main>${footer}\n      <!-- PUBLIC-FALLBACK:END -->\n    </div>`;
let nextIndex = index.replace(/    <title>[\s\S]*?<meta name="color-scheme"/, `    ${metadata('/', 'Past papers and practice', 'Official exam materials and topic-based practice for GCSE, A-Level and Level 3. Browse subjects and question-bank availability.')}\n    <meta name="color-scheme"`);
// Legacy inline favicon is replaced by the approved versioned icon.
nextIndex = nextIndex.replace(/    <link rel="icon" href="data:image[^\n]+\n/, '');
nextIndex = nextIndex.replace(/    <div id="app">[\s\S]*?\n    <noscript>/, `    ${fallback}\n    <noscript>`).replace('This site needs JavaScript to run.', 'Interactive practice and accounts need JavaScript. You can browse subjects and paper availability using the links above.');
if (!nextIndex.includes('/css/public-pages.css')) nextIndex = nextIndex.replace('    <link rel="stylesheet" href="css/public.css?v=public-1" />','    <link rel="stylesheet" href="css/public.css?v=public-1" />\n    <link rel="stylesheet" href="/css/public-pages.css?v=public-1" />');
outputs.set('index.html', nextIndex);
outputs.set('papers/index.html', page('/papers/', 'Browse past papers', 'Browse official paper coverage by subject and exam board for GCSE, International GCSE, A-Level and Level 3.', `<h1>Past papers</h1><p class="public-lead">Choose your specification to open available papers and mark schemes. Coverage varies by subject.</p><p>Counts below come from the same published content as the app. “Catalogue entries” includes unextracted entries; question units can be grouped parts. Indexed papers include official specimens where available.</p>${catalogue()}`));
outputs.set('subjects/index.html', page('/subjects/', 'Subjects and exam boards', 'Find GCSE, International GCSE, A-Level and Level 3 specifications and see which have practice questions available.', `<h1>Subjects and exam boards</h1><p class="public-lead">Choose a subject and specification to see whether a question bank is available.</p><p>For school option choices or set texts, check the qualification details before practising.</p>${catalogue()}`));
outputs.set('404.html', page('/404.html', 'Page not found', 'This page could not be found. Return to Pure Past Papers or browse subjects.', `<p class="public-eyebrow">404</p><h1>That page could not be found</h1><p>The address may be mistyped or the page may have moved.</p><div class="public-actions"><a href="/">Home</a><a href="/papers/">Past papers</a><a href="/#/practice">Practice</a></div>`, true));
outputs.set('robots.txt', 'User-agent: *\nAllow: /\nDisallow: /study-summary/\nDisallow: /auth-callback\nSitemap: https://purepastpapers.com/sitemap.xml\n');
outputs.set('sitemap.xml', `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${['/','/papers/','/subjects/','/privacy/'].map(p=>`  <url><loc>${ORIGIN}${p}</loc></url>`).join('\n')}\n</urlset>\n`);
let stale = false;
for (const [path, contents] of outputs) {
  const url = new URL(path, ROOT);
  if (check) {
    if (await readFile(url, 'utf8').catch(()=>null) !== contents) { console.error(`Stale public output: ${path}`); stale = true; }
  } else { await mkdir(new URL('.', url), {recursive:true}); await writeFile(url, contents); }
}
if (stale) process.exitCode = 1;
console.log(`${check ? 'Checked' : 'Built'} public pages for ${rows.length} subjects; ${rows.filter(r=>r.questions).length} have question banks.`);
