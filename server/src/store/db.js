/**
 * In-memory persistence adapter with a PostgreSQL-compatible shape.
 *
 * The Level-2 demonstrator uses this adapter (paper §III-A / §V-A). The schema,
 * indexes and access patterns mirror the production DDL in db/schema.sql so the
 * adapter can be swapped for Sequelize/PostgreSQL without touching services.
 *
 * Includes: auto-increment PKs, unique constraints, secondary indexes on hot
 * columns (status, department, citizen_id, created_at) and a tiny query DSL.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

class Table {
  constructor(name, { indexes = [], unique = [] } = {}) {
    this.name = name;
    this.rows = new Map();
    this.seq = 0;
    this.indexes = new Map(); // col -> Map(value -> Set(id))
    this.unique = unique;
    this.uniqueSets = new Map(unique.map((c) => [c, new Set()]));
    for (const col of indexes) this.indexes.set(col, new Map());
  }

  _indexAdd(row) {
    for (const [col, map] of this.indexes) {
      const v = row[col];
      if (v === undefined) continue;
      if (!map.has(v)) map.set(v, new Set());
      map.get(v).add(row.id);
    }
  }

  insert(data) {
    for (const col of this.unique) {
      if (this.uniqueSets.get(col).has(data[col])) {
        const err = new Error(`duplicate key value violates unique constraint "${this.name}_${col}_key"`);
        err.code = '23505';
        throw err;
      }
    }
    const row = { id: ++this.seq, ...data };
    this.rows.set(row.id, row);
    for (const col of this.unique) this.uniqueSets.get(col).add(row[col]);
    this._indexAdd(row);
    return { ...row };
  }

  update(id, patch) {
    const row = this.rows.get(id);
    if (!row) return null;
    // Indexed columns must be re-indexed when their value changes, otherwise a
    // re-routed complaint (department change) would stay invisible to the new
    // department's queue while lingering in the old one.
    for (const [col, map] of this.indexes) {
      if (!(col in patch) || row[col] === patch[col]) continue;
      map.get(row[col])?.delete(row.id);
      const v = patch[col];
      if (!map.has(v)) map.set(v, new Set());
      map.get(v).add(row.id);
    }
    Object.assign(row, patch, { updated_at: new Date().toISOString() });
    return { ...row };
  }

  findById(id) {
    const r = this.rows.get(Number(id));
    return r ? { ...r } : null;
  }

  findOne(where = {}) {
    for (const row of this.rows.values()) {
      if (Object.entries(where).every(([k, v]) => row[k] === v)) return { ...row };
    }
    return null;
  }

  find(where = {}, { sort = 'id', dir = 'asc', limit, offset = 0 } = {}) {
    let out;
    const keys = Object.keys(where);
    // Index shortcut is only valid for equality predicates, never function filters
    const indexable = keys.length === 1 && this.indexes.has(keys[0]) && typeof where[keys[0]] !== 'function';
    if (indexable) {
      const ids = this.indexes.get(keys[0]).get(where[keys[0]]);
      out = ids ? [...ids].map((id) => ({ ...this.rows.get(id) })) : [];
    } else {
      out = [];
      for (const row of this.rows.values()) {
        if (keys.every((k) => (typeof where[k] === 'function' ? where[k](row[k]) : row[k] === where[k]))) {
          out.push({ ...row });
        }
      }
    }
    out.sort((a, b) => {
      const x = a[sort], y = b[sort];
      if (x === y) return 0;
      return (x > y ? 1 : -1) * (dir === 'desc' ? -1 : 1);
    });
    if (offset) out = out.slice(offset);
    if (limit != null) out = out.slice(0, limit);
    return out;
  }

  count(where = {}) {
    return this.find(where).length;
  }

  delete(id) {
    const row = this.rows.get(id);
    if (!row) return false;
    for (const [col, map] of this.indexes) {
      map.get(row[col])?.delete(row.id);
    }
    for (const col of this.unique) this.uniqueSets.get(col).delete(row[col]);
    return this.rows.delete(id);
  }
}

// Snapshot path is resolved relative to the server package (works from repo root
// or from server/) and can be overridden with DATA_DIR for Docker volumes.
const DATA_DIR = process.env.DATA_DIR
  ? path.resolve(process.env.DATA_DIR)
  : path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../data');
const SNAPSHOT = path.join(DATA_DIR, 'store.json');

export class Database {
  constructor() {
    this.tables = {
      users: new Table('users', { indexes: ['role', 'department'], unique: ['email'] }),
      complaints: new Table('complaints', {
        indexes: ['status', 'department', 'citizen_id', 'category_key', 'assigned_officer'],
      }),
      status_history: new Table('status_history', { indexes: ['complaint_id'] }),
      notifications: new Table('notifications', { indexes: ['user_id'] }),
      feedback: new Table('feedback', { indexes: ['complaint_id'] }),
      audit_log: new Table('audit_log', { indexes: ['actor_id', 'action'] }),
    };
  }

  table(name) {
    return this.tables[name];
  }

  /** Persist a JSON snapshot (demonstrator durability; PG replaces this in prod). */
  persist() {
    try {
      fs.mkdirSync(DATA_DIR, { recursive: true });
      const dump = {};
      for (const [name, t] of Object.entries(this.tables)) {
        dump[name] = { seq: t.seq, rows: [...t.rows.values()] };
      }
      fs.writeFileSync(SNAPSHOT, JSON.stringify(dump));
      return true;
    } catch (e) {
      return false;
    }
  }

  restore() {
    try {
      if (!fs.existsSync(SNAPSHOT)) return false;
      const dump = JSON.parse(fs.readFileSync(SNAPSHOT, 'utf8'));
      for (const [name, d] of Object.entries(dump)) {
        const t = this.tables[name];
        if (!t) continue;
        t.rows.clear();
        t.seq = d.seq;
        for (const row of d.rows) {
          t.rows.set(row.id, row);
          t._indexAdd(row);
          for (const col of t.unique) t.uniqueSets.get(col).add(row[col]);
        }
      }
      return true;
    } catch {
      return false;
    }
  }

  /** Exposed for tests and the /api/admin/db-stats endpoint. */
  stats() {
    return Object.fromEntries(
      Object.entries(this.tables).map(([n, t]) => [n, { rows: t.rows.size, seq: t.seq }])
    );
  }
}

export const db = new Database();
