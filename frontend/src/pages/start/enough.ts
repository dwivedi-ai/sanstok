export type Results = Record<string, boolean>;
/** The sentences grow harder. After three misses in a row, or four of the first six, more questions would only discourage. */
export function enough(answers: readonly (boolean | undefined)[]): boolean {
  const given = answers.filter(a => a !== undefined);
  const lastThree = given.slice(-3);
  if (lastThree.length === 3 && lastThree.every(a => !a)) return true;
  return given.slice(0, 6).filter(a => !a).length >= 4;
}
