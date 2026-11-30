import { performance } from 'node:perf_hooks';
import { calibrationFixtures, resolveEvidence } from '../supabase/functions/ai-marking/evidence.ts';
import { askLuna } from '../supabase/functions/ai-marking/openai.ts';

const apiKey = process.env.PPP_AI_MARKING_OPENAI_API_KEY;
if (!process.argv.includes('--live') || !apiKey) {
  console.error('Use --live with an authorized PPP project credential in PPP_AI_MARKING_OPENAI_API_KEY. Only synthetic fixtures are sent.');
  process.exit(1);
}

const rows = [];
const record = async (caseId, expected, evidence, action, answer, image) => {
  const start = performance.now();
  const { result, usage } = await askLuna({
    apiKey, evidence, action, answer, image, transcriptionId: 'synthetic-calibration',
  });
  rows.push({
    qualification: evidence.qualification,
    case: caseId,
    action,
    expected,
    inputMode: image ? 'ink' : 'typed',
    status: result?.status || 'failed',
    mark: result?.status === 'marked' ? result.marks : null,
    elapsedMs: Math.round(performance.now() - start),
    ...usage,
  });
  return result;
};

const { chromium } = await import('playwright');
const browser = await chromium.launch(process.env.PPP_CHROMIUM_EXECUTABLE ? {
  executablePath: process.env.PPP_CHROMIUM_EXECUTABLE,
  args: ['--no-sandbox'],
} : {});
try {
  for (const fixture of calibrationFixtures) {
    const evidence = resolveEvidence(fixture.questionId, null);
    for (const example of fixture.cases) {
      if ('answer' in example) {
        await record(example.id, example.expectedMarks, evidence, 'score', example.answer);
      }
    }
  }

  const page = await browser.newPage();
  const diodeId = 'EDX_9PH0_2025_JUNE_01_Q11_U01';
  const evidence = resolveEvidence(diodeId, null);
  for (const example of calibrationFixtures.find(item => item.questionId === diodeId).cases) {
    const image = await page.evaluate((caseId) => {
      const canvas = document.createElement('canvas');
      canvas.width = 570;
      canvas.height = 310;
      const ctx = canvas.getContext('2d');
      ctx.fillStyle = '#fff';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.lineCap = 'round';
      ctx.strokeStyle = '#666';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(40, 220);
      ctx.lineTo(530, 220);
      ctx.moveTo(260, 270);
      ctx.lineTo(260, 32);
      ctx.stroke();
      ctx.fillStyle = '#111';
      ctx.font = 'italic 19px serif';
      ctx.fillText('Current', 179, 48);
      ctx.fillText('Potential difference', 355, 250);
      const turn = caseId === 'partial' ? 260 : 362;
      ctx.strokeStyle = '#111';
      ctx.lineWidth = 4;
      ctx.beginPath();
      if (caseId === 'incorrect') {
        ctx.moveTo(169, 283);
        ctx.lineTo(491, 60);
      } else {
        ctx.moveTo(54, 220);
        ctx.lineTo(turn, 220);
        ctx.bezierCurveTo(turn + 38, 220, turn + 40, 141, turn + 53, 67);
      }
      ctx.stroke();
      return canvas.toDataURL('image/jpeg', 0.9);
    }, example.id);
    const transcript = await record(example.id, null, evidence, 'transcribe', '', image);
    if (transcript?.status === 'transcribed' && !transcript.uncertainties.length) {
      await record(example.id, example.expectedMarks, evidence, 'score', transcript.transcript, image);
    } else {
      rows.push({
        qualification: evidence.qualification, case: example.id, action: 'score', inputMode: 'ink',
        expected: example.expectedMarks, status: 'abstained', mark: null, elapsedMs: 0, inputTokens: 0, outputTokens: 0,
      });
    }
  }
} finally {
  await browser.close();
}

const scores = rows.filter(row => row.action === 'score');
const inputTokens = rows.reduce((total, row) => total + row.inputTokens, 0);
const outputTokens = rows.reduce((total, row) => total + row.outputTokens, 0);
const medianDuration = (cases) => {
  const milliseconds = cases.map(row => row.elapsedMs).filter(ms => ms > 0).sort((a, b) => a - b);
  return milliseconds.length ? milliseconds[Math.floor(milliseconds.length / 2)] : null;
};
console.log(JSON.stringify({
  rows,
  medianTypedScoreMs: medianDuration(scores.filter(row => row.inputMode === 'typed')),
  medianInkTranscriptionMs: medianDuration(rows.filter(row => row.action === 'transcribe')),
  medianInkScoreMs: medianDuration(scores.filter(row => row.inputMode === 'ink')),
  exactMarks: scores.filter(row => row.status === 'marked' && row.mark === row.expected).length,
  scoreCases: scores.length,
  overAwards: scores.filter(row => row.status === 'marked' && row.mark > row.expected).length,
  abstentions: scores.filter(row => row.status === 'abstained').length,
  failures: rows.filter(row => row.status === 'failed').length,
  inputTokens,
  outputTokens,
  estimatedStandardUsd: (inputTokens * 0.1 + outputTokens * 0.5) / 1_000_000,
}, null, 2));
