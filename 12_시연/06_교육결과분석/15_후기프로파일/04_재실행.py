"""팀장 교육 후기의 KOTE 다중 라벨 집계와 E5 임베딩 군집 재현."""

# HRD_KOREAN_TABLE_IO_BEGIN
# 한글 CSV 항목명은 입출력 경계에서 코드 내부 키로 대응합니다.
from pathlib import Path as _HrdPath
import importlib.util as _hrd_importlib
_hrd_helper_path = next((p / "12_시연/08_실습공통/표입출력.py"
                         for p in _HrdPath(__file__).resolve().parents
                         if (p / "12_시연/08_실습공통/표입출력.py").is_file()), None)
if _hrd_helper_path is None:
    raise FileNotFoundError("저장소의 12_시연/08_실습공통/표입출력.py 파일이 필요합니다.")
_hrd_spec = _hrd_importlib.spec_from_file_location("_hrd_table_io", _hrd_helper_path)
_hrd_table_io = _hrd_importlib.module_from_spec(_hrd_spec)
_hrd_spec.loader.exec_module(_hrd_table_io)
_hrd_dict_reader = _hrd_table_io._hrd_dict_reader
_hrd_dict_writer = _hrd_table_io._hrd_dict_writer
_hrd_writer = _hrd_table_io._hrd_writer
_hrd_read_csv = _hrd_table_io._hrd_read_csv
_hrd_to_csv = _hrd_table_io._hrd_to_csv

# HRD_KOREAN_TABLE_IO_END

import argparse
import csv
import hashlib
import json
import math
import shutil
import filecmp
import re
import sys
from collections import Counter, defaultdict
from importlib import import_module
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
DEFAULT_SURVEY = ROOT.parent / "02_준비자료/02_교육후_설문.csv"
FEATURES = "05_문장별모델값.json"
COURSE = "과정01"
THRESHOLD = 0.4

# 해석은 해당 고유 문장 집합을 사람이 검토한 예시. 구성 변경 시 재검토.
CARDS = {
    "c35c195e52d5576c5fb5e87e6a4d40aa6c7a3ac0a9c7676aa915d6b1b8f2c292": dict(
        name="업무 절차·양식 확인",
        interpretation="자료를 모으는 순서와 초안을 원본에 대조하는 법을 짚은 후기입니다. 양식을 확인했다고만 답한 사람도 있어 실제로 써 보았는지는 따로 확인해야 합니다.",
        action="후속 과제에 원본과 초안을 대조한 예시, 작업 순서표 제공",
        owner="과정설계 담당", indicator="30일 후 제출 과제 가운데 원본 대조 기록이 있는 과제의 비율",
    ),
    "fa1fd6bc4c21caf17e1ccc22fe5753f93c648abfdde663a6a03f8a348ff2cce4": dict(
        name="실습·현업 적용에 대한 기대와 제약",
        interpretation="초안 작성과 측정 기준에 기대를 보인 후기도 있고, 오류 검토 연습이나 자료 접근, 시험할 시간을 요청한 후기도 있습니다. 같은 묶음 안에서도 필요한 지원은 의견마다 다릅니다.",
        action="실습 중 초안 오류를 확인할 시간 배정, 팀별 시험 일정과 자료 접근 권한 사전 협의",
        owner="운영 담당·현업 팀장", indicator="30일 후 실험 예정 팀 가운데 시험 시간과 자료 접근 권한을 모두 확보한 팀의 비율",
    ),
}


def read_survey(source):
    with source.open(encoding="utf-8-sig", newline="") as f:
        rows = list(_hrd_dict_reader(f))
    ids = [r["response_id"] for r in rows]
    if not rows or len(set(ids)) != len(ids) or any(not x for x in ids):
        raise ValueError("응답 ID 비어 있음 또는 중복")
    if any(r["course_id"] != COURSE or r["is_synthetic"] != "1" for r in rows):
        raise ValueError("2027년 팀장 교육 실습용 데이터가 필요합니다.")
    by_text = defaultdict(list)
    for row in rows:
        t = row["comment"].strip()
        if t:
            by_text[t].append(row["response_id"])
    return rows, by_text


