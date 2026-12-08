// Paper answers: photos or a PDF of an answer written on paper.
//
// The browser turns each file into JPEG pages (long side at most 1600 px, about 250 KB)
// before anything is uploaded, so a phone photo or a scanned PDF costs the same small
// amount of storage. Signed-in pupils' pages go to the private `paper-answers` bucket
// and public.paper_answers lists which pages belong to which answer (migration
// 20261204170000_paper_answers.sql). Guests and the demo account keep pages in this
// tab only.
import { getClient } from './adapters/supabase-adapter.js';
import { cloudAccountId } from './api.js';

export const MAX_PAGES = 6;
// A whole-paper script (js/ui/paper-script.js): one record per sitting, pages tagged with questions.
export const MAX_SCRIPT_PAGES = 40;
export const SCRIPT_DAYS = 90;
const BUCKET = 'paper-answers';
const LONG_SIDE = 1600;
const PAGE_BYTES = 450_000;
// The compatibility build supports Chrome versions without newer typed-array methods.
const PDF_BUILD = '6.5.438.legacy';

export const practiceKey = (responseId, partId) => `practice|${responseId}|${partId}`;
export const homeworkKey = (homeworkId, questionId) => `homework|${homeworkId}|${questionId}`;
export const scriptKey = (sessionId) => `script|${sessionId}|paper`;
export const scriptSessionId = (key) => String(key || '').split('|')[1] || '';

/** The pages of a script that hold a question part. */
export const scriptPagesFor = (record, questionId) => (record?.pages || [])
  .map((page, index) => ({ ...page, number: index + 1 }))
  .filter((page) => (page.q || []).includes(questionId));

/** When a script's pages are removed: 90 days after it was last changed. */
export const scriptExpiry = (record) => {
  const from = Date.parse(record?.updatedAt || '');
  return Number.isFinite(from) ? new Date(from + SCRIPT_DAYS * 86_400_000) : null;
};

// Guest/demo pages, and object URLs for downloaded cloud pages.
const localRecords = new Map();
const urlCache = new Map();

const isPdf = (file) => file.type === 'application/pdf' || /\.pdf$/i.test(file.name || '');
const isImage = (file) => /^image\//.test(file.type) || /\.(jpe?g|png|webp|heic|heif|gif)$/i.test(file.name || '');

function canvasToJpeg(canvas, maxBytes = PAGE_BYTES) {
  const attempt = (quality) => new Promise((resolve) => canvas.toBlob(resolve, 'image/jpeg', quality));
  return (async () => {
    for (const quality of [0.78, 0.68, 0.58, 0.48, 0.38]) {
      const blob = await attempt(quality);
      if (blob && blob.size <= maxBytes) return blob;
    }
    throw new Error('This page is too detailed to upload. Try a clearer, closer photo.');
  })();
}

function pageCanvas(width, height) {
  const scale = Math.min(1, LONG_SIDE / Math.max(width, height));
  const canvas = document.createElement('canvas');
  canvas.width = Math.max(1, Math.round(width * scale));
  canvas.height = Math.max(1, Math.round(height * scale));
  const context = canvas.getContext('2d');
  context.fillStyle = '#fff';
  context.fillRect(0, 0, canvas.width, canvas.height);
  return { canvas, context, scale };
}

async function imagePage(file) {
  let bitmap;
  try {
    bitmap = await createImageBitmap(file, { imageOrientation: 'from-image' });
  } catch {
    throw new Error(`${file.name || 'This photo'} could not be opened. Use a JPEG or PNG photo, or a PDF.`);
  }
  const { canvas, context } = pageCanvas(bitmap.width, bitmap.height);
  context.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  bitmap.close?.();
  const blob = await canvasToJpeg(canvas);
  const page = { blob, width: canvas.width, height: canvas.height };
  canvas.width = canvas.height = 1;
  return page;
}

