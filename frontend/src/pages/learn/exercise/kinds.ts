/** The kinds of exercise: the name on the label, and the one thing to do. */
import type { Bi, ExerciseCard } from "@/api/shapes";

type Kind = ExerciseCard["kind"];
const LETTERS: Bi = { hi: "देवनागरी या रोमन अक्षरों में लिखें।", en: "Write in Devanagari or Latin letters." };
export const KINDS: Record<Kind, { name: Bi; todo: Bi }> = {
  choose: { name: { hi: "चुनें", en: "Choose" }, todo: { hi: "एक उत्तर चुनें।", en: "Select one answer." } },
  match: { name: { hi: "जोड़ी बनाएँ", en: "Match" }, todo: { hi: "बाएँ से एक चुनें, फिर दाएँ से उसका जोड़ा।", en: "Pick one on the left, then its partner." } },
  order: { name: { hi: "क्रम लगाएँ", en: "Put in order" }, todo: { hi: "शब्दों को क्रम से चुनें।", en: "Pick the words in order." } },
  type_form: { name: { hi: "रूप लिखें", en: "Type the form" }, todo: LETTERS },
  fill: { name: { hi: "खाली जगह भरें", en: "Fill the gap" }, todo: { hi: "केवल छूटा शब्द लिखें, देवनागरी या रोमन अक्षरों में।", en: "Write only what is missing, in Devanagari or Latin letters." } },
  to_sanskrit: { name: { hi: "संस्कृत में", en: "Into Sanskrit" }, todo: LETTERS },
  from_sanskrit: { name: { hi: "अनुवाद", en: "Translate" }, todo: { hi: "हिन्दी या अंग्रेज़ी में उत्तर दें।", en: "Answer in Hindi or English." } },
  fix: { name: { hi: "गलती सुधारें", en: "Find the error" }, todo: { hi: "नीचे वाक्य को सही करें।", en: "Put the sentence below right." } },
  letter: { name: { hi: "अक्षर", en: "Letters" }, todo: { hi: "छूटा अक्षर या पूरा शब्द लिखें।", en: "Write the missing letter or the whole word." } },
  free_write: { name: { hi: "स्वतंत्र लेखन", en: "Free writing" }, todo: LETTERS },
};
