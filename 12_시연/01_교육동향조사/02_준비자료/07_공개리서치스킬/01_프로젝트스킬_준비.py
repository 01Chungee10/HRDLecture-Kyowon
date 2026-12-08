#!/usr/bin/env python3
"""고정된 공개 스킬을 프로젝트에 배치하고 원본 해시를 검증한다."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import sys
import tempfile
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
MANIFEST = HERE / "02_고정원본_목록.json"
DESTINATION = Path(".agents/skills/literature-review")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    # Windows 파이프/로그의 기본 코드 페이지와 관계없이 한글 안내를 출력합니다.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, default=REPO,
                        help="스킬을 적용할 프로젝트 폴더. 기본값은 현재 HRDLecture 저장소")
    parser.add_argument("--download", action="store_true",
                        help="동봉한 사본 대신 고정 커밋의 GitHub 원본을 다운로드")
    args = parser.parse_args()
    spec = json.loads(MANIFEST.read_text(encoding="utf-8"))
    target = args.target.expanduser().resolve()
    destination = target / DESTINATION
    bundled = HERE / "literature-review"
    payloads: dict[str, bytes] = {}
    for item in spec["files"]:
        name = item["installed_path"]
        parts = PurePosixPath(name)
        if parts.is_absolute() or ".." in parts.parts:
            raise SystemExit("허용되지 않은 원본 경로")
        if args.download:
            url = (f"https://raw.githubusercontent.com/{spec['repository']}/"
                   f"{spec['commit']}/{item['upstream_path']}")
            request = Request(url, headers={"User-Agent": "HRDLecture-skill-installer/1.0"})
            with urlopen(request, timeout=30) as response:
                data = response.read()
        else:
            source = bundled / name
            if not source.is_file():
                raise SystemExit(f"동봉 원본 누락: {name}. --download로 고정 원본 확인 필요")
            data = source.read_bytes()
        if digest(data) != item["sha256"] or len(data) != item["bytes"]:
            raise SystemExit(f"원본 해시 불일치: {name}. 기존 파일 보존 후 중단")
        payloads[name] = data

    if destination.exists():
        mismatches = [name for name, data in payloads.items()
                      if not (destination / name).is_file()
                      or (destination / name).read_bytes() != data]
        if mismatches:
            raise SystemExit("기존 스킬에 변경 또는 누락 존재. 자동 덮어쓰기 중단: " + ", ".join(mismatches))
        status = "VERIFIED_EXISTING"
    else:
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = Path(tempfile.mkdtemp(prefix=".literature-review-", dir=destination.parent))
        try:
            for name, data in payloads.items():
                path = temporary / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            (temporary / "UPSTREAM.json").write_text(
                json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            temporary.rename(destination)
        finally:
            if temporary.exists():
                shutil.rmtree(temporary)
        status = "INSTALLED"
    print(json.dumps({"status": status, "skill": spec["skill_name"],
                      "version": spec["skill_version"], "commit": spec["commit"],
                      "verified_files": len(payloads), "destination": str(destination)}, ensure_ascii=False))
    print("다음 단계: 해당 프로젝트에서 Codex 실행 → /skills 확인 → $literature-review 명시 호출")


if __name__ == "__main__":
    main()
