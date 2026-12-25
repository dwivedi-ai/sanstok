# The frontend

React, TypeScript and Vite, plain CSS, CodeMirror 6 for the writing desk. Nothing is loaded from the web, there is no login and no counting of visits.

```
npm ci
npm run build      # writes ../src/sanstok/site, which `uv run sanstok serve` hands out at http://127.0.0.1:8108
```

For working on it: `uv run sanstok serve --frontend http://localhost:5173` in one window, `npm run dev` in another. `SANSTOK_ADDRESS=http://127.0.0.1:8120 npm run dev` uses a program on another port. `npm run check` looks at the types, `npm test` runs the tests, `npm run build && npm run flows` walks through the built program as a person would (each flow with a program and a throwaway folder of its own, never yours), `npm run types` writes `src/api/schema.d.ts` again after `openapi.json` has changed.

## Where things are

| Folder | What |
|---|---|
| `src/api` | `client.ts`: `api.get("/words/{entry_id}", {path: {entry_id}})`, fully typed; throws `Problem` with a text for the person. `useGet.ts`: loads and keeps answers; `forget("/pieces")` after a change. `shapes.ts`: names of the shapes |
| `src/text` | `language.tsx`: `useSay()`, `fill`, `count`, `useDate`. `points.ts`: places in a text (the program counts code points, the browser UTF-16 units). `iast.ts`: Devanagari in Latin letters |
| `src/parts` | Everything used on more than one page: `Button`, `Choice` (switch, choice, chip), `Copy`, `Dialog`, `Field`, `Guarded` (a fault in one page leaves the rest standing), `Icon`, `Menu`, `Ornament`, `Panel`, `RichText`, `Rows`, `Sanskrit`, `States`, `Toast`, `roving` |
| `src/shell` | The frame: sidebar, phone tabs, `Page` with its header, whether the program answers |
| `src/word` | The one word panel that opens from any Sanskrit word |
| `src/pages/<section>` | One folder for each section, with its own routes. `index.tsx` is loaded when the section is first opened |
| `src/styles` | `tokens.css`: the colours, type and sizes of the design, by day and by night. `base.css`: the classes `card`, `columns`, `stack`, `display`, `heading` |
| `flows` | Walks through the program in a real browser, one file for each section |

## Rules

**Language.** Every text the person reads is `{hi, en}`, written beside the place that uses it, and shown with `say(...)`. Hindi is written as Hindi, not translated word by word: simple everyday words, the polite form (चुनें, लिखें), short. The person may know no Sanskrit and no grammar terms. Never show `slp1`.

**Sanskrit** always goes through `Sanskrit`, `SanskritWord`, `Line` or `RichText`: they set `lang="sa"`, the font, IAST when it is switched on, and open the word panel. In texts of the program bold means Sanskrit, and nothing else. Sanskrit that stands alone is set in Shobhika; within a sentence of Hindi or English it has the class `within` and takes the letters, size and weight of that sentence, so that no line mixes two sizes.

**Honesty.** No marks means "no mistake found", never "correct". `reviewed: false` shows "not yet reviewed" (`जाँचा नहीं गया`); `hindi_missing` shows a small note. Failed saving is said plainly and keeps the text on the screen.

**Looks.** The design is the vanGogh file "S1". Only names from `tokens.css`, never raw colours; sizes in `rem`, so that the text size setting works; CSS modules beside each component. The narrow layout is `@media (max-width: 899px)` and `usePhone()`. Between the two sizes of the design (412 and 1440) everything has to flow: nothing may stick out sideways at any width from 320 px, nor at 200 % text size.

**Keyboard and screen readers.** Real buttons, links, labels and headings. One tab stop for a row of words or a table (`moveAlong`, `moveInTable`, `data-stop`). Escape closes and gives the focus back. Results are read out politely (`useTell().announce`). Touch targets are at least 44 px.

**Loading.** `<Await of={useGet(...)}>` shows loading, trouble and the answer. Drop answers that come too late. Buttons that send something are `busy` meanwhile.

## Looking at a page

With both servers running, `node tools/shot.mjs /learn /some/folder desktop phone light dark en hi latin full` takes pictures at the sizes of the design and prints errors and anything that sticks out. For clicking through a page, `tools/browser.mjs` gives `open`, `settle`, `overflow` and `quit` for scripts with Playwright and the installed Chrome.
