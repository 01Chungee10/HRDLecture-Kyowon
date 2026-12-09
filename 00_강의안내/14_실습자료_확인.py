#!/usr/bin/env python3
"""Verify a Kyowon practice checkout, then optionally open its local lesson."""
from __future__ import annotations

import argparse
import errno
import hashlib
import http.client
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import socket
import sys
from urllib.parse import urlsplit
import webbrowser

MANIFEST_REL = "00_강의안내/13_실습묶음_명세.json"
ENTRY_REL = "12_시연/00_강의안내/02_시연따라보기.html"
SERVER_REL = "09_실습가이드/05_로컬실행.py"
IDENTITY_PATH = "/__kyowon_workshop__/identity"
IDENTITY_KIND = "kyowon-hrd-local-server-v1"
SKILL_ROOT = ".agents/skills/literature-review/"
VIDEO_SKILL_ROOT = ".agents/skills/script-to-motion/"
VIDEO_SKILL_REVISION = "b791213792c13de1dbbbf180deffc2e8adf0d0c9"
SKILL_FILES = (
    "SKILL.md", "LICENSE.md", "UPSTREAM.json",
    "assets/review_template.md",
    "references/citation_styles.md",
    "references/core_workflow.md",
    "references/database_strategies.md",
    "references/example_workflow.md",
    "references/search_and_citation.md",
    "scripts/generate_pdf.py",
    "scripts/generate_schematic.py",
    "scripts/generate_schematic_ai.py",
    "scripts/search_databases.py",
    "scripts/verify_citations.py",
)
REQUIRED_FILES = (
    ENTRY_REL, SERVER_REL,
    "12_시연/00_강의안내/01_시연흐름.json",
    "12_시연/00_강의안내/07_시연흐름.js",
    "12_시연/00_강의안내/08_시연화면.css",
    "12_시연/00_강의안내/09_시연앱.js",
    "12_시연/00_강의안내/18_통합강의본문.js",
    "12_시연/00_강의안내/23_파일과프롬프트_연결.json",
    "12_시연/00_강의안내/19_강의브리핑/media/briefing-review.mp4",
    "12_시연/00_강의안내/19_강의브리핑/media/briefing-poster.jpg",
    "12_시연/00_강의안내/19_강의브리핑/media/briefing.ko.vtt",
) + tuple(SKILL_ROOT + name for name in SKILL_FILES) + tuple(
    VIDEO_SKILL_ROOT + name for name in ("SKILL.md", "LICENSE", "UPSTREAM.json")
)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def relative_path(value):
    if not isinstance(value, str) or not value or "\\" in value or ":" in value:
        raise ValueError("path must be a relative forward-slash path")
    parts = value.split("/")
    if any(part in ("", ".", "..") or part.casefold() == ".git" for part in parts):
        raise ValueError("empty, parent, dot or .git path is not allowed")
    path = PurePosixPath(value)
    if path.is_absolute():
        raise ValueError("absolute path is not allowed")
    return path