let pdfjs;
async function loadPdfJs() {
  if (!pdfjs) {
    pdfjs = import(`../vendor/pdfjs/pdf-${PDF_BUILD}.min.mjs`).then((module) => {
      module.GlobalWorkerOptions.workerSrc = new URL(`../vendor/pdfjs/pdf-${PDF_BUILD}.worker.min.mjs`, import.meta.url).href;
      return module;
    });
    pdfjs.catch(() => { pdfjs = null; });
  }
  return pdfjs;
}

async function pdfPages(file, room, tooMany, max = MAX_PAGES) {
  const lib = await loadPdfJs();
  const task = lib.getDocument({ data: new Uint8Array(await file.arrayBuffer()), isEvalSupported: false });
  let pdf;
  try {
    pdf = await task.promise;
  } catch {
    throw new Error(`${file.name || 'This PDF'} could not be opened. If it has a password, remove it and try again.`);
  }
  try {
    if (pdf.numPages > room) throw room === max
      ? new Error(`That PDF has ${pdf.numPages} pages. You can attach up to ${max} pages for ${max === MAX_PAGES ? 'one answer' : 'one paper'}.`) : tooMany();
    const pages = [];
    for (let number = 1; number <= pdf.numPages; number += 1) {
      const page = await pdf.getPage(number);
      const base = page.getViewport({ scale: 1 });
      const scale = Math.min(3, LONG_SIDE / Math.max(base.width, base.height));
      const viewport = page.getViewport({ scale });
      const { canvas, context } = pageCanvas(viewport.width, viewport.height);
      await page.render({ canvasContext: context, viewport, background: '#ffffff' }).promise;
      pages.push({ blob: await canvasToJpeg(canvas), width: canvas.width, height: canvas.height });
      canvas.width = canvas.height = 1;
      page.cleanup();
    }
    return pages;
  } finally {
    void Promise.resolve().then(() => task.destroy()).catch(() => {});
  }
}

/** Turn chosen files into JPEG pages ready to upload. `room` is how many pages may still be added. */
export async function filesToPages(files, room = MAX_PAGES, max = MAX_PAGES) {
  const list = [...files];
  if (!list.length) return [];
  const pages = [];
  const what = max === MAX_PAGES ? 'one answer' : 'one paper';
  const tooMany = () => new Error(room < max
    ? `You can attach up to ${max} pages for ${what}. There is room for ${room} more.`
    : `You can attach up to ${max} pages for ${what}.`);
  for (const file of list) {
    if (isPdf(file)) pages.push(...await pdfPages(file, room - pages.length, tooMany, max));
    else if (isImage(file)) {
      if (pages.length >= room) throw tooMany();
      pages.push(await imagePage(file));
    } else throw new Error(`${file.name || 'That file'} is not a PDF or a photo.`);
  }
  return pages;
}

const cloud = () => cloudAccountId();
const newName = () => (crypto.randomUUID ? crypto.randomUUID() : `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 12)}`);

/** The pages saved for one answer: { pages: [{ path, width, height }], revision } or null. */
export async function loadPaperAnswer(key) {
  const owner = cloud();
  if (!owner) return localRecords.get(key) || null;
  const client = await getClient();
  const { data, error } = await client.from('paper_answers').select('pages, revision, updated_at').eq('user_id', owner).eq('answer_key', key).maybeSingle();
  if (error) throw new Error('Could not load your paper answer. Check your connection and try again.');
  return data ? { pages: data.pages, revision: data.revision, updatedAt: data.updated_at } : null;
}

/** Many answers at once (keys of one card). Returns a Map key → record. */
export async function loadPaperAnswers(keys) {
  const owner = cloud();
  const wanted = [...new Set(keys)];
  if (!wanted.length) return new Map();
  if (!owner) return new Map(wanted.filter((key) => localRecords.has(key)).map((key) => [key, localRecords.get(key)]));
  const client = await getClient();
  const { data, error } = await client.from('paper_answers').select('answer_key, pages, revision, updated_at').eq('user_id', owner).in('answer_key', wanted);
  if (error) throw new Error('Could not load your paper answers.');
  return new Map((data || []).map((row) => [row.answer_key, { pages: row.pages, revision: row.revision, updatedAt: row.updated_at }]));
}

