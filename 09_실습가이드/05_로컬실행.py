#!/usr/bin/env python3
"""Clone한 실습 저장소를 이 컴퓨터에서 읽기 전용으로 연다.

PowerShell: py -3.11 09_실습가이드/05_로컬실행.py [--port 8765]
추가 패키지 불필요. 브라우저: http://127.0.0.1:8765/ · 종료: Ctrl+C
"""
from __future__ import annotations

import argparse
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
ENTRY = quote("/12_시연/00_강의안내/02_시연따라보기.html")


class LocalGuide(SimpleHTTPRequestHandler):
    def allowed(self):
        decoded = unquote(urlsplit(self.path).path)
        parts = decoded.split("/")
        if "\\" in decoded or "\x00" in decoded or any(part.startswith(".") or part == "private" for part in parts if part):
            return False
        candidate = (ROOT / decoded.lstrip("/")).resolve()
        return candidate.is_relative_to(ROOT)

    def do_GET(self):
        if urlsplit(self.path).path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        if not self.allowed():
            self.send_error(403, "This path is not served.")
            return
        if urlsplit(self.path).path == "/":
            self.send_response(302)
            self.send_header("Location", self.server.entry)
            self.end_headers()
            return
        super().do_GET()

    def do_HEAD(self):
        if not self.allowed():
            self.send_error(403, "This path is not served.")
            return
        super().do_HEAD()

    def list_directory(self, path):
        self.send_error(403, "Open a guide or an individual file instead.")
        return None

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open", action="store_true", help="서버가 준비되면 기본 브라우저로 강의 화면 열기")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("포트는 1~65535 정수여야 합니다.")
    handler = partial(LocalGuide, directory=str(ROOT))
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    except OSError as error:
        parser.exit(1, f"로컬 서버를 시작하지 못했습니다: {error}\n다른 포트를 선택하세요: --port 8766\n")
    server.entry = ENTRY
    print(f"HRD AI 실습실: http://127.0.0.1:{args.port}/", flush=True)
    print(f"Clone한 파일을 제공합니다: {ROOT}", flush=True)
    print("수정한 HTML은 저장 후 브라우저를 새로고침하세요. 종료: Ctrl+C", flush=True)
    if args.open:
        webbrowser.open(f"http://127.0.0.1:{args.port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n로컬 실습 서버를 종료했습니다.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