def verify(root, manifest_path):
    result = {
        "result": "FAIL", "source_revision": None,
        "checked_files": 0, "skill_files": 0, "video_skill_files": 0, "issues": [],
    }
    issues = result["issues"]
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as error:
        issues.append({
            "kind": "MANIFEST", "path": str(manifest_path),
            "message": "Cannot read the practice manifest: " + str(error),
        })
        return result
    if not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] != 1:
        issues.append({"kind": "MANIFEST", "message": "Expected manifest version 1."})
        return result
    if not isinstance(data.get("source_revision"), str) or not data["source_revision"]:
        issues.append({"kind": "MANIFEST", "message": "source_revision is missing."})
        return result
    result["source_revision"] = data["source_revision"]
    entries = data.get("files")
    if not isinstance(entries, list) or not entries:
        issues.append({"kind": "MANIFEST", "message": "files must be a non-empty list."})
        return result
    seen, casefolded = set(), set()
    actual_hashes = {}
    for entry in entries:
        if not isinstance(entry, dict):
            issues.append({"kind": "MANIFEST", "message": "Each file entry must be an object."})
            continue
        name = entry.get("path")
        try:
            rel = relative_path(name)
            if name.casefold() in casefolded:
                raise ValueError("duplicate or case-colliding file path")
            expected_hash, expected_size = entry.get("sha256"), entry.get("bytes")
            if not isinstance(expected_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_hash):
                raise ValueError("sha256 must contain 64 lowercase hexadecimal characters")
            if isinstance(expected_size, bool) or not isinstance(expected_size, int) or expected_size < 0:
                raise ValueError("bytes must be a non-negative integer")
            seen.add(name)
            casefolded.add(name.casefold())
            target = root.joinpath(*rel.parts)
            resolved = target.resolve()
            if not resolved.is_relative_to(root):
                raise ValueError("file resolves outside the checkout")
            if any(parent.is_symlink() for parent in (target, *target.parents) if parent != root and parent.is_relative_to(root)):
                raise ValueError("symbolic links are not portable practice files")
        except (ValueError, OSError) as error:
            issues.append({"kind": "MANIFEST", "path": name, "message": str(error)})
            continue
        if not target.is_file():
            issues.append({"kind": "MISSING", "path": name})
            continue
        try:
            actual_size = target.stat().st_size
            actual_hash = digest(target)
        except OSError as error:
            issues.append({"kind": "UNREADABLE", "path": name, "message": str(error)})
            continue
        result["checked_files"] += 1
        actual_hashes[name] = actual_hash
        if name.startswith(SKILL_ROOT):
            result["skill_files"] += 1
        if name.startswith(VIDEO_SKILL_ROOT):
            result["video_skill_files"] += 1
        if actual_size != expected_size or actual_hash != expected_hash:
            issues.append({
                "kind": "CHANGED", "path": name,
                "expected_bytes": expected_size, "actual_bytes": actual_size,
                "expected_sha256": expected_hash, "actual_sha256": actual_hash,
            })
    for name in REQUIRED_FILES:
        if name not in seen:
            issues.append({"kind": "MANIFEST_MISSING_REQUIRED_FILE", "path": name})
    provenance_name = VIDEO_SKILL_ROOT + "UPSTREAM.json"
    if provenance_name in actual_hashes:
        try:
            provenance = json.loads((root / provenance_name).read_text(encoding="utf-8-sig"))
            originals = provenance["files"]
            if provenance.get("revision") != VIDEO_SKILL_REVISION or not isinstance(originals, list) or len(originals) != 99:
                raise ValueError("Expected the pinned 99-file script-to-motion source.")
            original_names = set()
            for original in originals:
                name = VIDEO_SKILL_ROOT + relative_path(original["path"]).as_posix()
                if name in original_names:
                    raise ValueError("Duplicate upstream skill file.")
                original_names.add(name)
                if name not in seen or actual_hashes.get(name) != original["sha256"]:
                    issues.append({"kind": "VIDEO_SKILL_ORIGINAL", "path": name})
        except (OSError, ValueError, KeyError, TypeError) as error:
            issues.append({"kind": "VIDEO_SKILL_PROVENANCE", "path": provenance_name, "message": str(error)})
    result["result"] = "PASS" if not issues else "FAIL"
    return result


def show(result, as_json=False):
    if as_json:
        print(json.dumps(result, ensure_ascii=True))
        return
    if result["result"] == "PASS":
        print("PASS: {checked_files} files checked; {skill_files} literature-review skill files.".format(**result))
        print("Script-to-motion: {video_skill_files} bundled files; 99 pinned originals checked.".format(**result))
        print("Source revision: " + result["source_revision"])
        print("Files are ready. Programs, account sign-in and API permissions are separate.")
    else:
        print("FAIL: practice files are incomplete or differ from the distributed version.")
        for issue in result["issues"]:
            detail = issue.get("path") or issue.get("message", "")
            print("  " + issue["kind"] + "  " + str(detail))
        print("Keep your own results. Review the listed files before updating the checkout.")


