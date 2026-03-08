#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from functools import partial
import json
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import sqlite3
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parent
DEFAULT_DB_PATH = Path.home() / ".learnAndroidKernel" / "study-progress.sqlite3"
PLAN_PATH = ROOT / "study-plan.json"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8000
DAY_ROUTE_RE = re.compile(r"^/api/progress/day/(\d+)$")
NOTE_DAY_ROUTE_RE = re.compile(r"^/api/notes/day/(\d+)$")


def load_day_limit() -> int:
    try:
        raw = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
        days = int(raw.get("meta", {}).get("days", 168))
        return days if days > 0 else 168
    except Exception:
        return 168


def utc_timestamp() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def db_connect(db_path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(db_path, timeout=30)
    try:
        connection.execute("PRAGMA journal_mode=WAL")
    except sqlite3.OperationalError:
        connection.execute("PRAGMA journal_mode=DELETE")
    connection.execute("PRAGMA foreign_keys=ON")
    return connection


def init_db(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with db_connect(db_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS progress (
                day_number INTEGER PRIMARY KEY,
                completed_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                day_number INTEGER PRIMARY KEY,
                content TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        connection.commit()


def read_progress(db_path: Path) -> dict:
    with db_connect(db_path) as connection:
        rows = connection.execute(
            "SELECT day_number, completed_at FROM progress ORDER BY day_number ASC"
        ).fetchall()

    completed_days = [row[0] for row in rows]
    completed_at = {str(row[0]): row[1] for row in rows}
    return {
        "completedDays": completed_days,
        "completedAt": completed_at,
    }


def update_progress_day(db_path: Path, day_number: int, completed: bool) -> dict:
    with db_connect(db_path) as connection:
        if completed:
            connection.execute(
                """
                INSERT INTO progress (day_number, completed_at)
                VALUES (?, ?)
                ON CONFLICT(day_number) DO UPDATE SET completed_at = excluded.completed_at
                """,
                (day_number, utc_timestamp()),
            )
        else:
            connection.execute("DELETE FROM progress WHERE day_number = ?", (day_number,))
        connection.commit()

    return read_progress(db_path)


def reset_progress(db_path: Path) -> dict:
    with db_connect(db_path) as connection:
        connection.execute("DELETE FROM progress")
        connection.commit()

    return {
        "completedDays": [],
        "completedAt": {},
    }


def empty_note(day_number: int) -> dict:
    return {
        "dayNumber": day_number,
        "content": "",
        "updatedAt": None,
    }


def read_day_note(db_path: Path, day_number: int) -> dict:
    with db_connect(db_path) as connection:
        row = connection.execute(
            "SELECT content, updated_at FROM notes WHERE day_number = ?",
            (day_number,),
        ).fetchone()

    if row is None:
        return empty_note(day_number)

    return {
        "dayNumber": day_number,
        "content": row[0],
        "updatedAt": row[1],
    }


def update_day_note(db_path: Path, day_number: int, content: str) -> dict:
    normalized = content.replace("\r\n", "\n").replace("\r", "\n")

    with db_connect(db_path) as connection:
        if normalized.strip():
            connection.execute(
                """
                INSERT INTO notes (day_number, content, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(day_number) DO UPDATE SET
                    content = excluded.content,
                    updated_at = excluded.updated_at
                """,
                (day_number, normalized, utc_timestamp()),
            )
        else:
            connection.execute("DELETE FROM notes WHERE day_number = ?", (day_number,))
        connection.commit()

    return read_day_note(db_path, day_number)


class StudyHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, directory: str, db_path: str, day_limit: int, **kwargs):
        self.db_path = Path(db_path)
        self.day_limit = day_limit
        super().__init__(*args, directory=directory, **kwargs)

    def do_GET(self) -> None:
        path = urlparse(self.path).path

        if path == "/api/health":
            self.send_json(
                HTTPStatus.OK,
                {
                    "ok": True,
                    "db": self.db_path.name,
                    "dayLimit": self.day_limit,
                },
            )
            return

        if path == "/api/progress":
            self.send_json(HTTPStatus.OK, read_progress(self.db_path))
            return

        note_match = NOTE_DAY_ROUTE_RE.match(path)
        if note_match:
            day_number = int(note_match.group(1))
            if not 1 <= day_number <= self.day_limit:
                self.send_error_json(HTTPStatus.BAD_REQUEST, f"day_number 超出范围，允许 1-{self.day_limit}")
                return
            self.send_json(HTTPStatus.OK, read_day_note(self.db_path, day_number))
            return

        super().do_GET()

    def do_PUT(self) -> None:
        path = urlparse(self.path).path
        note_match = NOTE_DAY_ROUTE_RE.match(path)
        if note_match:
            day_number = int(note_match.group(1))
            if not 1 <= day_number <= self.day_limit:
                self.send_error_json(HTTPStatus.BAD_REQUEST, f"day_number 超出范围，允许 1-{self.day_limit}")
                return

            try:
                payload = self.read_json_body()
            except ValueError:
                return

            content = payload.get("content")
            if not isinstance(content, str):
                self.send_error_json(HTTPStatus.BAD_REQUEST, "请求体必须包含字符串 content")
                return

            self.send_json(HTTPStatus.OK, update_day_note(self.db_path, day_number, content))
            return

        match = DAY_ROUTE_RE.match(path)
        if not match:
            self.send_error_json(HTTPStatus.NOT_FOUND, "接口不存在")
            return

        day_number = int(match.group(1))
        if not 1 <= day_number <= self.day_limit:
            self.send_error_json(HTTPStatus.BAD_REQUEST, f"day_number 超出范围，允许 1-{self.day_limit}")
            return

        try:
            payload = self.read_json_body()
        except ValueError:
            return

        completed = payload.get("completed")
        if not isinstance(completed, bool):
            self.send_error_json(HTTPStatus.BAD_REQUEST, "请求体必须包含布尔值 completed")
            return

        self.send_json(HTTPStatus.OK, update_progress_day(self.db_path, day_number, completed))

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        if path != "/api/progress/reset":
            self.send_error_json(HTTPStatus.NOT_FOUND, "接口不存在")
            return

        self.send_json(HTTPStatus.OK, reset_progress(self.db_path))

    def send_json(self, status: HTTPStatus, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_error_json(self, status: HTTPStatus, message: str) -> None:
        self.send_json(status, {"error": message})

    def read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}

        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            self.send_error_json(HTTPStatus.BAD_REQUEST, "请求体不是合法 JSON")
            raise ValueError("invalid json")

        if not isinstance(payload, dict):
            self.send_error_json(HTTPStatus.BAD_REQUEST, "请求体必须是 JSON 对象")
            raise ValueError("invalid payload")

        return payload

    def log_message(self, format: str, *args) -> None:
        super().log_message(format, *args)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Android 蓝队学习站点本地服务")
    parser.add_argument("--host", default=DEFAULT_HOST, help=f"监听地址，默认 {DEFAULT_HOST}")
    parser.add_argument("--port", default=DEFAULT_PORT, type=int, help=f"监听端口，默认 {DEFAULT_PORT}")
    parser.add_argument("--db", default=str(DEFAULT_DB_PATH), help=f"SQLite 文件路径，默认 {DEFAULT_DB_PATH}")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    db_path = Path(args.db).expanduser().resolve()
    day_limit = load_day_limit()

    init_db(db_path)

    handler = partial(
        StudyHandler,
        directory=str(ROOT),
        db_path=str(db_path),
        day_limit=day_limit,
    )
    server = ThreadingHTTPServer((args.host, args.port), handler)

    print(f"Study server running at http://{args.host}:{args.port}")
    print(f"SQLite DB: {db_path}")
    print("Open the site in your browser through the URL above, not via file://")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
