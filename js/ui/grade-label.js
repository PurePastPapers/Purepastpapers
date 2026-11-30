export function hasBoardGrade(record) {
  return Boolean(record?.grade) && ['board', 'board_notional'].includes(record.grade_basis);
}

// History labels use evidence saved with the attempt, never today's paper table.
export function gradeLabel(record) {
  if (!record?.grade) return 'Raw marks';
  return ({
    board: 'Board-published component grade',
    board_notional: 'Board-published notional component grade',
    legacy_percentage: 'Grade from legacy percentage boundaries',
    indicative: 'Indicative grade',
  })[record.grade_basis] || 'Previously saved grade (unverified basis)';
}
