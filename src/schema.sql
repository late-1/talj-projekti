-- is_admin: 1 for the administrators, who manage the users and have no
-- references. They are created with src/admin.py
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  is_admin INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS bib_references (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users,
  entry_type TEXT NOT NULL,
  cite_key TEXT NOT NULL,
  author TEXT,
  editor TEXT,
  title TEXT,
  journal TEXT,
  booktitle TEXT,
  chapter TEXT,
  school TEXT,
  institution TEXT,
  organization TEXT,
  howpublished TEXT,
  publisher TEXT,
  year TEXT,
  month TEXT,
  volume TEXT,
  number TEXT,
  series TEXT,
  pages TEXT,
  address TEXT,
  edition TEXT,
  isbn TEXT,
  doi TEXT,
  url TEXT,
  note TEXT,
  notes TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (user_id, cite_key)
);

CREATE INDEX IF NOT EXISTS idx_user_references ON bib_references (user_id);

-- tags are the user's own: each name once per user, always in lower case
CREATE TABLE IF NOT EXISTS tags (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users,
  name TEXT NOT NULL,
  UNIQUE (user_id, name)
);

CREATE TABLE IF NOT EXISTS reference_tags (
  reference_id INTEGER NOT NULL REFERENCES bib_references ON DELETE CASCADE,
  tag_id INTEGER NOT NULL REFERENCES tags ON DELETE CASCADE,
  PRIMARY KEY (reference_id, tag_id)
);

CREATE INDEX IF NOT EXISTS idx_reference_tags_tag ON reference_tags (tag_id);
