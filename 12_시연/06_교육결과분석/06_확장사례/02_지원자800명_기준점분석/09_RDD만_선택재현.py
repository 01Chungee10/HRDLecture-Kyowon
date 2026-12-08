#!/usr/bin/env python3
"""Optional RDD-only rerun. Uses archived original rd_fit unchanged; not run during copy."""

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

from pathlib import Path
import argparse, importlib.util, json, hashlib, datetime
import pandas as pd
HERE=Path(__file__).resolve().parent
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",type=Path,default=HERE/"03_RDD_실습자료.csv")
    ap.add_argument("--output-dir",type=Path,required=True)
    a=ap.parse_args();out=a.output_dir.resolve()
    if out==HERE or out==HERE/"08_결과" or out.exists() and any(out.iterdir()):
        raise SystemExit("새 비어 있는 결과 폴더를 지정하세요. 보관된 원본 결과를 덮어쓰지 않습니다.")
    spec=importlib.util.spec_from_file_location("archived_quant",HERE/"01_계량평가_실행.py")
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    d=_hrd_read_csv(a.input,encoding="utf-8-sig")
    assert len(d)==800 and d.person_id.is_unique
    assert d.scenario_id.eq("SYN_RDD_LEADER_2027_DEMO_01").all()
    assert d.assigned.eq((d.need_score>=60).astype(int)).all() and d.participated.eq(d.assigned).all()
    rows=[]
    for width in [8,12,16]:
        sample,fit=module.rd_fit(d,width)
        rows.append(dict(bandwidth=width,n=len(sample),n_left=int((sample.assigned==0).sum()),
             n_right=int((sample.assigned==1).sum()),estimate=float(fit["coef"][1]),
             se_hc3=float(fit["se"][1]),ci_low=float(fit["low"][1]),ci_high=float(fit["high"][1]),
             inference=fit["inference"]))
    out.mkdir(parents=True,exist_ok=True)
    _hrd_to_csv(pd.DataFrame(rows), out/"RDD_재실행.csv",index=False,encoding="utf-8-sig")
    record=dict(status="new_optional_rerun",scenario_id="SYN_RDD_LEADER_2027_DEMO_01",
        time_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        input_sha256=hashlib.sha256(a.input.read_bytes()).hexdigest(),
        original_code_sha256=hashlib.sha256((HERE/"01_계량평가_실행.py").read_bytes()).hexdigest(),
        unchanged_original_function="rd_fit",AX240_join_allowed=False,results=rows)
    (out/"실행기록.json").write_text(json.dumps(record,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(record,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
