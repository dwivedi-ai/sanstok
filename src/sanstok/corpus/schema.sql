CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT) WITHOUT ROWID;

CREATE TABLE work(
  id INTEGER PRIMARY KEY, title TEXT UNIQUE, deva TEXT, genre TEXT, author TEXT, author_deva TEXT,
  tier INTEGER, period TEXT,
  classical INTEGER,                              -- literature or learning in classical Sanskrit: not Vedic, not technical
  lines INTEGER DEFAULT 0, verse_lines INTEGER DEFAULT 0, words INTEGER DEFAULT 0
);
CREATE TABLE chapter(id INTEGER PRIMARY KEY, work INTEGER, name TEXT);

-- One DCS text line. In prose usually a sentence, in verse usually half a stanza.
CREATE TABLE line(
  id INTEGER PRIMARY KEY, dcs_id INTEGER, chapter INTEGER, verse INTEGER, part INTEGER,
  is_verse INTEGER, flaws INTEGER, gold INTEGER DEFAULT 0, text TEXT
);

-- DCS dictionary words by DCS id. Homonyms are separate rows. `n` leaves out the test sentences, as all counts do.
CREATE TABLE lemma(
  id INTEGER PRIMARY KEY, slp1 TEXT, dcs TEXT, pos TEXT, key TEXT, grammar TEXT, prefixes TEXT, gloss TEXT, n INTEGER DEFAULT 0
);
CREATE TABLE feats(id INTEGER PRIMARY KEY, tag TEXT, member INTEGER, features TEXT);
-- Here and in lemma: `slp1` is spelled by text.normalize (saNgacCati), `dcs` as DCS has it (saMgacCati), and `key` is
-- what lookups use, see spelling.py. Two DCS spellings of one form are two rows with one key.
CREATE TABLE form(id INTEGER PRIMARY KEY, slp1 TEXT, dcs TEXT UNIQUE, key TEXT);

-- flags: 1 the printed letters confirm the form, 2 full stop after the word, 4 comma after it
CREATE TABLE token(
  line INTEGER, i INTEGER, form INTEGER, lemma INTEGER, feats INTEGER, start INTEGER, "end" INTEGER, flags INTEGER,
  PRIMARY KEY(line, i)
) WITHOUT ROWID;
