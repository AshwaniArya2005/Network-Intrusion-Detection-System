// A probability as a percentage with enough digits to tell 99.991% from 99.995%: one decimal below 99%, three from 99% up.
// (Rounding 0.99991 to "100.0%" next to a 99.995% rejection threshold made rejected flows look certain.)
export function formatProbability(p) {
  if (p === null || p === undefined || Number.isNaN(p)) return "-";
  return p >= 0.99 ? `${(p * 100).toFixed(3)}%` : `${(p * 100).toFixed(1)}%`;
}