/**
 * Save the page list of an answer. `pages` mixes pages already saved ({ path, ... }) and
 * new pages from filesToPages ({ blob, ... }). Pages left out are deleted. An empty list
 * removes the paper answer. Returns the saved record (or null when removed).
 */
export async function savePaperAnswer(key, pages, previous = null) {
  const max = key.startsWith('script|') ? MAX_SCRIPT_PAGES : MAX_PAGES;
  if (pages.length > max) throw new Error(`You can attach up to ${max} pages for ${max === MAX_PAGES ? 'one answer' : 'one paper'}.`);
  const tagsOf = (page) => (Array.isArray(page.q) && key.startsWith('script|') ? { q: page.q.slice(0, 60) } : {});
  const owner = cloud();
  if (!owner) {
    const kept = pages.map((page) => page.blob ? { path: `local/${newName()}`, width: page.width, height: page.height, url: URL.createObjectURL(page.blob), ...tagsOf(page) } : { ...page, ...tagsOf(page) });
    for (const page of previous?.pages || []) if (!kept.some((item) => item.path === page.path) && page.url) URL.revokeObjectURL(page.url);
    const record = kept.length ? { pages: kept, revision: (previous?.revision || 0) + 1, updatedAt: new Date().toISOString() } : null;
    if (record) localRecords.set(key, record); else localRecords.delete(key);
    return record;
  }
  const client = await getClient();
  const uploaded = [];
  try {
    const list = [];
    for (const page of pages) {
      if (!page.blob) { list.push({ path: page.path, width: page.width, height: page.height, ...tagsOf(page) }); continue; }
      const path = `${owner}/${newName()}.jpg`;
      const { error } = await client.storage.from(BUCKET).upload(path, page.blob, { contentType: 'image/jpeg', upsert: false, cacheControl: '31536000' });
      if (error) throw new Error(/limit|quota|exceed/i.test(error.message || '') ? 'Your account has reached its limit for paper answer pages.' : 'Could not upload a page. Check your connection and try again.');
      uploaded.push(path);
      urlCache.set(path, Promise.resolve(URL.createObjectURL(page.blob)));
      list.push({ path, width: page.width, height: page.height, ...tagsOf(page) });
    }
    if (cloud() !== owner) throw new Error('Your account changed. Nothing was saved.');
    const { data, error } = await client.rpc('save_paper_answer', { p_key: key, p_pages: list });
    if (error) throw new Error(error.code === '55000' ? 'This answer is locked, so its pages can no longer change.' : error.message || 'Could not save your paper answer.');
    const removed = (previous?.pages || []).map((page) => page.path).filter((path) => !list.some((page) => page.path === path));
    if (removed.length) void client.storage.from(BUCKET).remove(removed).catch(() => {});
    return data ? { pages: data.pages, revision: data.revision, updatedAt: data.updated_at } : null;
  } catch (error) {
    if (uploaded.length) void client.storage.from(BUCKET).remove(uploaded).catch(() => {});
    throw error;
  }
}

/**
 * Every script of the signed-in pupil: Map session id → record. Scripts past their 90 days
 * are deleted here (pages and record) and left out.
 */
export async function loadScripts() {
  const owner = cloud();
  if (!owner) return new Map([...localRecords].filter(([key]) => key.startsWith('script|')).map(([key, record]) => [scriptSessionId(key), record]));
  const client = await getClient();
  const { data, error } = await client.from('paper_answers').select('answer_key, pages, revision, updated_at').eq('user_id', owner).like('answer_key', 'script|%');
  if (error) throw new Error('Could not load your scripts.');
  const scripts = new Map();
  for (const row of data || []) {
    const record = { pages: row.pages, revision: row.revision, updatedAt: row.updated_at };
    if (scriptExpiry(record) < new Date()) { void savePaperAnswer(row.answer_key, [], record).catch(() => {}); continue; }
    scripts.set(scriptSessionId(row.answer_key), record);
  }
  return scripts;
}

