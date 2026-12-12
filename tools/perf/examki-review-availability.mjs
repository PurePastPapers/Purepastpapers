import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { evidenceHolds } from '../../js/data/ai-marking-evidence.js';
import { selectExamkiQuestion } from '../../js/examki/queue.js';
import { REVIEW_AVAILABILITY_BUCKETS, reviewAvailabilityBucket } from '../../js/examki/review-availability.js';

export function collectReviewAvailability(bundle, shards) {
  for (const [id, question] of bundle.questionsById) {
    if (question.source_type !== 'real_past_paper') continue;
    const selection = selectExamkiQuestion(id, bundle, { holds: evidenceHolds });
    shards[reviewAvailabilityBucket(id)].set(id, selection?.target.marks ?? null);
  }
}

export function writeReviewAvailability(out, shards, complete) {
  const directory = join(out, 'examki-review');
  mkdirSync(directory, { recursive: true });
  for (let bucket = 0; bucket < REVIEW_AVAILABILITY_BUCKETS; bucket++) {
    const marks = Object.fromEntries(shards[bucket]);
    writeFileSync(join(directory, `${bucket}.json`), JSON.stringify({ version: 1, complete, marks }));
  }
}
