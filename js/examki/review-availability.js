export const REVIEW_AVAILABILITY_BUCKETS = 32;

// Use the same small shard in the publisher and in the review service.
export function reviewAvailabilityBucket(questionId) {
  let hash = 0;
  for (let index = 0; index < questionId.length; index++) {
    hash = Math.imul(hash, 31) + questionId.charCodeAt(index);
  }
  return (hash >>> 0) % REVIEW_AVAILABILITY_BUCKETS;
}
