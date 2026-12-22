import json, os, sqlite3, threading, time

class DB:
    def __init__(self, path=None):
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.path = path or os.path.join(base, "data", "blight.db")
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        self.lock = threading.Lock()
        self.conn = sqlite3.connect(self.path, check_same_thread=False)
        self.conn.execute("CREATE TABLE IF NOT EXISTS kv(scope TEXT, sid TEXT, key TEXT, value TEXT, PRIMARY KEY(scope,sid,key))")
        self.conn.execute("CREATE TABLE IF NOT EXISTS counters(scope TEXT, sid TEXT, key TEXT, n REAL DEFAULT 0, PRIMARY KEY(scope,sid,key))")
        self.conn.execute("CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY AUTOINCREMENT, scope TEXT, sid TEXT, kind TEXT, data TEXT, created REAL)")
        self.conn.commit()

    def get(self, scope, sid, key, default=None):
        with self.lock:
            row = self.conn.execute("SELECT value FROM kv WHERE scope=? AND sid=? AND key=?", (scope, str(sid), key)).fetchone()
        if not row:
            return default
        try:
            return json.loads(row[0])
        except Exception:
            return row[0]

    def set(self, scope, sid, key, value):
        with self.lock:
            self.conn.execute("INSERT OR REPLACE INTO kv VALUES(?,?,?,?)", (scope, str(sid), key, json.dumps(value)))
            self.conn.commit()
        return value

    def delete(self, scope, sid, key):
        with self.lock:
            self.conn.execute("DELETE FROM kv WHERE scope=? AND sid=? AND key=?", (scope, str(sid), key))
            self.conn.commit()

    def delete_prefix(self, scope, sid, prefix):
        with self.lock:
            self.conn.execute("DELETE FROM kv WHERE scope=? AND sid=? AND key LIKE ?", (scope, str(sid), prefix + "%"))
            self.conn.commit()

    def all_prefix(self, scope, sid, prefix):
        with self.lock:
            rows = self.conn.execute("SELECT key,value FROM kv WHERE scope=? AND sid=? AND key LIKE ? ORDER BY key", (scope, str(sid), prefix + "%")).fetchall()
        out = {}
        for k, v in rows:
            try:
                out[k] = json.loads(v)
            except Exception:
                out[k] = v
        return out

    # guild settings helpers
    def cfg(self, gid, key, default=None):
        return self.get("guild", gid, key, default)

    def set_cfg(self, gid, key, value):
        return self.set("guild", gid, key, value)

    def user(self, uid, key, default=None):
        return self.get("user", uid, key, default)

    def set_user(self, uid, key, value):
        return self.set("user", uid, key, value)

    def incr(self, scope, sid, key, amount=1):
        with self.lock:
            self.conn.execute("INSERT INTO counters VALUES(?,?,?,?) ON CONFLICT(scope,sid,key) DO UPDATE SET n=n+excluded.n",
                              (scope, str(sid), key, amount))
            self.conn.commit()
            row = self.conn.execute("SELECT n FROM counters WHERE scope=? AND sid=? AND key=?", (scope, str(sid), key)).fetchone()
        return row[0] if row else amount

    def count(self, scope, sid, key):
        with self.lock:
            row = self.conn.execute("SELECT n FROM counters WHERE scope=? AND sid=? AND key=?", (scope, str(sid), key)).fetchone()
        return row[0] if row else 0

    def set_count(self, scope, sid, key, value):
        with self.lock:
            self.conn.execute("INSERT OR REPLACE INTO counters VALUES(?,?,?,?)", (scope, str(sid), key, value))
            self.conn.commit()

    def top(self, scope, key, limit=10, sid_like=None):
        q = "SELECT sid,n FROM counters WHERE scope=? AND key=?"
        args = [scope, key]
        if sid_like:
            q += " AND sid LIKE ?"
            args.append(sid_like)
        q += " ORDER BY n DESC LIMIT ?"
        args.append(limit)
        with self.lock:
            return self.conn.execute(q, args).fetchall()

    def add_item(self, scope, sid, kind, data):
        with self.lock:
            cur = self.conn.execute("INSERT INTO items(scope,sid,kind,data,created) VALUES(?,?,?,?,?)",
                                    (scope, str(sid), kind, json.dumps(data), time.time()))
            self.conn.commit()
            return cur.lastrowid

    def items(self, scope, sid, kind, limit=100):
        with self.lock:
            rows = self.conn.execute("SELECT id,data,created FROM items WHERE scope=? AND sid=? AND kind=? ORDER BY id DESC LIMIT ?",
                                     (scope, str(sid), kind, limit)).fetchall()
        return [(r[0], json.loads(r[1]), r[2]) for r in rows]

    def all_items(self, kind, limit=500):
        with self.lock:
            rows = self.conn.execute("SELECT id,scope,sid,data,created FROM items WHERE kind=? ORDER BY id LIMIT ?", (kind, limit)).fetchall()
        return [(r[0], r[1], r[2], json.loads(r[3]), r[4]) for r in rows]

    def delete_item(self, item_id):
        with self.lock:
            self.conn.execute("DELETE FROM items WHERE id=?", (item_id,))
            self.conn.commit()

    def update_item(self, item_id, data):
        with self.lock:
            self.conn.execute("UPDATE items SET data=? WHERE id=?", (json.dumps(data), item_id))
            self.conn.commit()
