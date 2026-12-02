// Turns homework results into a spreadsheet for a school mark book. Pure: no DOM, no network.
// A table is { name, headers: string[], rows: (string|number|null)[][] }. Numbers stay numbers
// so Excel and Google Sheets can add them up; a pupil who has not handed in gets an empty cell.
import { homeworkElapsedSeconds, homeworkStatus } from './homework-status.js';

const list = (value) => (Array.isArray(value) ? value : []);
const partsOf = (snapshot) => list(snapshot?.groups).flatMap((group) => list(group.parts));
const dateOnly = (iso) => (iso ? new Date(iso).toISOString().slice(0, 10) : '');
const pct = (mark, max) => (max > 0 ? Math.round((mark / max) * 1000) / 10 : null);
// Unmarked answers (mark null: teacher or AI marking still to do) leave the cell blank and stay out of totals.
const marked = (answers) => answers.filter((a) => a.mark != null && Number.isFinite(Number(a.mark)));
const byName = (names) => (a, b) => (names.get(a.student_id) || '').localeCompare(names.get(b.student_id) || '');

/** Who gave the marks in a submitted row (rows come from withTeacherMarks). */
export function markedBy(answers) {
  if (marked(answers).length < answers.length) return 'Waiting for marking';
  const teacher = answers.filter((a) => a.source === 'teacher_marked').length;
  if (!teacher) return 'Self-marked';
  return teacher === answers.length ? 'Teacher' : 'Teacher and self';
}

/** One homework: a row per pupil, a column per question, then totals. */
export function homeworkTable(result, names, { now = Date.now() } = {}) {
  const rowsIn = list(result.students || result.recipients);
  // Personalised homework gives each pupil different questions, so it has totals only.
  const personalised = Boolean(result.recipients) || !result.snapshot;
  const parts = personalised ? [] : partsOf(result.snapshot);
  const headers = ['Pupil', 'Status', 'Handed in', 'Minutes taken',
    ...parts.map((part, i) => `Q${i + 1}${part.reference ? ` ${String(part.reference).split(" · ").pop()}` : ''} (/${part.maxMarks})`),
    'Total', 'Out of', 'Percentage', 'Marked by'];
  const rows = [...rowsIn].sort(byName(names)).map((row) => {
    const name = names.get(row.student_id) || 'Pupil';
    const status = homeworkStatus({ ...row, due_at: result.due_at }, now);
    if (!row.submitted_at) return [name, status, '', '', ...parts.map(() => null), null, null, null, ''];
    const answers = list(row.answers);
    const byId = new Map(answers.map((a) => [a.question_id, a]));
    const done = marked(answers);
    const total = done.reduce((sum, a) => sum + Number(a.mark), 0);
    const outOf = done.reduce((sum, a) => sum + (Number(a.max_marks) || 0), 0);
    const seconds = row.elapsed_seconds ?? homeworkElapsedSeconds(row);
    return [name, status, dateOnly(row.submitted_at), seconds == null ? '' : Math.round(seconds / 60),
      ...parts.map((part) => (byId.get(part.id)?.mark != null ? Number(byId.get(part.id).mark) : null)),
      total, outOf, pct(total, outOf), markedBy(answers)];
  });
  return { name: result.title || 'Homework', headers, rows };
}

/** Whole class: a row per pupil, a column per homework (marks or percentages), then an average. */
export function classMarkbook(homeworks, names, { as = 'marks' } = {}) {
  const ids = [...names.keys()].sort((a, b) => names.get(a).localeCompare(names.get(b)));
  const ordered = [...homeworks].sort((a, b) => Date.parse(a.due_at) - Date.parse(b.due_at));
  const headers = ['Pupil', ...ordered.map((h) => `${h.title} (${dateOnly(h.due_at)})${as === 'marks' && h.outOf ? ` /${h.outOf}` : ''}`), 'Average %'];
  const rows = ids.map((id) => {
    const cells = []; const percents = [];
    for (const h of ordered) {
      const row = list(h.result?.students || h.result?.recipients).find((r) => r.student_id === id);
      if (!row?.submitted_at) { cells.push(null); continue; }
      const done = marked(list(row.answers));
      if (!done.length) { cells.push(null); continue; }
      const mark = done.reduce((s, a) => s + Number(a.mark), 0);
      const max = done.reduce((s, a) => s + (Number(a.max_marks) || 0), 0);
      percents.push(pct(mark, max));
      cells.push(as === 'marks' ? mark : pct(mark, max));
    }
    const done = percents.filter((p) => p != null);
    return [names.get(id), ...cells, done.length ? Math.round((done.reduce((s, p) => s + p, 0) / done.length) * 10) / 10 : null];
  });
  return { name: 'Mark book', headers, rows };
}

/** Text a spreadsheet could run as a formula is prefixed with ' so it shows as plain text. */
export const safeText = (value) => (/^[=+\-@\t\r]/.test(value) ? `'${value}` : value);