def validate_features(feat, texts):
    if texts != feat["texts"]:
        raise ValueError("현재 원문의 고유 문장·순서와 보관 모델 출력 불일치. --recompute 필요")
    labels, scores, vectors = feat["labels"], feat["emotions"], feat["embeddings"]
    if len(set(labels)) != 44 or "없음" not in labels:
        raise ValueError("KOTE 44개 라벨 확인 필요")
    if len(scores) != len(texts) or len(vectors) != len(texts):
        raise ValueError("모델 출력의 행 수 불일치")
    if any(len(row) != len(labels) or any(not (0 <= x <= 1) for x in row) for row in scores):
        raise ValueError("정서 출력의 차원 또는 점수 오류")
    if any(len(row) != 384 or not all(map(math.isfinite, row)) for row in vectors):
        raise ValueError("임베딩 출력의 차원 또는 값 오류")


def emotion_summary(feat, by_text, threshold):
    chosen = {}
    count = Counter()
    unique = Counter()
    multi = no_label = none_and_more = 0
    for t, scores in zip(feat["texts"], feat["emotions"]):
        tags = sorted(zip(feat["labels"], scores), key=lambda item: -item[1])
        tags = [(lab, score) for lab, score in tags if score >= threshold]
        chosen[t] = tags
        freq = len(by_text[t])
        for lab, _ in tags:
            count[lab] += freq
            unique[lab] += 1
        if not tags:
            no_label += freq
        if len(tags) > 1:
            multi += freq
            if any(lab == "없음" for lab, _ in tags):
                none_and_more += freq
    ordered = sorted(feat["labels"], key=lambda lab: (-count[lab], lab))
    return chosen, dict(threshold=threshold, n_unlabeled=no_label, n_multilabel=multi,
                        n_none_with_others=none_and_more,
                        top_labels=[dict(label=lab, n_responses=count[lab], n_unique=unique[lab])
                                    for lab in ordered if count[lab]])


def profiles(feat, by_text, groups, distances):
    texts = feat["texts"]
    output, lookup = [], {}
    for number, group in enumerate(groups, 1):
        representative = min(group, key=lambda i: sum(distances[i][j] for j in group if i != j))
        key = hashlib.sha256("\n".join(sorted(texts[i] for i in group)).encode()).hexdigest()
        card = CARDS.get(key, dict(name=f"원문 재검토 대상 {number}", interpretation="구성 변화에 따른 재검토",
                                   action="개별 원문 재판독", owner="평가 담당", indicator="후속 확인 필요"))
        group_id = f"G{number}"
        members = [dict(example_id=by_text[texts[i]][0], text=texts[i],
                        n_responses=len(by_text[texts[i]])) for i in group]
        output.append(dict(id=group_id, **card, n_unique=len(group),
                           n_responses=sum(x["n_responses"] for x in members),
                           representative_id=by_text[texts[representative]][0],
                           representative_text=texts[representative], members=members))
        for i in group:
            lookup[texts[i]] = (group_id, card["name"])
    return output, lookup


