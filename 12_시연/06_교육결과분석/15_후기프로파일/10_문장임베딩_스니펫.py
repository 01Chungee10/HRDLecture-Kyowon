"""반응설문 CSV에서 한국어 후기의 E5 문장 임베딩을 계산합니다."""

# HRD_KOREAN_TABLE_IO_BEGIN
import csv as _hrd_csv
_HRD_INTERNAL = {'응답번호': 'response_id', '주관식의견': 'comment'}

def _hrd_dict_reader(*args, **kwargs):
    reader = _hrd_csv.DictReader(*args, **kwargs)
    reader.fieldnames = [_HRD_INTERNAL.get(k, k) for k in (reader.fieldnames or [])]
    return reader

# HRD_KOREAN_TABLE_IO_END

import csv
import hashlib
import json
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

import torch
from torch.nn import functional as F
from transformers import AutoModel, AutoTokenizer

model_id = "intfloat/multilingual-e5-small"
revision = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
# 처음 모델을 받을 때 터미널은 --download-model 추가, 노트북은 아래 값을 True로 변경.
allow_download = "--download-model" in sys.argv[1:]

# 저장소에서 실행하거나, 설문 CSV를 노트북·터미널의 작업 폴더에 둡니다.
here = Path.cwd()
survey_name = "02_교육후_설문.csv"
relative_survey = Path("12_시연/06_교육결과분석/02_준비자료") / survey_name
root = next((p for p in (here, *here.parents) if (p / relative_survey).is_file()), None)
survey = root / relative_survey if root else here / survey_name
output = (root / "08_실습산출물/05_AX시연" if root else here) / "후기군집실습"
with survey.open(encoding="utf-8-sig", newline="") as f:
    comments = [row["comment"].strip() for row in _hrd_dict_reader(f)]
texts = list(dict.fromkeys(comment for comment in comments if comment))
if not texts:
    raise ValueError("임베딩할 후기 문장이 없습니다.")

# 모델은 로컬 CPU에서 실행합니다. 각 문장에 query: 접두사를 붙입니다.
options = dict(revision=revision, local_files_only=not allow_download)
tokenizer = AutoTokenizer.from_pretrained(model_id, **options)
model = AutoModel.from_pretrained(model_id, **options).to("cpu").float().eval()
torch.set_num_threads(2)
embeddings = []
with torch.inference_mode():
    for start in range(0, len(texts), 16):
        batch = ["query: " + text for text in texts[start:start + 16]]
        tokens = tokenizer(batch, padding=True, truncation=True, max_length=512, return_tensors="pt")
        hidden = model(**tokens).last_hidden_state
        mask = tokens["attention_mask"]
        summed = hidden.masked_fill(~mask[..., None].bool(), 0.0).sum(dim=1)
        averaged = summed / mask.sum(dim=1, keepdim=True)
        embeddings.extend(F.normalize(averaged, p=2, dim=1).tolist())

# 군집 스니펫이 읽을 JSON을 저장합니다.
result = {
    "texts": texts, "embeddings": embeddings, "embedding_model": model_id,
    "provenance": {"embedding_revision": revision,
                   "source_sha256": hashlib.sha256(survey.read_bytes()).hexdigest()},
}
output.mkdir(parents=True, exist_ok=True)
destination = output / "내_문장임베딩.json"
with NamedTemporaryFile(mode="w", encoding="utf-8", dir=output, delete=False) as temp:
    json.dump(result, temp, ensure_ascii=False, allow_nan=False)
Path(temp.name).replace(destination)
print(f"고유 {len(texts)}문장 × {len(embeddings[0])}차원 → {destination}")
