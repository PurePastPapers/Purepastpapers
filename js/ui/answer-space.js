// Base the workspace on the scored part's tariff, not the size of its image or viewport height.
export function answerSpace(marks) {
  if (Number.isFinite(marks) && marks >= 1 && marks <= 2) return 'short';
  return Number.isFinite(marks) && marks > 6 ? 'extended' : 'standard';
}

// Logical units on the editor's 1000-unit sheet, not CSS pixels.
export const initialInkHeight = space => ({ short: 460, standard: 580, extended: 760 })[space];
