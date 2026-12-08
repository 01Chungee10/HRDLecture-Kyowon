"""Create a separate, seeded synthetic Korean training-feedback corpus.

No model scores, latent topics, or real people are used as observations.
The token column is extracted from text with an explicit teaching dictionary.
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
import csv
import hashlib
import json
import random
import re
from collections import Counter

ROOT = Path(__file__).resolve().parent
SEED = 20261201
N = 600
COURSE = "SYN_TEXT_REVIEW_2027_V1"

# The dictionary is intentionally small and inspectable. These are observed
# lexical matches, not gold topic assignments or Korean morphological analysis.
LEXICON = {
    "현업": "현업|실무|업무", "적용": "적용|활용", "전이": "전이|배운 내용을",
    "관리자": "관리자|상사|팀장", "지원": "지원|허용|도와", "코칭": "코칭",
    "피드백": "피드백", "면담": "면담", "부하": "팀원|부하", "행동": "행동",
    "기회": "기회", "시간": "시간", "목표": "목표", "지표": "지표",
    "사례": "사례", "과제": "과제", "반복": "반복", "연습": "연습|실습",
    "속도": "속도|빠르|빨라|천천히", "기초": "기초|처음|초보", "용어": "용어",
    "설명": "설명", "단계": "단계|순서", "화면": "화면", "복습": "복습",
    "예시": "예시", "녹화": "녹화", "질문": "질문|물어", "이해": "이해",
    "접속": "접속|로그인", "권한": "권한", "보안": "보안|기밀", "자료": "자료",
    "계정": "계정", "안내": "안내", "설치": "설치", "저장": "저장",
    "공유": "공유", "오류": "오류|에러", "브라우저": "브라우저", "인터넷": "인터넷",
    "토론": "토론|토의", "동료": "동료", "역할극": "역할극", "관찰": "관찰",
    "평가": "평가", "기준": "기준", "수정": "수정", "시도": "시도",
    "정답": "정답", "선택": "선택", "비교": "비교", "협업": "협업",
    "보고서": "보고서", "회의": "회의", "고객": "고객", "현장": "현장",
    "생산": "생산", "품질": "품질", "기획": "기획", "체크리스트": "체크리스트",
}

SENTENCES = {
    "transfer": [
        "현업에서 바로 적용할 코칭 과제를 정해 보니 배운 내용을 어디에 쓸지 보였습니다.",
        "팀원과 면담할 때 관찰한 행동을 먼저 설명하는 연습이 도움이 됐습니다.",
        "교육 뒤에 관리자와 적용 목표를 합의하는 시간이 있으면 좋겠습니다.",
        "상사가 연습할 기회를 주고 피드백을 해 주어야 현업 적용이 이어질 것 같습니다.",
        "팀장 코칭 내용을 업무 지표와 연결하는 사례를 더 보고 싶습니다.",
        "실무에서 작은 행동을 반복하고 다음 면담에서 점검하는 방법을 알게 됐습니다.",
        "업무가 바쁠 때도 적용할 수 있도록 짧은 체크리스트와 관리자 지원이 필요합니다.",
        "배운 내용을 팀원에게 설명해 보고 적용 결과를 공유할 계획입니다.",
        "현업 과제의 목표는 정했지만 실행 시간을 확보할 수 있을지 모르겠습니다.",
        "교육에서 배운 코칭을 업무에 적용하려면 부하와 연습할 기회가 더 필요합니다.",
    ],
    "pace": [
        "처음 듣는 용어가 많아서 기초 설명을 천천히 다시 듣고 싶습니다.",
        "화면에서 누르는 순서를 한 단계씩 보여 주니 이해하기 편했습니다.",
        "설명 속도가 빠른 구간은 녹화로 복습하고 질문을 남길 수 있으면 좋겠습니다.",
        "예시 하나를 끝까지 따라 하는 연습 덕분에 처음보다 흐름이 이해됐습니다.",
        "기초 용어 설명과 실습 화면을 함께 보면 다음 단계를 찾기 쉬울 것 같습니다.",
        "강사의 설명을 듣는 동안 실습도 하려니 시간이 부족했습니다.",
        "이미 아는 예시는 짧게 보고 새로운 과제를 연습하는 시간을 늘리고 싶습니다.",
        "초보자가 물어볼 시간을 중간에 두고 단계별 결과 화면을 보여 주면 좋겠습니다.",
        "복습 자료에 용어 설명과 예시가 있어 혼자서도 순서를 확인할 수 있었습니다.",
        "실습을 반복해 보니 이해됐지만 다음 단계로 넘어가는 속도는 조금 빨랐습니다.",
    ],
    "access": [
        "사내 계정의 접속 권한을 미리 확인하는 안내가 필요했습니다.",
        "보안 기준 때문에 어떤 자료를 공유해도 되는지 먼저 알고 싶습니다.",
        "브라우저에서 로그인 오류가 나서 실습을 따라 하는 시간이 줄었습니다.",
        "설치 없이 접속해서 자료를 보고 질문을 남길 수 있어 편했습니다.",
        "계정과 저장 위치를 한 번에 안내해 주니 자료를 다시 찾기 쉬웠습니다.",
        "현장에서 인터넷 접속이 끊겨도 사용할 수 있는 자료가 있으면 좋겠습니다.",
        "공유 페이지의 권한과 보안 설정을 담당자가 먼저 확인해 주면 좋겠습니다.",
        "기밀 자료를 올리지 않고 가상 자료로 연습하는 기준이 명확해서 안심됐습니다.",
        "설치 오류를 해결하는 안내와 계정 접속 점검 시간이 더 필요합니다.",
        "실습 결과를 저장한 뒤 공유하는 순서가 단순해서 다시 해 볼 수 있겠습니다.",
    ],
    "practice": [
        "동료와 역할극을 하고 피드백을 주고받으니 행동을 수정할 곳이 보였습니다.",
        "정답을 바로 보여 주기 전에 제가 선택한 이유를 토론하는 시간이 좋았습니다.",
        "관찰 기준을 보고 동료의 면담을 평가하니 설명만 들을 때보다 기억에 남았습니다.",
        "작은 과제를 시도하고 피드백을 받아 다시 수정하는 연습을 더 하고 싶습니다.",
        "역할극의 좋은 예와 아쉬운 예를 비교하면 평가 기준을 이해하기 쉬울 것 같습니다.",
        "동료들과 사례를 토의하면서 같은 상황에서도 선택이 다를 수 있다는 걸 알았습니다.",
        "협업 과제에서 각자 관찰한 행동을 공유하고 수정 의견을 듣는 과정이 유익했습니다.",
        "강사의 정답과 제 결과를 비교한 뒤 다시 시도할 시간이 부족했습니다.",
        "평가 기준이 분명해서 동료에게 어떤 피드백을 주어야 할지 알 수 있었습니다.",
        "실무 사례로 역할극을 여러 번 하면 현업에서 행동을 바꾸는 데 도움이 될 것 같습니다.",
    ],
}

EMOTION_ENDINGS = [
    ("설명을 듣고 나니 다시 해 볼 수 있겠다는 기대가 생겼습니다.", "기대 표현"),
    ("도와주셔서 고마웠고 결과를 완성하니 뿌듯했습니다.", "고마움·뿌듯함 표현"),
    ("내용은 유익했지만 혼자서 적용할 때 막힐까 봐 걱정됩니다.", "유익함·걱정 혼합"),
    ("다음 일정과 자료 위치를 확인했습니다.", "감정이 뚜렷하지 않은 정보 전달"),
    ("기다리는 시간이 길어서 답답했고 조금 지쳤습니다.", "불만·피로 표현"),
    ("할 수 있을 것 같아 즐거웠지만 아직은 조금 부담스럽습니다.", "즐거움·부담 혼합"),
    ("짧은 시간에 새롭게 알게 된 것이 있어 흥미로웠습니다.", "관심·깨달음 표현"),
    ("다음 교육에서는 이 부분이 달라지면 좋겠습니다.", "개선 요청·감정 판단 유보"),
]

def tokenize(text):
    counts = []
    for token, expression in LEXICON.items():
        counts.extend([token] * len(re.findall(expression, text)))
    return " ".join(counts)

def main():
    rng = random.Random(SEED)
    rows = []
    for i in range(N):
        role = rng.choice(["frontline", "office"])
        experience = int(rng.random() < (0.42 if role == "frontline" else 0.60))
        tenure = round(rng.uniform(1, 18), 1)
        weights = [0.28, 0.30 if not experience else 0.14,
                   0.26 if role == "frontline" else 0.15,
                   0.30 if experience else 0.16]
        themes = rng.choices(list(SENTENCES), weights=weights, k=3)
        parts = []
        for t in themes:
            choices = [x for x in SENTENCES[t] if x not in parts]
            parts.append(rng.choice(choices))
        if role == "frontline":
            parts.append(rng.choice(["생산 현장의 품질 사례도 함께 다루면 좋겠습니다.", "현장 회의에서 쓸 수 있는 예시를 찾고 있습니다."]))
        else:
            parts.append(rng.choice(["기획 보고서에 적용할 예시도 함께 다루면 좋겠습니다.", "고객 회의에서 쓸 수 있는 예시를 찾고 있습니다."]))
        ending, design_intent = rng.choice(EMOTION_ENDINGS)
        text = " ".join(parts + [ending])
        rows.append({
            "document_id": f"SYN_TXT_{i+1:04d}",
            "respondent_id": f"SYN_TEXT_PERSON_{i+1:04d}",
            "course_id": COURSE,
            "is_synthetic": 1,
            "role_pre": role,
            "prior_ai_experience_pre": experience,
            "tenure_years_pre": tenure,
            "covariate_measured_at": "2027-07-20",
            "feedback_at": "2027-08-08",
            "rater_type": "participant_self_feedback",
            "text": text,
            "tokens": tokenize(text),
        })
    out = ROOT / "02_교육후기.csv"
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        w = _hrd_dict_writer(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    with (ROOT / "03_전처리사전.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = _hrd_writer(f); w.writerow(["token", "regex_observed_in_text"])
        w.writerows(LEXICON.items())
    examples = [
        ("SYN_EMO_01", "도와주셔서 고맙습니다. 혼자서도 다시 해 볼 수 있을 것 같아 기대됩니다.", "고마움·기대 표현"),
        ("SYN_EMO_02", "내용은 유익했지만 실제 업무에 적용할 시간이 없어 걱정됩니다.", "유익함·걱정 혼합"),
        ("SYN_EMO_03", "계정 접속 오류가 반복되어 실습을 못 하니 답답하고 지쳤습니다.", "불만·피로 표현"),
        ("SYN_EMO_04", "교육은 오전 9시에 시작했고 자료는 게시판에서 받았습니다.", "정보 전달"),
        ("SYN_EMO_05", "동료에게 피드백을 받아 결과를 수정하고 나니 뿌듯했습니다.", "뿌듯함 표현"),
        ("SYN_EMO_06", "이 정도 설명이면 누구나 알겠네요. 저는 여전히 어디를 눌러야 할지 모르겠습니다.", "반어 가능성·불만"),
        ("SYN_EMO_07", "결과를 보니 신기하고 즐거웠지만 실제 자료를 올리는 건 부담됩니다.", "관심·즐거움·부담 혼합"),
        ("SYN_EMO_08", "다음 교육에서는 천천히 설명해 주시면 좋겠습니다.", "개선 요청·감정 판단 유보"),
    ]
    with (ROOT / "04_감정검토_예문.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w=_hrd_writer(f); w.writerow(["document_id","text","author_intended_reading_not_gold_label"]);w.writerows(examples)
    summary = {
        "status":"synthetic_data_generated", "seed":SEED, "documents":N,
        "course_id":COURSE, "one_document_per_respondent":True,
        "independent_of_240_leader_dataset":True,
        "input_sha256":hashlib.sha256(out.read_bytes()).hexdigest(),
        "role_counts":dict(Counter(x["role_pre"] for x in rows)),
        "experience_counts":dict(Counter(str(x["prior_ai_experience_pre"]) for x in rows)),
        "tokenizer":"03_전처리사전.csv의 관측 문자열 정규식 매칭.",
        "generation_note":"직무·사전 경험에 따라 문장 선택 확률을 다르게 설계한 교육용 가상 코퍼스.",
        "emotion_note":"검토 예문의 작성 의도. 원문과 모형 결과를 대조할 때 참고.",
        "lexicon_size":len(LEXICON),
        "token_count_min":min(len(x["tokens"].split()) for x in rows),
        "token_count_max":max(len(x["tokens"].split()) for x in rows),
    }
    (ROOT/"09_생성기록.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))

if __name__ == "__main__":
    main()
