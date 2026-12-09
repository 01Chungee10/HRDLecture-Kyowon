window.REQUIREMENT_DEMO = {
  "sources": [
    {
      "type": "Word",
      "name": "운영지원팀 교육 요청서",
      "path": "02_실습파일/01_운영지원팀_교육요청서.docx"
    },
    {
      "type": "한글 문서 · HWPX",
      "name": "팀장 면담 기록",
      "path": "02_실습파일/02_팀장_면담기록.hwpx"
    },
    {
      "type": "Excel",
      "name": "설문과 월간 보고 업무기록",
      "path": "../06_요구분석실습/01_설문과업무기록.xlsx"
    },
    {
      "type": "PowerPoint",
      "name": "팀장 교육 의뢰",
      "path": "../06_요구분석실습/02_교육의뢰.pptx"
    },
    {
      "type": "PDF",
      "name": "팀장 면담 발췌",
      "path": "../06_요구분석실습/03_면담발췌.pdf"
    },
    {
      "type": "이미지 · PNG",
      "name": "기준 파일의 접근 승인 화면",
      "path": "../06_요구분석실습/04_접근승인화면.png"
    }
  ],
  "prompt": "이번 요청에서 읽을 파일은 아래와 같습니다. 경로는 클론한 HRDLecture-Kyowon 폴더를 기준으로 합니다. 대화에서는 이 파일들을 첨부하고, Codex에서는 이 경로를 직접 읽어 주세요. 먼저 실제로 열어 읽은 파일명과 읽은 범위를 확인하고, 누락되거나 판독되지 않는 파일이 있으면 해당 파일을 요청해 주세요.\n- 12_시연/02_교육요구분석/09_요구이력/02_실습파일/01_운영지원팀_교육요청서.docx\n- 12_시연/02_교육요구분석/09_요구이력/02_실습파일/02_팀장_면담기록.hwpx\n- 12_시연/02_교육요구분석/06_요구분석실습/01_설문과업무기록.xlsx\n- 12_시연/02_교육요구분석/06_요구분석실습/02_교육의뢰.pptx\n- 12_시연/02_교육요구분석/06_요구분석실습/03_면담발췌.pdf\n- 12_시연/02_교육요구분석/06_요구분석실습/04_접근승인화면.png\nHWPX 등 열리지 않는 형식은 원문을 읽었다고 처리하지 말고, 같은 문서의 읽을 수 있는 사본을 요청해 주세요. 원본 근거를 검토한 JSON은 08_실습산출물/05_AX시연/02_요구이력_내검토.json으로 저장할 수 있게 제공해 주세요.\n\n당신은 인재개발 담당자의 자료 검토를 돕습니다. 첨부한 파일을 읽고, 어떤 교육이나 현업 조치가 필요한지 검토 가능한 요구 사항으로 정리하세요.\n\n1. 파일 목록과 읽은 범위를 먼저 확인하세요. Word와 한글 문서는 문단·표, Excel은 시트와 셀, PowerPoint는 장 번호, PDF는 쪽, 이미지는 읽은 영역을 기록합니다. 첨부에 접근하지 못하거나 텍스트를 판독할 수 없으면 어떤 파일의 어느 부분을 다시 확인해야 하는지 적으세요. 원본 파일명만 보이면 본문을 읽었다고 쓰지 마세요.\n2. 요구 사항마다 원문과 해석을 구분하세요. 확인한 값은 단위와 분모를 적고, 합계는 구성값과 집계 기준을 함께 확인하세요. 같은 보고 건수나 오류 건수가 여러 행에서 반복되면 한 보고 주기의 값인지 확인하세요. 재작업이 전체 시간에 들어 있으면 더하지 마세요. 자료마다 기준일이나 대상이 다르면 각각의 근거를 남기고 비교할 수 있는 범위를 적으세요.\n3. 교육에서 연습할 행동과 현업에 요청할 조건을 각각 작성하세요. 교육 담당자가 확인한 사실은 observed, 실행이나 변경의 제안은 proposed, 원본·권한·시점·담당이 확인되지 않은 경우는 unverified를 사용하세요. 우선순위는 원자료가 뒷받침하는 경우에만 high, medium, low로 정하고 판단할 근거가 부족하면 unknown을 사용하세요. 같은 요구를 다시 검토할 때는 기존 id를 유지하고 새 batch_id를 붙이세요.\n4. 각 항목의 evidence에는 원본 파일명, 문단·셀·장·쪽·이미지 영역, 그 위치의 원문 또는 실제 표 값, 확인 방법을 적으세요. direct는 원본 텍스트나 표를 읽은 값, ocr은 실제로 실행한 문자 인식, manual은 화면에서 직접 읽어 확인한 값, derived는 해당 위치의 값으로 계산한 값입니다. 계산식을 statement에 쓰고 quote에는 계산에 쓴 원값을 적으세요. 읽은 근거가 없는 unverified 항목은 evidence를 빈 목록으로 두고 uncertainty에 무엇을 다시 받아야 하는지 구체적으로 적으세요. 나머지 항목에는 근거를 한 건 이상 붙입니다.\n5. 받은 JSON을 이력 파일에 추가하기 전에 담당자가 인용과 원본 위치를 대조합니다. 아래 구조와 값 목록으로 JSON 객체 하나만 출력하세요. 근거가 없는 조치와 담당자는 제안 또는 확인 필요로 표시하세요. 판단이 끝난 항목에서 더 확인할 점이 없으면 uncertainty를 빈 문자열로 둡니다.\n\n{\n  \"schema_version\": 1,\n  \"batch_id\": \"review-001\",\n  \"requirements\": [\n    {\n      \"id\": \"REQ-01\",\n      \"title\": \"검토할 요구의 짧은 제목\",\n      \"statement\": \"확인한 사실이나 제안할 행동\",\n      \"priority\": \"unknown\",\n      \"status\": \"unverified\",\n      \"evidence\": [],\n      \"uncertainty\": \"확인할 파일과 필요한 부분\"\n    }\n  ]\n}\n\nevidence 항목을 넣는 경우 각 원소의 필드는 {\"file\": \"원본 파일명\", \"locator\": \"원본 위치\", \"quote\": \"원문 또는 표 원값\", \"method\": \"direct\"}입니다.",
  "first": {
    "schema_version": 1,
    "batch_id": "2027-07-27-review-1",
    "requirements": [
      {
        "id": "REQ-01",
        "title": "월간 보고의 자료 취합부터 시험",
        "statement": "같은 보고 주기의 보고서 20건에 총 44시간(24+12+8시간)이 들었다. 최종본에 오류가 남은 보고서는 4건이었다. 시간이 가장 많이 든 자료 취합부터 시험한다.",
        "priority": "high",
        "status": "proposed",
        "evidence": [
          {
            "file": "01_설문과업무기록.xlsx",
            "locator": "업무 시트 D2:D4 · 작업시간(시간)",
            "quote": "24, 12, 8",
            "method": "derived"
          },
          {
            "file": "01_설문과업무기록.xlsx",
            "locator": "업무 시트 E2:F2 · 보고 건수와 오류가 남은 보고서 수",
            "quote": "20, 4",
            "method": "direct"
          },
          {
            "file": "01_운영지원팀_교육요청서.docx",
            "locator": "본문 7번째 문단 · 업무 시간 집계",
            "quote": "재작업 6시간은 총 44시간에 포함됩니다.",
            "method": "direct"
          }
        ],
        "uncertainty": "4주간 같은 범위로 시험한 뒤 처리시간과 최종 오류를 다시 확인한다."
      },
      {
        "id": "REQ-02",
        "title": "서식이 다른 실적표를 맞추고 원본을 대조하는 연습",
        "statement": "팀장이 기준 파일을 고르고 열 이름과 단위를 맞춘 뒤, AI가 옮긴 수치를 원본과 대조하는 실습을 구성한다.",
        "priority": "high",
        "status": "proposed",
        "evidence": [
          {
            "file": "01_운영지원팀_교육요청서.docx",
            "locator": "본문 5번째 문단 · 현재 업무에서 겪는 문제",
            "quote": "팀마다 실적 파일의 열 이름과 단위가 달라 보고 담당자가 수치를 다시 맞춥니다.",
            "method": "direct"
          },
          {
            "file": "02_교육의뢰.pptx",
            "locator": "1장 · 교육 의뢰 본문",
            "quote": "담당자마다 양식이 달라 취합 후 같은 항목을 다시 확인합니다.",
            "method": "direct"
          },
          {
            "file": "03_면담발췌.pdf",
            "locator": "1쪽 · 인터뷰 1번",
            "quote": "자료 취합을 시작하기 전에 어떤 파일이 최신인지부터 확인합니다.",
            "method": "direct"
          }
        ],
        "uncertainty": "같은 유형의 새 자료를 주고 기준 파일과 예외를 스스로 확인하는지 확인한다."
      },
      {
        "id": "REQ-03",
        "title": "시험 전에 기준 파일 접근권한 확인",
        "statement": "현업 자료 담당자와 시험에 사용할 공통 양식, 기준 파일, 접근 승인 절차를 확인한다.",
        "priority": "high",
        "status": "proposed",
        "evidence": [
          {
            "file": "02_팀장_면담기록.hwpx",
            "locator": "본문 4번째 텍스트 문단 · 공유 폴더 접근",
            "quote": "공유 폴더가 열리지 않아 자료 담당자의 확인을 기다린 적이 있습니다.",
            "method": "direct"
          },
          {
            "file": "03_면담발췌.pdf",
            "locator": "1쪽 · 인터뷰 4번",
            "quote": "도구 사용은 배울 수 있지만 승인된 자료에 접근하지 못하면 현업에서 시험하기 어렵습니다.",
            "method": "direct"
          },
          {
            "file": "04_접근승인화면.png",
            "locator": "화면 중앙 · 결과",
            "quote": "결과: 접근 승인 대기",
            "method": "manual"
          },
          {
            "file": "04_접근승인화면.png",
            "locator": "화면 하단 오른쪽 · 최종 승인 시점",
            "quote": "최종 승인 시점: 미기재",
            "method": "manual"
          }
        ],
        "uncertainty": "승인 완료 시점이 미기재다. 대기 시간을 계산하려면 신청·승인 기록이 필요하다."
      },
      {
        "id": "REQ-04",
        "title": "최종 원본 확인을 맡을 역할",
        "statement": "회의 자료에는 원본 항목 책임자를 합의한다는 조치가 있다. 최종 보고서의 수치를 확인할 역할과 지정일은 아직 확인되지 않았다.",
        "priority": "unknown",
        "status": "unverified",
        "evidence": [
          {
            "file": "02_교육의뢰.pptx",
            "locator": "1장 · 현업 조치",
            "quote": "공통 양식과 원본 항목 책임자를 합의한다.",
            "method": "direct"
          }
        ],
        "uncertainty": "운영지원팀장에게 최종 확인을 맡을 역할과 지정일을 확인한다."
      }
    ]
  },
  "followup": {
    "schema_version": 1,
    "batch_id": "2027-07-27-review-2",
    "requirements": [
      {
        "id": "REQ-04",
        "title": "최종 원본 확인을 맡을 역할",
        "statement": "4주 시험에 들어가기 전에 운영지원팀장이 최종 보고서의 수치와 원문을 대조할 담당자 한 명을 지정한다.",
        "priority": "medium",
        "status": "proposed",
        "evidence": [
          {
            "file": "02_교육의뢰.pptx",
            "locator": "1장 · 현업 조치",
            "quote": "공통 양식과 원본 항목 책임자를 합의한다.",
            "method": "direct"
          }
        ],
        "uncertainty": "담당자 지정은 제안이다. 실제 담당자와 지정일은 확인 후 기록한다."
      }
    ]
  },
  "result": {
    "first_import": {
      "batch_id": "2027-07-27-review-1",
      "added": 4,
      "duplicate": false
    },
    "repeat_import": {
      "batch_id": "2027-07-27-review-1",
      "added": 0,
      "duplicate": true
    },
    "followup_import": {
      "batch_id": "2027-07-27-review-2",
      "added": 1,
      "duplicate": false
    },
    "current": [
      {
        "batch_id": "2027-07-27-review-1",
        "id": "REQ-01",
        "title": "월간 보고의 자료 취합부터 시험",
        "statement": "같은 보고 주기의 보고서 20건에 총 44시간(24+12+8시간)이 들었다. 최종본에 오류가 남은 보고서는 4건이었다. 시간이 가장 많이 든 자료 취합부터 시험한다.",
        "priority": "high",
        "status": "proposed",
        "evidence": [
          {
            "file": "01_설문과업무기록.xlsx",
            "locator": "업무 시트 D2:D4 · 작업시간(시간)",
            "quote": "24, 12, 8",
            "method": "derived"
          },
          {
            "file": "01_설문과업무기록.xlsx",
            "locator": "업무 시트 E2:F2 · 보고 건수와 오류가 남은 보고서 수",
            "quote": "20, 4",
            "method": "direct"
          },
          {
            "file": "01_운영지원팀_교육요청서.docx",
            "locator": "본문 7번째 문단 · 업무 시간 집계",
            "quote": "재작업 6시간은 총 44시간에 포함됩니다.",
            "method": "direct"
          }
        ],
        "uncertainty": "4주간 같은 범위로 시험한 뒤 처리시간과 최종 오류를 다시 확인한다."
      },
      {
        "batch_id": "2027-07-27-review-1",
        "id": "REQ-02",
        "title": "서식이 다른 실적표를 맞추고 원본을 대조하는 연습",
        "statement": "팀장이 기준 파일을 고르고 열 이름과 단위를 맞춘 뒤, AI가 옮긴 수치를 원본과 대조하는 실습을 구성한다.",
        "priority": "high",
        "status": "proposed",
        "evidence": [
          {
            "file": "01_운영지원팀_교육요청서.docx",
            "locator": "본문 5번째 문단 · 현재 업무에서 겪는 문제",
            "quote": "팀마다 실적 파일의 열 이름과 단위가 달라 보고 담당자가 수치를 다시 맞춥니다.",
            "method": "direct"
          },
          {
            "file": "02_교육의뢰.pptx",
            "locator": "1장 · 교육 의뢰 본문",
            "quote": "담당자마다 양식이 달라 취합 후 같은 항목을 다시 확인합니다.",
            "method": "direct"
          },
          {
            "file": "03_면담발췌.pdf",
            "locator": "1쪽 · 인터뷰 1번",
            "quote": "자료 취합을 시작하기 전에 어떤 파일이 최신인지부터 확인합니다.",
            "method": "direct"
          }
        ],
        "uncertainty": "같은 유형의 새 자료를 주고 기준 파일과 예외를 스스로 확인하는지 확인한다."
      },
      {
        "batch_id": "2027-07-27-review-1",
        "id": "REQ-03",
        "title": "시험 전에 기준 파일 접근권한 확인",
        "statement": "현업 자료 담당자와 시험에 사용할 공통 양식, 기준 파일, 접근 승인 절차를 확인한다.",
        "priority": "high",
        "status": "proposed",
        "evidence": [
          {
            "file": "02_팀장_면담기록.hwpx",
            "locator": "본문 4번째 텍스트 문단 · 공유 폴더 접근",
            "quote": "공유 폴더가 열리지 않아 자료 담당자의 확인을 기다린 적이 있습니다.",
            "method": "direct"
          },
          {
            "file": "03_면담발췌.pdf",
            "locator": "1쪽 · 인터뷰 4번",
            "quote": "도구 사용은 배울 수 있지만 승인된 자료에 접근하지 못하면 현업에서 시험하기 어렵습니다.",
            "method": "direct"
          },
          {
            "file": "04_접근승인화면.png",
            "locator": "화면 중앙 · 결과",
            "quote": "결과: 접근 승인 대기",
            "method": "manual"
          },
          {
            "file": "04_접근승인화면.png",
            "locator": "화면 하단 오른쪽 · 최종 승인 시점",
            "quote": "최종 승인 시점: 미기재",
            "method": "manual"
          }
        ],
        "uncertainty": "승인 완료 시점이 미기재다. 대기 시간을 계산하려면 신청·승인 기록이 필요하다."
      },
      {
        "batch_id": "2027-07-27-review-2",
        "id": "REQ-04",
        "title": "최종 원본 확인을 맡을 역할",
        "statement": "4주 시험에 들어가기 전에 운영지원팀장이 최종 보고서의 수치와 원문을 대조할 담당자 한 명을 지정한다.",
        "priority": "medium",
        "status": "proposed",
        "evidence": [
          {
            "file": "02_교육의뢰.pptx",
            "locator": "1장 · 현업 조치",
            "quote": "공통 양식과 원본 항목 책임자를 합의한다.",
            "method": "direct"
          }
        ],
        "uncertainty": "담당자 지정은 제안이다. 실제 담당자와 지정일은 확인 후 기록한다."
      }
    ],
    "history": [
      {
        "batch_id": "2027-07-27-review-1",
        "id": "REQ-04",
        "title": "최종 원본 확인을 맡을 역할",
        "statement": "회의 자료에는 원본 항목 책임자를 합의한다는 조치가 있다. 최종 보고서의 수치를 확인할 역할과 지정일은 아직 확인되지 않았다.",
        "priority": "unknown",
        "status": "unverified",
        "evidence": [
          {
            "file": "02_교육의뢰.pptx",
            "locator": "1장 · 현업 조치",
            "quote": "공통 양식과 원본 항목 책임자를 합의한다.",
            "method": "direct"
          }
        ],
        "uncertainty": "운영지원팀장에게 최종 확인을 맡을 역할과 지정일을 확인한다."
      },
      {
        "batch_id": "2027-07-27-review-2",
        "id": "REQ-04",
        "title": "최종 원본 확인을 맡을 역할",
        "statement": "4주 시험에 들어가기 전에 운영지원팀장이 최종 보고서의 수치와 원문을 대조할 담당자 한 명을 지정한다.",
        "priority": "medium",
        "status": "proposed",
        "evidence": [
          {
            "file": "02_교육의뢰.pptx",
            "locator": "1장 · 현업 조치",
            "quote": "공통 양식과 원본 항목 책임자를 합의한다.",
            "method": "direct"
          }
        ],
        "uncertainty": "담당자 지정은 제안이다. 실제 담당자와 지정일은 확인 후 기록한다."
      }
    ]
  }
};
