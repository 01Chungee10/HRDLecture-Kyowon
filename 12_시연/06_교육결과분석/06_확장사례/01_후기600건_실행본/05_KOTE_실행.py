"""Run the author's KOTE classifier, with pinned model revision.

Default is offline. Download requires --allow-download. No remote code is used.
Emotion scores are sigmoid scores; they are not a satisfaction or accuracy rate.
"""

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
import argparse
import csv
import hashlib
import importlib.metadata
import json
import time
from collections import Counter

ROOT = Path(__file__).resolve().parent
MODEL = "searle-j/kote_for_easygoing_people"
REVISION = "0d493bc0cbd30923751a1ae7aa34ccfbee08b88d"

def run(args):
    import torch
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    if tuple(int(x) for x in torch.__version__.split("+")[0].split(".")[:2]) < (2, 6):
        raise RuntimeError("이 .bin 체크포인트는 torch 2.6 이상 환경에서만 실행합니다.")
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    start=time.time()
    source = Path(args.input)
    with source.open(encoding="utf-8-sig", newline="") as f:
        rows=list(_hrd_dict_reader(f))
    if args.limit: rows=rows[:args.limit]
    assert rows and all(r.get("document_id") and r.get("text","").strip() for r in rows)
    assert len({r["document_id"] for r in rows})==len(rows)
    kwargs=dict(revision=REVISION, trust_remote_code=False,
                local_files_only=not args.allow_download, cache_dir=args.cache_dir)
    tokenizer=AutoTokenizer.from_pretrained(MODEL,**kwargs)
    model=AutoModelForSequenceClassification.from_pretrained(MODEL,**kwargs)
    assert model.config.num_labels==44, "예상 KOTE 출력 44개와 다릅니다."
    model.eval()
    device="mps" if args.device=="auto" and torch.backends.mps.is_available() else args.device
    if device=="auto":device="cpu"
    model=model.to(device)
    labels=[model.config.id2label[i] for i in range(44)]
    assert "없음" in labels
    torch.manual_seed(20261201)
    scores=[]
    overlong=0
    with torch.inference_mode():
        for offset in range(0,len(rows),args.batch_size):
            batch=rows[offset:offset+args.batch_size]
            texts=[r["text"] for r in batch]
            raw_lengths=[len(tokenizer(x,truncation=False)["input_ids"]) for x in texts]
            overlong+=sum(x>512 for x in raw_lengths)
            encoded=tokenizer(texts,padding=True,truncation=True,max_length=512,return_tensors="pt")
            encoded={k:v.to(device) for k,v in encoded.items()}
            probs=torch.sigmoid(model(**encoded).logits).cpu().numpy()
            for row, ps in zip(batch,probs):
                ordered=sorted(zip(labels,map(float,ps)),key=lambda x:x[1],reverse=True)
                selected=[label for label,p in ordered if p>=args.threshold]
                scores.append({"document_id":row["document_id"],"text":row["text"],
                  "selected_emotions":selected,"top_three":[{"label":l,"score":round(p,6)} for l,p in ordered[:3]],
                  "all_scores":{l:round(float(p),7) for l,p in zip(labels,ps)},
                  "review_note":"임계값 이상 라벨 없음: 판단 유보" if not selected else "원문 대조 필요"})
            print(f"KOTE {min(offset+len(batch),len(rows))}/{len(rows)}",flush=True)
    counts=Counter(l for r in scores for l in r["selected_emotions"])
    with (out/"01_KOTE_문서별결과.json").open("w",encoding="utf-8") as f:
        json.dump(scores,f,ensure_ascii=False,indent=2)
    with (out/"02_KOTE_감정별집계.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=_hrd_writer(f);w.writerow(["emotion_label","documents_at_or_above_threshold","denominator","threshold"])
        w.writerows((l,counts[l],len(rows),args.threshold) for l in labels)
    summary={"status":"executed","model":MODEL,"revision":REVISION,"documents":len(rows),
      "input_file":source.name,"input_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
      "threshold":args.threshold,"activation":"sigmoid (multi-label)","labels":labels,
      "not_a_satisfaction_score":True,"threshold_is_demo_setting_not_validated_cutoff":True,
      "domain_validation":"not performed; synthetic training feedback differs from online comments",
      "long_texts_truncated_at_512_tokens":overlong,"device":device,
      "elapsed_seconds":round(time.time()-start,2),
      "versions":{n:importlib.metadata.version(n) for n in ["torch","transformers","numpy"]},
      "top_emotions":[{"label":l,"documents":n} for l,n in counts.most_common(8)],
      "no_label_documents":sum(not x["selected_emotions"] for x in scores),
      "multiple_label_documents":sum(len(x["selected_emotions"])>1 for x in scores)}
    (out/"03_KOTE_실행요약.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",default=str(ROOT/"02_교육후기.csv"))
    p.add_argument("--output",default=str(ROOT/"07_실행결과"/"01_KOTE"))
    p.add_argument("--cache-dir",default=None)
    p.add_argument("--allow-download",action="store_true")
    p.add_argument("--threshold",type=float,default=0.4)
    p.add_argument("--batch-size",type=int,default=16)
    p.add_argument("--limit",type=int,default=0)
    p.add_argument("--device",choices=["auto","cpu","mps"],default="auto")
    args=p.parse_args()
    if not 0<args.threshold<1: p.error("threshold must be between 0 and 1")
    if args.batch_size<1 or args.limit<0: p.error("invalid batch size or limit")
    run(args)

if __name__=="__main__":main()
