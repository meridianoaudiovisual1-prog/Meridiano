import sqlite3
from contextlib import closing

class Guard:
    def __init__(self, path):
        self.path = path
        with closing(sqlite3.connect(path)) as db, db:
            db.executescript('CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY, state TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0); CREATE TABLE IF NOT EXISTS locks(path TEXT PRIMARY KEY, task TEXT NOT NULL);')
    def claim(self, task, paths, cost_cents):
        if cost_cents != 0 or not paths:
            raise ValueError('Only verified zero-cost tasks with declared paths allowed')
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('INSERT OR IGNORE INTO tasks(id,state) VALUES (?,?)',(task,'pending'))
            state, attempts = db.execute('SELECT state,attempts FROM tasks WHERE id=?',(task,)).fetchone()
            if state not in ('pending','failed') or attempts >= 3:
                raise ValueError('Task unavailable or retry limit reached')
            for path in sorted(set(paths)):
                db.execute('INSERT INTO locks VALUES (?,?)',(path,task))
            db.execute('UPDATE tasks SET state=?,attempts=attempts+1 WHERE id=?',('running',task))
    def finish(self, task, passed):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            if db.execute('UPDATE tasks SET state=? WHERE id=? AND state=?',('passed' if passed else 'failed',task,'running')).rowcount != 1:
                raise ValueError('Task not running')
            db.execute('DELETE FROM locks WHERE task=?',(task,))