def identity(root):
    root_name = os.path.normcase(str(root))
    return {
        "kind": IDENTITY_KIND,
        "root_id": hashlib.sha256(root_name.encode("utf-8")).hexdigest(),
        "entry_sha256": digest(root / ENTRY_REL),
    }


def existing_server(root, port):
    # A closed Windows loopback port can time out instead of refusing HTTP.
    # Only a successful bind proves that this exact local address is available.
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            if os.name == "nt":
                probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            probe.bind(("127.0.0.1", port))
    except OSError as error:
        # Windows may report a reserved/busy port as WSAEACCES (10013).
        # Neither access denied nor address in use is evidence of a free port.
        busy_codes = (errno.EADDRINUSE, errno.EACCES, 10048, 10013)
        if error.errno not in busy_codes and getattr(error, "winerror", None) not in busy_codes:
            raise RuntimeError("The local port could not be checked.") from error
    else:
        return False

    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        connection.request("GET", IDENTITY_PATH, headers={"Accept": "application/json"})
        response = connection.getresponse()
        body = response.read(16385)
        if response.status != 200 or len(body) > 16384:
            raise RuntimeError("The port is used by an unverified server.")
        try:
            actual = json.loads(body)
        except ValueError as error:
            raise RuntimeError("The port is used by an unverified server.") from error
        if actual != identity(root):
            raise RuntimeError("The port is used by another folder or an unverified server.")
        return True
    except (OSError, http.client.HTTPException) as error:
        raise RuntimeError("The port is unavailable and its service could not be identified.") from error
    finally:
        connection.close()


def open_lesson(root, port, no_browser=False):
    try:
        reuse = existing_server(root, port)
    except RuntimeError as error:
        print("STOP: port {0}: {1}".format(port, error))
        print("Check the existing server window. No browser was opened and no process was stopped.")
        print("Choose a free port explicitly, for example: --open --port 8766")
        return 3
    url = "http://127.0.0.1:{0}/".format(port)
    if reuse:
        print("READY: the same checkout is already serving " + url)
        if not no_browser:
            webbrowser.open(url)
        return 0
    spec = importlib.util.spec_from_file_location("kyowon_local_guide", root / SERVER_REL)
    if spec is None or spec.loader is None:
        raise RuntimeError("The local guide could not be loaded.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    original_handler = module.LocalGuide

    class IdentifiedGuide(original_handler):
        def do_GET(self):
            if urlsplit(self.path).path == IDENTITY_PATH:
                payload = json.dumps(identity(root), ensure_ascii=True).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
                return
            super().do_GET()

    module.LocalGuide = IdentifiedGuide
    previous = sys.argv
    sys.argv = [str(root / SERVER_REL), "--port", str(port)]
    if not no_browser:
        sys.argv.append("--open")
    try:
        return module.main()
    finally:
        sys.argv = previous


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="Checkout root; defaults to this script's parent repository.")
    parser.add_argument("--manifest", type=Path, help="Manifest file; defaults to the distributed practice manifest.")
    parser.add_argument("--json", action="store_true", help="Print a machine-readable verification report.")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--check", action="store_true", help="Verify files only (the default); do not open a browser or server.")
    action.add_argument("--open", action="store_true", help="Verify files and open the local lesson.")
    parser.add_argument("--port", type=int, default=8765, help="Local server port (default: 8765).")
    parser.add_argument("--no-browser", action="store_true", help="Serve/reuse without opening a browser; for verification.")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    if args.json and args.open:
        parser.error("--json is for file verification only")
    if args.no_browser and not args.open:
        parser.error("--no-browser requires --open")
    root = (args.root or Path(__file__).resolve().parents[1]).resolve()
    manifest = args.manifest or root / MANIFEST_REL
    if not manifest.is_absolute():
        manifest = root / manifest
    result = verify(root, manifest)
    show(result, args.json)
    if result["result"] != "PASS":
        return 1
    if args.open:
        return open_lesson(root, args.port, args.no_browser)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