export function toCsv(table) {
  const cell = (value) => {
    if (value == null) return '';
    if (typeof value === 'number') return String(value);
    const text = safeText(String(value));
    return /[",\r\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;
  };
  // The byte-order mark tells Excel the file is UTF-8, so names with accents open correctly.
  return '﻿' + [table.headers, ...table.rows].map((row) => row.map(cell).join(',')).join('\r\n') + '\r\n';
}

// ---- .xlsx: a minimal Office Open XML workbook in an uncompressed zip -------------------
const xml = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, '');
const colName = (i) => { let s = ''; for (i += 1; i > 0; i = Math.floor((i - 1) / 26)) s = String.fromCharCode(65 + ((i - 1) % 26)) + s; return s; };

function sheetXml(table) {
  const widths = table.headers.map((h, c) => Math.min(48, Math.max(8, ...[h, ...table.rows.map((r) => r[c])].map((v) => String(v ?? '').length + 2))));
  const row = (cells, r, style) => `<row r="${r}">${cells.map((v, c) => {
    const ref = `${colName(c)}${r}`;
    if (v == null || v === '') return '';
    if (typeof v === 'number' && Number.isFinite(v)) return `<c r="${ref}"${style}><v>${v}</v></c>`;
    return `<c r="${ref}" t="inlineStr"${style}><is><t xml:space="preserve">${xml(v)}</t></is></c>`;
  }).join('')}</row>`;
  return '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    + '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
    + '<sheetViews><sheetView workbookViewId="0"><pane xSplit="1" ySplit="1" topLeftCell="B2" activePane="bottomRight" state="frozen"/></sheetView></sheetViews>'
    + `<cols>${widths.map((w, i) => `<col min="${i + 1}" max="${i + 1}" width="${w}" customWidth="1"/>`).join('')}</cols>`
    + `<sheetData>${row(table.headers, 1, ' s="1"')}${table.rows.map((r, i) => row(r, i + 2, '')).join('')}</sheetData></worksheet>`;
}

const sheetTitle = (name) => (String(name).replace(/[\\/?*[\]:]/g, ' ').trim().slice(0, 31) || 'Sheet1');

export function xlsxFiles(table) {
  return {
    '[Content_Types].xml': '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>',
    '_rels/.rels': '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>',
    'xl/workbook.xml': `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="${xml(sheetTitle(table.name))}" sheetId="1" r:id="rId1"/></sheets></workbook>`,
    'xl/_rels/workbook.xml.rels': '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>',
    'xl/styles.xml': '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="2"><xf xfId="0"/><xf xfId="0" fontId="1" applyFont="1"/></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>',
    'xl/worksheets/sheet1.xml': sheetXml(table),
  };
}

const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
const crc32 = (bytes) => { let c = 0xFFFFFFFF; for (const b of bytes) c = CRC[(c ^ b) & 0xFF] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; };

/** A zip with every file stored uncompressed (method 0), which every spreadsheet app reads. */
export function storedZip(files) {
  const enc = new TextEncoder();
  const chunks = []; const central = []; let offset = 0;
  const u16 = (v) => [v & 0xFF, (v >>> 8) & 0xFF];
  const u32 = (v) => [v & 0xFF, (v >>> 8) & 0xFF, (v >>> 16) & 0xFF, (v >>> 24) & 0xFF];
  for (const [name, text] of Object.entries(files)) {
    const nameBytes = enc.encode(name); const data = enc.encode(text); const crc = crc32(data);
    const common = [...u16(20), ...u16(0x0800), ...u16(0), ...u16(0), ...u16(0x21), ...u32(crc), ...u32(data.length), ...u32(data.length), ...u16(nameBytes.length), ...u16(0)];
    const local = Uint8Array.from([...u32(0x04034b50), ...common]);
    chunks.push(local, nameBytes, data);
    central.push(Uint8Array.from([...u32(0x02014b50), ...u16(20), ...common, ...u16(0), ...u16(0), ...u16(0), ...u32(0), ...u32(offset)]), nameBytes);
    offset += local.length + nameBytes.length + data.length;
  }
  const centralSize = central.reduce((s, c) => s + c.length, 0);
  const count = Object.keys(files).length;
  const end = Uint8Array.from([...u32(0x06054b50), ...u16(0), ...u16(0), ...u16(count), ...u16(count), ...u32(centralSize), ...u32(offset), ...u16(0)]);
  const all = [...chunks, ...central, end];
  const out = new Uint8Array(all.reduce((s, c) => s + c.length, 0));
  let at = 0; for (const c of all) { out.set(c, at); at += c.length; }
  return out;
}

export const toXlsx = (table) => storedZip(xlsxFiles(table));

/** A file name a school laptop will accept. */
export const fileName = (title, ext) => `${String(title || 'results').replace(/[^\w\- ]+/g, '').trim().replace(/\s+/g, '-').slice(0, 60) || 'results'}.${ext}`;