def dump_json(path, data, compact=False):
    options = dict(separators=(",", ":")) if compact else dict(indent=2)
    path.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, **options) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_SURVEY)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--recompute", action="store_true", help="로컬에서 고정 버전 모델을 재추론")
    parser.add_argument("--allow-download", action="store_true")
    parser.add_argument("--kote-cache")
    parser.add_argument("--embedding-cache")
    args = parser.parse_args()
    rows, by_text = read_survey(args.input)
    texts = list(by_text)
    source_hash = hashlib.sha256(args.input.read_bytes()).hexdigest()
    if args.recompute:
        feat = import_module("06_모델추론").infer(texts, args.kote_cache, args.embedding_cache, args.allow_download)
        feat["provenance"]["source_sha256"] = source_hash
    else:
        feat = json.loads((ROOT / FEATURES).read_text(encoding="utf-8"))
    if feat["provenance"].get("source_sha256") != source_hash:
        raise ValueError("원 설문 SHA-256과 모델 실행 기록 불일치. --recompute 필요")
    validate_features(feat, texts)
    distances, groups, cluster = import_module("07_군집비교").compare(feat["embeddings"])
    cards, group_by_text = profiles(feat, by_text, groups, distances)
    chosen, kote = emotion_summary(feat, by_text, THRESHOLD)
    kote["sensitivity"] = [emotion_summary(feat, by_text, t)[1] for t in (0.5, 0.6)]
    n_valid = sum(map(len, by_text.values()))
    summary = dict(course_id=COURSE, synthetic=True, n_total=len(rows), n_valid=n_valid,
                   n_unique=len(texts), n_missing=len(rows) - n_valid,
                   input_file=args.input.name, input_sha256=source_hash,
                   kote_model=feat["kote_model"], embedding_model=feat["embedding_model"],
                   provenance=feat["provenance"], kote=kote, clustering=cluster, profiles=cards)
    output = args.output
    output.mkdir(exist_ok=True, parents=True)
    language = (ROOT / "00_읽기안내.md").read_text(encoding="utf-8")
    prompt = re.search(r"```text\n(.+?)\n```", language, flags=re.S).group(1)
    powershell_match = re.search(r"```powershell\n(.+?)\n```", language, flags=re.S)
    if powershell_match is None:
        raise ValueError("00_읽기안내.md에 PowerShell 재실행 명령이 없습니다.")
    powershell = powershell_match.group(1)
    renderer = import_module("08_화면생성")
    survey_href = "../02_준비자료/02_교육후_설문.csv"
    if output.resolve() != ROOT:
        # 개인 결과 HTML의 코드·입력 파일 연결도 결과 폴더 안에서 유지합니다.
        survey_href = "02_교육후_설문.csv"
        for source, target in ((args.input, output / survey_href),
                               (ROOT / renderer.CLUSTER_FILE, output / renderer.CLUSTER_FILE),
                               (ROOT / renderer.EMBED_FILE, output / renderer.EMBED_FILE)):
            if source.resolve() != target.resolve():
                shutil.copyfile(source, target)
        if not args.recompute:
            shutil.copyfile(ROOT / FEATURES, output / FEATURES)
        runtime_copy = output / "12_Pyodide"
        runtime_copy.mkdir(exist_ok=True)
        for source in (ROOT / "12_Pyodide").iterdir():
            target = runtime_copy / source.name
            if not target.exists() or not filecmp.cmp(source, target, shallow=False):
                shutil.copy2(source, target)
    snippet = import_module("09_임베딩군집_스니펫")
    visualization = snippet.build_visualization(feat["embeddings"], by_text, groups, distances, cluster["silhouette"])
    (output / "16_후기군집_미리보기.svg").write_text(snippet.cluster_plot_svg(visualization), encoding="utf-8")
    report = renderer.render(summary, feat, by_text, prompt, powershell, survey_href,
                             visualization, snippet.response_label)
    dump_json(output / "02_분석요약.json", summary)
    if args.recompute:
        dump_json(output / FEATURES, feat, compact=True)
    with (output / "03_후기별결과.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = _hrd_writer(f)
        writer.writerow(["response_id", "comment", "status", "same_text_n", "cluster", "profile",
                         "kote_labels_at_0.4", "kote_scores_at_0.4"])
        for row in rows:
            t = row["comment"].strip()
            if t:
                tags = chosen[t]
                writer.writerow([row["response_id"], row["comment"], "분석", len(by_text[t]), *group_by_text[t],
                                 "|".join(x[0] for x in tags), "|".join(f"{x[1]:.6f}" for x in tags)])
            else:
                writer.writerow([row["response_id"], row["comment"], "무응답", "", "", "", "", ""])
    (output / "01_후기프로파일.html").write_text(report, encoding="utf-8")
    print(f"설문 {len(rows)} · 유효 {n_valid} · 고유 문장 {len(texts)} · k={cluster['k']} · 실루엣 {cluster['silhouette']:.4f}")


if __name__ == "__main__":
    main()
