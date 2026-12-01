// Activity and deadline are separate facts: overdue work can still be in progress.
export function homeworkStatus(row, now = Date.now()) {
  if (row.empty) return 'No matching questions';
  const deadline = Date.parse(row.due_at);
  if (row.submitted_at) {
    return Date.parse(row.submitted_at) > deadline ? 'Submitted late' : 'Submitted';
  }
  const activity = row.started_at ? 'In progress' : 'Not started';
  return now > deadline ? activity + ' · Overdue' : activity;
}

export function homeworkElapsedSeconds(row) {
  if (!row.submitted_at || !row.started_at) return null;
  const duration = Date.parse(row.submitted_at) - Date.parse(row.started_at);
  return Number.isFinite(duration) ? Math.max(0, Math.floor(duration / 1000)) : null;
}
