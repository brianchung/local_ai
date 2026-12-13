"""Local persistent question/answer history."""
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from contextlib import closing

class History:
    def __init__(self,path):
        self.path=Path(path)
    def connect(self):
        self.path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        self.path.touch(mode=0o600,exist_ok=True)
        db=sqlite3.connect(self.path)
        db.row_factory=sqlite3.Row
        db.execute("CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY, timestamp TEXT, question TEXT, answer TEXT, engine TEXT, model TEXT, rules TEXT, format TEXT, attachment TEXT, source TEXT)")
        with db:
            columns={r['name'] for r in db.execute('PRAGMA table_info(history)')}
            if 'conversation' not in columns:
                db.execute("ALTER TABLE history ADD COLUMN conversation TEXT NOT NULL DEFAULT ''")
            db.execute("CREATE INDEX IF NOT EXISTS history_conversation ON history(conversation,id)")
        return db
    def add(self,question,answer,engine='',model='',rules='',format='',attachment='',source='web',conversation=''):
        with closing(self.connect()) as db, db:
            db.execute("INSERT INTO history(timestamp,question,answer,engine,model,rules,format,attachment,source,conversation) VALUES (?,?,?,?,?,?,?,?,?,?)",(datetime.now(timezone.utc).isoformat(),question,answer,engine,model,rules,format,attachment,source,conversation))
    def recent(self,conversation,limit=5):
        if not conversation: return []
        with closing(self.connect()) as db:
            rows=db.execute("SELECT question,answer FROM history WHERE conversation=? ORDER BY id DESC LIMIT ?",(conversation,limit)).fetchall()
            return [dict(r) for r in reversed(rows)]
    def list(self,query='',offset=0):
        with closing(self.connect()) as db:
            return [dict(r) for r in db.execute("SELECT id,timestamp,substr(question,1,240) AS question,model,attachment,source,conversation FROM history WHERE instr(lower(question),lower(?))>0 OR instr(lower(answer),lower(?))>0 OR instr(lower(attachment),lower(?))>0 ORDER BY id DESC LIMIT 50 OFFSET ?",(query,query,query,max(0,offset)))]
    def get(self,id):
        with closing(self.connect()) as db:
            row=db.execute("SELECT * FROM history WHERE id=?",(id,)).fetchone()
            if row is None: raise KeyError(id)
            return dict(row)
    def delete(self,id):
        with closing(self.connect()) as db, db:
            db.execute("DELETE FROM history WHERE id=?",(id,))
    def clear(self):
        with closing(self.connect()) as db, db:
            db.execute("DELETE FROM history")
