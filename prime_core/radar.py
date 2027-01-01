"""Local, append-only observations of synthetic contest announcements."""

from contextlib import contextmanager, closing
import hashlib
from itertools import groupby
from pathlib import Path
import re
import sqlite3

from prime_feed.cli import load_snapshot
from .core import MAX_SOURCES
from .notices import read_claims, valid_contest, valid_revision
from .timeline import summarize


_APP_ID = 0x50524331  # PRC1
_VERSION = 1
_SOURCE = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,31}")

_SCHEMA = (
    """CREATE TABLE snapshots (
           source TEXT NOT NULL, digest TEXT NOT NULL,
           bound_contest TEXT, bound_revision INTEGER,
           PRIMARY KEY(source, digest)
       ) WITHOUT ROWID""",
    """CREATE TABLE claims (
           contest TEXT NOT NULL, revision INTEGER NOT NULL,
           kind TEXT NOT NULL, value TEXT NOT NULL,
           source TEXT NOT NULL, digest TEXT NOT NULL, position INTEGER NOT NULL,
           PRIMARY KEY(contest, revision, kind, value, source, digest, position),
           FOREIGN KEY(source, digest) REFERENCES snapshots(source, digest)
       ) WITHOUT ROWID""",
    "CREATE INDEX latest ON claims(contest, kind, revision DESC, value)",
)


class RadarError(ValueError):
    """A public diagnostic without a path or original record."""

    def __init__(self, code, file_index=None):
        super().__init__(code)
        self.code = code
        self.file_index = file_index


@contextmanager
def _open(db: Path, *, write=False):
    if (db.suffix.lower() != ".sqlite" or db.is_symlink()
            or any(part.lower().startswith(".env") for part in db.parts)
            or (db.exists() and not db.is_file())):
        raise RadarError("invalid_database_path")
    mode = "rwc" if write else "ro"
    uri = db.absolute().as_uri() + "?mode=" + mode
    with closing(sqlite3.connect(uri, uri=True, isolation_level=None)) as conn:
        conn.execute("PRAGMA trusted_schema = OFF")
        conn.execute("PRAGMA foreign_keys = ON")
        with conn:
            conn.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            app_id = conn.execute("PRAGMA application_id").fetchone()[0]
            version = conn.execute("PRAGMA user_version").fetchone()[0]
            if (write and not app_id and not version
                    and not conn.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone()):
                for statement in _SCHEMA:
                    conn.execute(statement)
                conn.execute(f"PRAGMA application_id = {_APP_ID}")
                conn.execute(f"PRAGMA user_version = {_VERSION}")
            elif (app_id, version) != (_APP_ID, _VERSION):
                raise RadarError("incompatible_database")
            yield conn


def _batch(paths, contest, revision):
    """Validate every file before opening a write transaction. Drop XML after parsing."""
    if not 1 <= len(paths) <= MAX_SOURCES:
        raise RadarError("invalid_snapshot_count")
    if (contest is not None or revision is not None) and not (
            valid_contest(contest) and valid_revision(revision)):
        raise RadarError("invalid_binding")
    for index, path in enumerate(paths, 1):
        raw = load_snapshot(path)
        if raw is None:
            raise RadarError("snapshot_unavailable", index)
        try:
            claims = read_claims(raw, contest=contest, revision=revision)
        except ValueError as exc:
            raise RadarError(str(exc), index) from None
        digest = hashlib.sha256(raw).hexdigest()
        del raw
        # Binding follows the actual records. Flags that merely repeat the XML
        # identity are harmless, and an empty snapshot has no identity to rebind.
        keys = {(c.contest, c.revision) for c in claims}
        binding = keys.pop() if len(keys) == 1 else (None, None)
        yield digest, binding, claims


def _latest(conn, key):
    """Only the highest revision of this field can set its current candidates."""
    rows = conn.execute(
        """SELECT DISTINCT revision, value FROM claims
           WHERE contest=? AND kind=? AND revision=(
             SELECT MAX(revision) FROM claims WHERE contest=? AND kind=?
           ) ORDER BY value""", key + key,
    ).fetchall()
    return (rows[0][0] if rows else None), [row[1] for row in rows]


def _alerts(conn, previous):
    # Compare visible states at the two transaction boundaries, never intermediate rows.
    for key, old in sorted(previous.items()):
        revision, values = _latest(conn, key)
        if values == old:
            continue
        if len(values) > 1:
            action = "conflict"
        elif len(old) > 1:
            action = "resolved"
        else:
            action = "changed" if old else "first_seen"
        yield {"contest": key[0], "kind": key[1], "revision": revision,
               "type": action, "previous_values": old, "values": values}


def ingest(db: Path, source: str, paths: list[Path], *, contest=None, revision=None):
    """Atomically append one source's batch, retaining evidence for republications."""
    if not isinstance(source, str) or not _SOURCE.fullmatch(source):
        raise RadarError("invalid_source")
    files = list(_batch(paths, contest, revision))
    previous = {}
    inserted = added = 0
    with _open(db, write=True) as conn:
        for index, (digest, binding, claims) in enumerate(files, 1):
            stored = conn.execute(
                "SELECT bound_contest, bound_revision FROM snapshots WHERE source=? AND digest=?",
                (source, digest),
            ).fetchone()
            if stored is not None:
                if stored != binding:
                    raise RadarError("binding_mismatch", index)
                continue
            conn.execute("INSERT INTO snapshots VALUES (?,?,?,?)",
                         (source, digest, *binding))
            inserted += 1
            for claim in claims:
                key = (claim.contest, claim.kind)
                if key not in previous:
                    previous[key] = _latest(conn, key)[1]
            conn.executemany(
                "INSERT INTO claims VALUES (?,?,?,?,?,?,?)",
                ((c.contest, c.revision, c.kind, c.value, source, digest, c.position)
                 for c in claims),
            )
            added += len(claims)
        alerts = list(_alerts(conn, previous))
    return {"inserted_files": inserted, "skipped_files": len(files) - inserted,
            "claims_added": added, "alerts": alerts}


def show(db: Path, contest: str, *, history=True, as_of=None):
    """Replay one contest, optionally up to an inclusive revision number."""
    if not valid_contest(contest) or (as_of is not None and not valid_revision(as_of)):
        raise RadarError("invalid_query")
    sql = "SELECT revision, kind, value, source, digest, position FROM claims WHERE contest=?"
    params = [contest]
    if as_of is not None:
        sql += " AND revision<=?"
        params.append(as_of)
    sql += " ORDER BY revision, kind, value, source, digest, position"
    with _open(db) as conn:
        result = summarize(conn.execute(sql, params), history=history)
    if not result["current"]:
        raise RadarError("no_observations")
    return {"contest": contest, **result}


def overview(db: Path, *, review_only=False):
    """Compact view of the latest candidates for every observed contest and field."""
    with _open(db) as conn:
        rows = conn.execute("""
            WITH top AS (
                SELECT contest, kind, MAX(revision) AS revision
                FROM claims GROUP BY contest, kind
            )
            SELECT DISTINCT contest, kind, revision, value
            FROM claims JOIN top USING (contest, kind, revision)
            ORDER BY contest, kind, value
        """)
        contests = []
        for contest, observations in groupby(rows, key=lambda row: row[0]):
            current, review = {}, []
            for kind, candidates in groupby(observations, key=lambda row: row[1]):
                values = [row[3] for row in candidates]
                current[kind] = values[0] if len(values) == 1 else None
                if len(values) > 1:
                    review.append(kind)
            if review or not review_only:
                contests.append({"contest": contest, "current": current, "review": review})
    return {"contests": contests}
