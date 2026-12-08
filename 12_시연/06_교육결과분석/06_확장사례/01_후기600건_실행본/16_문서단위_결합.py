"""Join observed covariates and real KOTE/STM output by document ID only."""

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
import csv
import json
from collections import defaultdict

ROOT=Path(__file__).resolve().parent
def read_csv(p):
    with p.open(encoding="utf-8-sig",newline="") as f:return list(_hrd_dict_reader(f))

def main():
    source=read_csv(ROOT/"02_교육후기.csv")
    kote=json.loads((ROOT/"07_실행결과/01_KOTE/01_KOTE_문서별결과.json").read_text())
    stm=read_csv(ROOT/"07_실행결과/02_STM/03_문서별토픽비중.csv")
    ka={r['document_id']:r for r in kote};sa={r['document_id']:r for r in stm}
    ids={r['document_id'] for r in source}
    assert len(ka)==len(kote)==600 and len(sa)==len(stm)==600
    assert ids==set(ka)==set(sa),"공변량/모형 결과의 문서 ID가 일치하지 않습니다."
    rows=[]
    for r in source:
        sid=r['document_id'];k=ka[sid];s=sa[sid]
        row={x:r[x] for x in ['document_id','respondent_id','course_id','role_pre','prior_ai_experience_pre','tenure_years_pre']}
        row.update({"emotion_anticipation_score":k['all_scores']['기대감'],
                    "emotion_anxiety_worry_score":k['all_scores']['불안/걱정'],
                    "emotion_complaint_score":k['all_scores']['불평/불만'],
                    "emotion_no_emotion_score":k['all_scores']['없음']})
        # write.csv() names the four unnamed theta columns 1,2,3,4.
        topics=[key for key in s if key not in ['document_id','role_pre','prior_ai_experience_pre']]
        assert len(topics)==4
        row.update({f'topic_{i+1}_proportion':float(s[key]) for i,key in enumerate(topics)})
        rows.append(row)
    out=ROOT/"07_실행결과/05_결합검토";out.mkdir(exist_ok=True)
    with (out/'01_문서별_정서토픽공변량.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=_hrd_dict_writer(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    groups=defaultdict(list)
    for r in rows:groups[(r['role_pre'],r['prior_ai_experience_pre'])].append(r)
    group_rows=[]
    for (role,exp),items in sorted(groups.items()):
        entry={'role_pre':role,'prior_ai_experience_pre':int(exp),'documents':len(items)}
        for key in rows[0]:
            if key.startswith(('emotion_','topic_')):entry['mean_'+key]=sum(float(x[key]) for x in items)/len(items)
        group_rows.append(entry)
    (out/'02_집단별_기술요약.json').write_text(json.dumps({'status':'executed','documents':600,'groups':group_rows,
      'interpretation':'같은 문서의 모형 점수·토픽 비중과 사전 공변량을 연결한 기술 요약. 교란 통제·표준오차·인과추론 없음.',
      'unrelated_240_leader_data_joined':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Joined 600 documents by exact ID; 4 role × prior-experience groups. No join to leader dataset.')

if __name__=='__main__':main()
