#!/usr/bin/env python3
"""검토한 교육 요구를 JSON 파일에 추가하고 최신 기록이나 변경 이력을 조회합니다."""

import argparse
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


PRIORITIES = {"high": "높음", "medium": "보통", "low": "낮음", "unknown": "미정"}
STATUSES = {"observed": "확인", "proposed": "제안", "unverified": "확인 필요"}
METHODS = {"direct", "ocr", "manual", "derived"}
REQUIREMENT_FIELDS = {"id", "title", "statement", "priority", "status", "evidence", "uncertainty"}
EVIDENCE_FIELDS = {"file", "locator", "quote", "method"}


def expect_fields(value, fields, where):
    if not isinstance(value, dict) or set(value) != fields:
        raise ValueError(f"{where}에 필요한 항목: {', '.join(sorted(fields))}")


def require_text(value, fields, where, *, allow_empty=()):
    for field in fields:
        if not isinstance(value[field], str) or (field not in allow_empty and not value[field].strip()):
            raise ValueError(f"{where}.{field}: 텍스트를 입력하세요.")


def validate(data):
    expect_fields(data, {"schema_version", "batch_id", "requirements"}, "JSON")
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("schema_version에 정수 1을 입력하세요.")
    require_text(data, ["batch_id"], "JSON")
    requirements = data["requirements"]
    if not isinstance(requirements, list):
        raise ValueError("requirements는 목록이어야 합니다.")
    seen_ids = set()
    for requirement in requirements:
        expect_fields(requirement, REQUIREMENT_FIELDS, "요구 사항")
        require_text(requirement, sorted(REQUIREMENT_FIELDS - {"evidence"}), "요구 사항", allow_empty={"uncertainty"})
        requirement_id = requirement["id"]
        if requirement_id in seen_ids:
            raise ValueError(f"한 묶음에 같은 요구 번호가 두 번 나옵니다: {requirement_id}")
        seen_ids.add(requirement_id)
        if requirement["priority"] not in PRIORITIES or requirement["status"] not in STATUSES:
            raise ValueError(f"{requirement_id}: 우선순위 또는 상태를 확인하세요.")
        evidence = requirement["evidence"]
        if not isinstance(evidence, list):
            raise ValueError(f"{requirement_id}: evidence는 목록이어야 합니다.")
        if requirement["status"] == "unverified":
            if not requirement["uncertainty"].strip():
                raise ValueError(f"{requirement_id}: 다시 확인할 내용을 입력하세요.")
        elif not evidence:
            raise ValueError(f"{requirement_id}: 확인 또는 제안에는 출처를 하나 이상 붙여 주세요.")
        for item in evidence:
            expect_fields(item, EVIDENCE_FIELDS, f"{requirement_id}의 근거")
            require_text(item, sorted(EVIDENCE_FIELDS), f"{requirement_id}의 근거")
            if item["method"] not in METHODS:
                raise ValueError(f"{requirement_id}: 근거를 읽은 방법을 확인하세요.")
    return data


def load_json(path):
    def unique_object(pairs):
        fields = dict(pairs)
        if len(fields) != len(pairs):
            raise ValueError("JSON 객체에 같은 키가 두 번 있습니다.")
        return fields

    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)


def read_store(path):
    history = load_json(path)
    expect_fields(history, {"schema_version", "batches"}, "저장 파일")
    if type(history["schema_version"]) is not int or history["schema_version"] != 1:
        raise ValueError("저장 파일의 schema_version은 정수 1이어야 합니다.")
    if not isinstance(history["batches"], list):
        raise ValueError("저장 파일의 batches는 목록이어야 합니다.")

    seen = set()
    for batch in history["batches"]:
        validate(batch)
        batch_id = batch["batch_id"]
        if batch_id in seen:
            raise ValueError(f"저장 파일에 같은 묶음 번호가 두 번 있습니다: {batch_id}")
        seen.add(batch_id)
    return history


def write_store(path, history):
    draft = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                dir=path.parent, delete=False) as output:
            draft = Path(output.name)
            json.dump(history, output, ensure_ascii=False, indent=2)
            output.write("\n")
            output.flush()
            os.fsync(output.fileno())
        draft.replace(path)
    finally:
        if draft is not None:
            draft.unlink(missing_ok=True)


def import_batch(path, data):
    path = path.resolve()
    batch_id = data["batch_id"]
    # Serialize writers from reading the existing file through replacing it.
    # Closing the handle releases the operating system lock.
    with path.with_name(f".{path.name}.lock").open("ab") as lock:
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise ValueError("다른 저장 작업이 진행 중입니다. 잠시 후 다시 실행하세요.") from error

        history = read_store(path) if path.exists() else {"schema_version": 1, "batches": []}
        for existing in history["batches"]:
            if existing["batch_id"] == batch_id:
                if existing != data:
                    raise ValueError(f"{batch_id}는 이미 저장되었습니다. 수정한 묶음에는 새 batch_id를 부여하세요.")
                return {"batch_id": batch_id, "added": 0, "duplicate": True}
        history["batches"].append(data)
        write_store(path, history)
    return {"batch_id": batch_id, "added": len(data["requirements"]), "duplicate": False}


def get_requirements(path, requirement_id=None):
    if not path.is_file():
        raise ValueError("저장 파일이 아직 없습니다. 먼저 import 명령을 실행하세요.")
    batches = read_store(path)["batches"]
    entries = [{"batch_id": batch["batch_id"], **entry} for batch in batches for entry in batch["requirements"]]
    if requirement_id is not None:
        return [entry for entry in entries if entry["id"] == requirement_id]
    latest = {entry["id"]: entry for entry in entries}
    return [latest[id_] for id_ in sorted(latest)]


def print_result(entries):
    if not entries:
        print("저장된 요구 사항이 없습니다.")
    for item in entries:
        print(f'{item["id"]} · {item["title"]} · {STATUSES[item["status"]]} · {PRIORITIES[item["priority"]]}')
        print(f'  {item["statement"]}')
        print(f'  저장 묶음 {item["batch_id"]} · 근거 {len(item["evidence"])}건')
        for evidence in item["evidence"]:
            print(f'  {evidence["file"]}  {evidence["locator"]}')
        if item["uncertainty"]:
            print(f'  확인할 점  {item["uncertainty"]}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, description in [("import", "검토한 JSON 저장"), ("list", "요구별 최신 기록"), ("history", "한 요구의 변경 이력")]:
        command = commands.add_parser(name, help=description)
        command.add_argument("--file", type=Path, default=Path("요구이력.json"), help="누적 JSON 파일 경로")
        command.add_argument("--json", action="store_true", help="결과를 JSON으로 출력")
        if name == "import":
            command.add_argument("input", type=Path, help="검토한 JSON 파일")
        if name == "history":
            command.add_argument("id", help="요구 번호 (예: REQ-04)")
    args = parser.parse_args()

    try:
        if args.command == "import":
            result = import_batch(args.file, validate(load_json(args.input)))
            if args.json:
                print(json.dumps(result, ensure_ascii=False, indent=2))
            elif result["duplicate"]:
                print(f'{result["batch_id"]} · 이미 저장한 묶음입니다.')
            else:
                print(f'{result["batch_id"]} · 요구 사항 {result["added"]}건을 저장했습니다.')
        else:
            result = get_requirements(args.file, getattr(args, "id", None))
            if args.json:
                print(json.dumps(result, ensure_ascii=False, indent=2))
            else:
                print_result(result)
    except (OSError, ValueError) as error:
        parser.exit(1, f"요구 이력: {error}\n")


if __name__ == "__main__":
    main()
