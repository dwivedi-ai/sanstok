/** Counted as the program counts them: pieces between spaces that hold a letter. */
export const wordsIn = (text: string): number => text.split(/\s+/).filter(part => /\p{L}/u.test(part)).length;