/** An object URL for one page image (downloaded once per tab). */
export function pageUrl(page) {
  if (page.url) return Promise.resolve(page.url);
  if (!urlCache.has(page.path)) {
    const request = (async () => {
      const client = await getClient();
      const { data, error } = await client.storage.from(BUCKET).download(page.path);
      if (error || !data) throw new Error('Could not load this page.');
      return URL.createObjectURL(data);
    })();
    request.catch(() => urlCache.delete(page.path));
    urlCache.set(page.path, request);
  }
  return urlCache.get(page.path);
}

/** Teacher view: [{ student_id, question_id, pages, revision }] for a homework. */
export async function teacherPaperAnswers(homeworkId, studentId = null) {
  if (!cloud()) return [];
  const client = await getClient();
  const { data, error } = await client.rpc('teacher_paper_answers', { p_homework_id: homeworkId, p_student_id: studentId });
  if (error) throw new Error('Could not load paper answers.');
  return Array.isArray(data) ? data : [];
}

async function loadImage(url) {
  const image = new Image();
  image.decoding = 'async';
  image.src = url;
  await image.decode();
  return image;
}

/**
 * Put every page of an answer into one JPEG for AI marking (the marking service takes one
 * image of at most 4 MP, 4096 px a side and 1 MB). One column for up to two pages, two
 * columns after that.
 */
export async function paperMarkingImage(record, { maxPixels = 4_000_000, maxBytes = 1_000_000 } = {}) {
  const pages = record?.pages || [];
  if (!pages.length) throw new Error('No paper answer pages were found.');
  const images = await Promise.all(pages.map(async (page) => loadImage(await pageUrl(page))));
  const columns = images.length > 2 ? 2 : 1;
  const cellWidth = Math.max(...images.map((image) => image.naturalWidth));
  const rows = [];
  for (let index = 0; index < images.length; index += columns) rows.push(images.slice(index, index + columns));
  const gap = 24;
  const rowHeights = rows.map((row) => Math.max(...row.map((image) => image.naturalHeight * cellWidth / image.naturalWidth)));
  const logicalWidth = columns * cellWidth + (columns - 1) * gap;
  const logicalHeight = rowHeights.reduce((sum, height) => sum + height, 0) + (rows.length - 1) * gap;
  const scale = Math.min(1, Math.sqrt(maxPixels / (logicalWidth * logicalHeight)), 4096 / logicalWidth, 4096 / logicalHeight);
  const canvas = document.createElement('canvas');
  canvas.width = Math.floor(logicalWidth * scale);
  canvas.height = Math.floor(logicalHeight * scale);
  const context = canvas.getContext('2d');
  context.fillStyle = '#fff';
  context.fillRect(0, 0, canvas.width, canvas.height);
  let y = 0;
  rows.forEach((row, rowIndex) => {
    row.forEach((image, column) => {
      const width = cellWidth * scale;
      const height = image.naturalHeight * cellWidth / image.naturalWidth * scale;
      context.drawImage(image, column * (cellWidth + gap) * scale, y, width, height);
    });
    y += (rowHeights[rowIndex] + gap) * scale;
  });
  let result = null;
  for (const quality of [0.82, 0.7, 0.58, 0.46, 0.34]) {
    const dataUrl = canvas.toDataURL('image/jpeg', quality);
    const encoded = dataUrl.length - dataUrl.indexOf(',') - 1;
    const padding = dataUrl.endsWith('==') ? 2 : dataUrl.endsWith('=') ? 1 : 0;
    if (dataUrl.startsWith('data:image/jpeg;base64,') && encoded * 0.75 - padding <= maxBytes) {
      result = { dataUrl, width: canvas.width, height: canvas.height, format: 'image/jpeg' };
      break;
    }
  }
  canvas.width = canvas.height = 1;
  if (!result) throw new Error('These pages are too large to send for marking. Try fewer pages.');
  return result;
}
