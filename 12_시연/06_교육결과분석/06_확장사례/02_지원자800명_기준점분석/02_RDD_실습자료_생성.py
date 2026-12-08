#!/usr/bin/env python3
"""A separate, reproducible sharp-RD teaching cohort. No real people or forecasts."""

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
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20261209
N = 800
SCENARIO = "SYN_RDD_LEADER_2027_DEMO_01"


def generate():
    rng = np.random.default_rng(SEED)
    need = rng.uniform(30, 90, N)
    x = need - 60
    tenure = np.clip(5.0 + 0.025 * x + rng.normal(0, 2.0, N), 0.3, 18)
    baseline = 63 - 0.22 * x + 0.32 * tenure + rng.normal(0, 6.0, N)
    assigned = (need >= 60).astype(int)
    # Smooth counterfactual mean, a constant teaching jump, and independent noise.
    # This known simulation parameter is not an analysis input column.
    followup = 62 - 0.18 * x + 0.28 * tenure + 4.0 * assigned + rng.normal(0, 6.5, N)
    return pd.DataFrame({
        "is_synthetic": True, "scenario_id": SCENARIO,
        "person_id": [f"RD{i:04}" for i in range(1, N + 1)],
        "baseline_date": "2027-07-01", "followup_date": "2027-11-01",
        "need_score": need, "assignment_cutoff": 60.0,
        "assigned": assigned, "participated": assigned,
        "tenure_years_pre": tenure, "behavior_score_pre": baseline,
        "behavior_score_post": followup,
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--replace", action="store_true")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    target = args.output_dir / "03_RDD_실습자료.csv"
    if target.exists() and not args.replace:
        raise SystemExit("이미 파일이 있어요. 새 폴더 또는 --replace를 지정해 주세요.")
    data = generate()
    assert data.person_id.is_unique and data.assigned.eq(data.participated).all()
    assert data.behavior_score_pre.between(0, 100).all() and data.behavior_score_post.between(0, 100).all()
    _hrd_to_csv(data, target, index=False, encoding="utf-8-sig", float_format="%.10f", lineterminator="\n")
    metadata = {
        "is_synthetic": True, "scenario_id": SCENARIO, "seed": SEED, "n": N,
        "generator": Path(__file__).name,
        "generator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "data_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        "assignment": "need_score >= 60; perfect compliance; no other cutoff intervention",
        "running_variable_distribution": "Uniform(30,90), unrounded continuous score",
        "instructor_known_simulated_jump": 4.0,
        "instructor_parameter_usage": "generation only; not read by the analysis estimator",
        "mean_baseline": "63 - 0.22*(need-60) + 0.32*tenure",
        "mean_followup": "62 - 0.18*(need-60) + 0.28*tenure + 4*assigned",
        "independent_normal_noise_sd": {"baseline": 6.0, "followup": 6.5},
        "predeclared_bandwidths": [8, 12, 16], "primary_bandwidth": 12,
        "relationship_to_240_leader_case": "independent alternative assignment scenario; do not join IDs or pool results",
    }
    (args.output_dir / "10_RDD_생성기록.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"RDD 가상 자료 {len(data)}명 생성: {target}")


if __name__ == "__main__":
    main()
