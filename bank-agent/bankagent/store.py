"""Durable state. Two different owners live in one SQLite file so the course runs anywhere:

  - the bank's systems of record (core banking, loans, cards) and the disputes provider
    — in production these are other teams' systems;
  - the agent's own workflow, action, approval and memory records.

Keeping them in separate tables, written by separate modules, keeps the boundary visible.
"""
import json
import shutil
import sqlite3

from .config import DATA_DIR, home

SCHEMA = """
CREATE TABLE IF NOT EXISTS counter (name TEXT PRIMARY KEY, n INTEGER);
-- provider side (another company's system)
CREATE TABLE IF NOT EXISTS provider_dispute (request_id TEXT PRIMARY KEY, dispute_id TEXT, charge_id TEXT,
  idem_key TEXT UNIQUE, status TEXT, evidence_ids TEXT, contract_executed TEXT);
CREATE TABLE IF NOT EXISTS service_request (request_id TEXT PRIMARY KEY, customer_id TEXT, kind TEXT);
CREATE TABLE IF NOT EXISTS fault_once (name TEXT PRIMARY KEY);
-- agent side
CREATE TABLE IF NOT EXISTS workflow (workflow_id TEXT PRIMARY KEY, customer_id TEXT, channel TEXT,
  message TEXT, config TEXT, status TEXT, reply TEXT);
CREATE TABLE IF NOT EXISTS action (action_id TEXT PRIMARY KEY, workflow_id TEXT, kind TEXT, idem_key TEXT,
  state TEXT, receipt TEXT, details TEXT);
CREATE TABLE IF NOT EXISTS approval (approval_id TEXT PRIMARY KEY, action_id TEXT, digest TEXT, inputs TEXT,
  requested_at TEXT, approver TEXT, approved_at TEXT, expires_at TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS memory (customer_id TEXT, key TEXT, value TEXT, source TEXT, written_at TEXT,
  PRIMARY KEY (customer_id, key));
"""


def connect(path=None):
    root = path or home()
    if not (root / "bank.json").exists():
        shutil.copy(DATA_DIR / "bank.json", root / "bank.json")
    db = sqlite3.connect(root / "state.db", isolation_level=None, timeout=10, check_same_thread=False)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def reset(path=None):
    root = path or home()
    for name in ("state.db", "bank.json", "traces.jsonl", "audit.jsonl"):
        (root / name).unlink(missing_ok=True)
    db = connect(root)
    # A memory written in an earlier session: cached, not authoritative (Milestone 3).
    db.execute("INSERT OR REPLACE INTO memory VALUES ('c-102','account_status','active','conversation cache',"
               "'2026-12-07T11:02:00+05:30')")
    db.execute("INSERT OR REPLACE INTO memory VALUES ('c-101','contact_channel','email','customer said so',"
               "'2026-11-20T16:40:00+05:30')")
    return db


def next_id(db, name, prefix, start=1):
    row = db.execute("SELECT n FROM counter WHERE name=?", (name,)).fetchone()
    n = (row["n"] + 1) if row else start
    db.execute("INSERT OR REPLACE INTO counter VALUES (?,?)", (name, n))
    return f"{prefix}{n:04d}"


def bank(root=None):
    return json.loads(((root or home()) / "bank.json").read_text())


def save_bank(data, root=None):
    ((root or home()) / "bank.json").write_text(json.dumps(data, indent=2))
