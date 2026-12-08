#!/usr/bin/env python3
"""팀장 교육의 실습 분석 결과를 MD·HTML·DOCX 보고서로 정리한다."""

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
import argparse,json,html,csv
from urllib.parse import quote

HERE=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument("--without-docx",action="store_true",help="표준 라이브러리로 Markdown과 HTML만 생성")
args=parser.parse_args()
E=json.loads((HERE/"02_준비자료/04_평가요약.json").read_text())
profiles=json.loads((HERE/"02_준비자료/07_후기프로파일_분석요약.json").read_text())
profile_rows=profiles["profiles"]
assert profiles["n_valid"]==E["reaction"]["nonempty_comments"]
top_labels=" · ".join(f'{row["label"]} {row["n_responses"]}건' for row in profiles["kote"]["top_labels"][:3])
assert E["course_id"]=="과정01" and E["is_synthetic"]
with (HERE/"02_준비자료/06_반응_원문검토초안.csv").open(encoding="utf-8-sig",newline="") as source_csv:
 feedback={row["response_id"]:row for row in _hrd_dict_reader(source_csv)}
def response_label(raw_id):return f"응답 {int(raw_id.removeprefix('AX_S'))}번"
comment_rows=[[response_label(rid),feedback[rid]["comment"],reading] for rid,reading in [
 ("AX_S004","연습은 도움이 됐으나 다시 볼 시간 부족"),
 ("AX_S012","권한 설정과 양식 정비가 먼저 필요한 사례"),
 ("AX_S007","참석과 양식 확인만 언급. 만족 여부 판단 유보")
]]
OUT=HERE/"04_완성자료";OUT.mkdir(parents=True,exist_ok=True)
def num(x):return f"{x:.2f}"
def signed(x):return f"{x:+.2f}"
def interval(x):return f'{num(x["ci95_low"])} ~ {num(x["ci95_high"])}'
sections=[]
def section(title,paras=(),table=None):sections.append({"title":title,"paragraphs":list(paras),"table":table})
b=E["behavior"]; r=E["regression"]; p=E["productivity"]; q=E["quality"]; t=E["throughput"]
reaction_rows=[[i["label"],f'{i["n_valid"]}명',f'{i["n_item_missing"]}명',num(i["mean_1to5"]),f'{i["positive_percent_valid"]:.1f}%'] for i in E["reaction"]["items"]]
section("1. 핵심 결론",[
f'교육 참여팀의 보고 시간은 비교팀보다 건당 {num(abs(p["estimate"]))}분 더 감소. 최종 오류율의 변화 차이는 {signed(q["estimate"])}%p로, 95% 구간에 0이 포함되어 품질 개선 여부는 판단 유보 [자료 4]',
f'외부 평가자가 매긴 리더 행동 점수는 참여집단에서 {num(b["estimate"])}점 더 상승. 교육 전 특성에 차이가 남아 사전·추적 점수를 모두 확보한 27쌍에 한정한 결과 [자료 4]',
"차기 운영안은 오류 검토 연습에 시간을 더 배정하고, 현업 실험에 필요한 자료 권한을 교육 전에 확인하는 방안. 과정 확대 여부는 비교집단과 측정 자료 보완 후 결정"
])
section("2. 교육요구 및 과정 설계",[
"교원그룹의 공개 방향은 학습 데이터를 활용한 학습관리·상담 개선(장평순 회장)과 현업 AX 과제 발굴·검증 사례 확산(그룹 계획, 2026-10-08) [자료 9]",
"사례 속 팀에서 시험할 과제는 반복 보고 자료의 취합. 사전 설문 120명 중 62명(51.7%)이 선호한 업무이며, 보고 초안 작성은 중요도와 현재 수준의 격차가 가장 큰 업무 [자료 1]",
"대표팀의 월간 보고 20건에 총 44시간 소요. 취합 24시간, 초안 12시간, 검토 8시간으로 재작업 6시간을 포함하며 최종 오류 문서는 4건(20%). 업무량과 자료 준비도를 고려해 취합부터 시험하기로 결정 [자료 1]",
"교육은 4차시 12시간으로 편성. 과제 선정, 실험 설계, 결과 검토, 현업 정착과 측정을 연습. 대표 구간 30분은 자료 취합 사례 읽기, 보고 초안의 빈칸 작성, 자기 팀 과제 선택과 점검 순서 [자료 2]",
f'대상은 팀장 {E["population"]["leaders"]}명({E["population"]["teams"]}개 팀). 96명 초대, 90명 참여. 공지·질의응답·투표·퀴즈를 운영하고 개인 실행계획은 HTML 활동지에 작성 후 저장 [자료 3·4]'
])
section("3. 교육 반응 및 적용 준비도",[
"교육 참여자 90명 중 72명 응답(80.0%). 평균과 4~5점 비율의 분모는 각 문항에 답한 인원 [자료 4]",
"업무 관련성의 평점이 가장 높고 진행 속도가 가장 낮음. 차기 수업에서는 완성 사례를 먼저 보여주고, 각자 쓴 답을 원문과 대조할 시간 배정"
],(["문항","유효 응답","결측","평균 / 5","4~5점 비율"],reaction_rows))
section("4. 주관식 의견 분석",[
f'서술형 응답은 설문 72건 중 {E["reaction"]["nonempty_comments"]}건. 키워드로 일차 분류한 결과는 긍정 18건, 부정 18건, 혼합 13건, 중립 10건, 판단 유보 9건이며 나머지 4건은 미작성 [자료 4]',
"키워드로 찾은 주제는 성과 측정 31건, 현업 실험 27건, 자료·권한 19건, 검토·근거 18건, 학습 속도 14건(한 후기의 여러 주제 중복 집계). ‘확인할 시간’처럼 문맥에 따라 뜻이 달라지는 표현은 원문 재검토 [자료 6]",
f'감정분석(KOTE)은 서로 다른 문장 {profiles["n_unique"]}개를 채점한 뒤 반복 응답을 포함한 {profiles["n_valid"]}건으로 집계. 임계값 {profiles["kote"]["threshold"]} 이상인 상위 라벨은 {top_labels}. 한 문장에 여러 라벨이 붙으며 ‘없음’도 다른 감정과 함께 집계 가능 [자료 7·8]',
f'문장 임베딩으로 나눈 {profiles["clustering"]["k"]}개 군집의 실루엣 점수는 {profiles["clustering"]["silhouette"]:.2f}로 두 집단의 경계가 약함. 아래 원문과 예외를 읽고 붙인 잠정 주제명 [자료 7·8]',
"응답 분포는 "+" / ".join(f'{item["name"]} {item["n_responses"]}건(서로 다른 {item["n_unique"]}문장)' for item in profile_rows)
],(["응답 번호","원문","해석 요지"],comment_rows))
section("5. 리더 행동 변화",[
"외부 행동 점수는 상사 25%, 동료 25%, 부하 50%를 반영한 가중평균. 자기평가는 별도 집계하고 평가 항목 수 또는 응답자 수가 기준에 못 미친 시점은 결측 처리 [자료 4]",
f'교육 전 특성으로 짝지은 30쌍 중 사전·추적 점수가 모두 있는 27쌍(54명, 18개 운영단위) 비교. 참여집단 {signed(b["mean_change_treated"])}점, 비교집단 {signed(b["mean_change_control"])}점으로 변화 차이 {signed(b["estimate"])}점(비슷한 사람끼리 짝지어 전후 변화 비교, 조건부 95% 구간 {interval(b)}점)',
f'별도 회귀분석에서는 완전관측 219명의 사전 특성을 조정한 뒤 참여집단의 추적 점수가 {num(r["estimate"])}점 높게 나타남(95% 구간 {interval(r)}점)'
])
section("6. 팀 생산성 및 품질 변화",[
"사전·추적 기록이 모두 있는 25쌍(50개 팀, 19개 운영단위)을 같은 보고 건수 기준으로 비교. 팀마다 문서 난이도와 담당 업무 구성에 차이가 있을 수 있음 [자료 4]",
f'보고 한 건에 쓴 시간의 변화는 참여팀 {signed(p["mean_change_treated"])}분, 비교팀 {signed(p["mean_change_control"])}분. 두 집단의 변화 차이 {signed(p["estimate"])}분/건',
"최종 오류율의 95% 구간에 0 포함. 품질이 허용 범위 안에서 유지되는지 판단하려면 허용할 오류율 변화를 미리 정하고 같은 기준으로 추가 측정 필요"
],(["지표","변화 차이","조건부 95% 구간"],[
["건당 처리시간",signed(p["estimate"])+"분/건",interval(p)+"분/건"],
["시간당 처리량",signed(t["estimate"])+"건/시간",interval(t)+"건/시간"],
["최종 오류율",signed(q["estimate"])+"%p",interval(q)+"%p"]
]))
section("7. 해석 조건 및 추가 검증",[
f'매칭 후에도 보고 시간, 업무 표준화 정도, AI 학습시간에 차이가 남음. 교육 전 특성의 표준화 차이 중 최댓값 |SMD|는 {E["psm"]["balance_matched"]["max_abs_smd"]:.3f}',
"매칭에서 제외된 인원은 참여자 60명과 비참여자 120명. 이후 결측으로 행동 비교에서 3쌍, 생산성 비교에서 5쌍 추가 제외",
f'교육 전 한 구간의 변화 차이는 행동 {signed(E["prepath"]["behavior"]["estimate"])}점(25쌍·17개 운영단위, 95% 구간 {interval(E["prepath"]["behavior"])}점), 처리시간 {signed(E["prepath"]["productivity"]["estimate"])}분/건(25쌍·19개 운영단위, 95% 구간 {interval(E["prepath"]["productivity"])}분/건). 두 집단의 사전 추세를 판단하려면 더 긴 기록 필요',
"95% 구간은 주어진 모형과 매칭 쌍, 두 시점의 기록이 있는 표본을 기준으로 산출. 참여 동기와 현업 지원, 평가자 교체, 타 팀으로의 확산, 같은 시기의 업무 변화와 매칭 쌍 선택에 따른 불확실성 고려",
"보조 분석은 다중비교 보정 전 결과이며 민감도 분석은 가정한 편향의 크기에 따라 해석. 비용 절감 판단에는 실제 비용과 절약한 시간의 사용처 확인 필요"
])
section("8. 차기 운영 개선안",[
"아래 조치는 차기 운영을 위한 제안. 담당자와 점검일은 교육팀과 현업의 협의로 확정"
],(["개선 대상","제안 조치","확인 지표·자료"],[
*[[row["name"]+" ("+response_label(row["representative_id"])+")",row["owner"]+" · "+row["action"],row["indicator"]] for row in profile_rows],
["연습 시간","완성 사례를 보여준 뒤 각자 쓴 답을 검토할 시간 배정","단계별 소요시간, 미작성 항목, 확인 질문"],
["자료 접근","공통 항목과 단위, 사용할 자료, 접근 승인 여부와 최종 검토자 확인","자료 준비 여부, 접근 지연, 예외·수정 기록"],
["리더 행동","과제 선정·실험·검토·측정 행동을 같은 기준으로 다시 관찰","자기평가와 외부평가, 평가자 구성, 결측"],
["팀 생산성","같은 기간의 처리시간·처리량·오류와 문서 난이도 기록","재작업을 포함한 총시간, 오류 판정 기준"],
["효과평가","참여자 선정 사유를 기록하고 비교집단과 측정 시점 사전 확정","사전 특성 차이, 추적 탈락, 같은 시기에 받은 지원"]
]))
section("9. 후속 의사결정",[
"교육팀은 대표 후기와 다른 의견을 함께 읽고 연습 방식 조정. HRBP와 현업 책임자는 우선 과제를 합의하고 권한·양식 문제를 자료 소유 부서와 협의",
"다음 보고 주기에는 건당 처리시간과 최종 오류율을 함께 기록. 교육사업의 상담 정정·재안내 건수와 다른 팀의 검증 사례 재사용 건수는 이번에 수집하지 않아 현업과 별도 확인",
"과정 확대 여부는 비교집단과 측정 자료를 보완한 뒤 같은 분석 기준으로 재검토"
])

SOURCES=[
("자료 1  교육요구분석 보고서","12_시연/02_교육요구분석/04_완성자료/01_교육요구분석_보고서.md","01_교육요구분석_보고서.md"),
("자료 2  교육과정 설계안","12_시연/03_교육과정설계/04_완성자료/01_교육과정_설계안.md","02_교육과정_설계안.md"),
("자료 3  교육운영 요약","12_시연/07_결과보고/02_준비자료/03_교육운영_요약.json","03_교육운영_요약.json"),
("자료 4  실제 계산한 평가 요약","12_시연/06_교육결과분석/04_완성자료/01_평가요약.json","04_평가요약.json"),
("자료 5  실행 코드와 검증","12_시연/06_교육결과분석/06_분석실행.py",None),
("자료 6  반응 원문과 검토 초안","12_시연/07_결과보고/02_준비자료/06_반응_원문검토초안.csv","06_반응_원문검토초안.csv"),
("자료 7  후기 분석 요약","12_시연/06_교육결과분석/15_후기프로파일/02_분석요약.json","07_후기프로파일_분석요약.json"),
("자료 8  원문별 모델 결과","12_시연/06_교육결과분석/15_후기프로파일/03_후기별결과.csv","08_후기별_모델결과.csv"),
("자료 9  교원그룹 뉴스룸, 장평순 회장의 AI 전환 방향(2026-10-08)","https://www.kyowon.co.kr/Media/News_detail?nttId=1376",None)
]
def source_url(path,local):
 if path.startswith("https://"):
  return path
 return "../02_준비자료/"+local if local else "../../06_교육결과분석/06_분석실행.py"

title="팀장 교육 결과 및 개선안"
subtitle="전사 성과 창출을 위한 우리 팀의 AX 과제 도출 및 수행"
intro="2027년 팀장 교육 결과보고 예시 · 실습용 데이터"
meta="추적평가 기준일 2027-11-02 / 자료 개정일 2026-12-04"
md=["# "+title,"",subtitle,"","> "+intro+"\n> "+meta,""]
htmlparts=[]
for i,s in enumerate(sections):
 md+=["## "+s["title"],""]
 htmlparts.append('<section id="section-'+str(i+1)+'"><h2>'+html.escape(s["title"])+'</h2>')
 if s["paragraphs"]:
  md+=["- "+para for para in s["paragraphs"]]+[""]
  htmlparts.append('<ul class="report-points">'+''.join("<li>"+html.escape(para)+"</li>" for para in s["paragraphs"])+"</ul>")
 if s["table"]:
  heads,rows=s["table"];md+=["| "+" | ".join(heads)+" |","|"+"---|"*len(heads)]+["| "+" | ".join(row)+" |"for row in rows]+[""]
  htmlparts.append('<div class="table-wrap" tabindex="0" role="region" aria-label="'+html.escape(s["title"])+' 표"><table><thead><tr>'+''.join("<th scope='col'>"+html.escape(h)+"</th>"for h in heads)+"</tr></thead><tbody>"+''.join("<tr>"+''.join("<td>"+html.escape(c)+"</td>"for c in row)+"</tr>"for row in rows)+"</tbody></table></div>")
 htmlparts.append("</section>")
md+=["## 자료와 재현",""]
for label,path,local in SOURCES:md+=["- ["+label+"]("+source_url(path,local)+")"]
md+=["","- 재작성: 단계 07의 03_AI요청문.md 및 상기 자료",""]
(OUT/"01_최종결과보고서.md").write_text("\n".join(md))
links=''.join('<li><a href="'+html.escape(source_url(path,local),quote=True)+'">'+html.escape(label)+'</a></li>'for label,path,local in SOURCES)
css='''@font-face{font-family:"Noto Sans KR";src:url("../../../11_시연강의/08_디자인/02_NotoSansKR.woff2") format("woff2");font-weight:100 900;font-display:swap}
:root{color-scheme:light;scroll-padding-top:90px;font-family:"Noto Sans KR",sans-serif;background:#fff;color:#252525}*{box-sizing:border-box}body{margin:0;font-size:17px;line-height:1.85}nav{position:sticky;top:0;background:#ffffffee;border-bottom:1px solid #e4e4e4;padding:12px max(20px,calc((100vw - 1040px)/2));display:flex;flex-wrap:wrap;gap:10px 24px;z-index:2}a{color:#a54400;text-underline-offset:4px}a:focus-visible{outline:3px solid #ff7200;outline-offset:4px}main{max-width:1040px;margin:auto;padding:42px 24px 80px}h1{font-size:clamp(32px,4vw,48px);line-height:1.3;margin:20px 0}h2{font-size:26px;line-height:1.5;margin:0 0 18px}section{padding:34px 0;border-bottom:1px solid #e6e6e6}p{max-width:78ch}.report-points{padding-left:1.4em;margin:0 0 18px;max-width:90ch}.report-points li{margin:0 0 9px;padding-left:.2em}.kicker{font-size:15px;color:#a54400;font-weight:700}.subtitle{font-size:22px}.meta{color:#666;font-size:15px}.download{display:inline-block;padding:12px 18px;border:1px solid #a54400;border-radius:8px}.table-wrap{overflow:auto;margin:24px 0}table{border-collapse:collapse;width:100%;min-width:580px;font-size:16px}th,td{padding:13px 14px;border:1px solid #e6e6e6;text-align:left;vertical-align:top}th{background:#faf6f2}footer{padding-top:24px;font-size:15px;color:#555}@media(max-width:500px){main{padding-inline:18px}nav{padding-inline:18px;gap:8px 18px;font-size:15px}h2{font-size:23px}}@media print{nav,.download{display:none}main{max-width:none;padding:0}section{break-inside:auto}h2{break-after:avoid}table{min-width:0}body{font-size:11pt}a{color:inherit;text-decoration:none}}'''
page='<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>02_최종결과보고서</title><style>'+css+'</style></head><body><nav aria-label="보고서 목차"><a href="../../00_강의안내/02_시연따라보기.html#report">강의 흐름</a><a href="#section-3">평가 결과</a><a href="#section-8">개선안</a><a href="#sources">자료</a></nav><main><header><p class="kicker">'+intro+'</p><h1>'+title+'</h1><p class="subtitle">'+subtitle+'</p><p class="meta">'+meta+'</p><a class="download" href="03_최종결과보고서.docx" download>Word 보고서 내려받기</a></header>'+''.join(htmlparts)+'<section id="sources"><h2>자료와 재현</h2><ul>'+links+'</ul><p>재작성 자료·요청문: 07_결과보고 폴더</p></section><footer>2027년 팀장 교육 · 실습용 데이터</footer></main></body></html>'
(OUT/"02_최종결과보고서.html").write_text(page)

if not args.without_docx:
 from docx import Document
 from docx.shared import Cm,Pt,RGBColor
 from docx.oxml import OxmlElement
 from docx.oxml.ns import qn
 from docx.opc.constants import RELATIONSHIP_TYPE as RT
 from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
 doc=Document();sec=doc.sections[0];sec.page_width=Cm(21);sec.page_height=Cm(29.7)
 sec.top_margin=Cm(1.8);sec.bottom_margin=Cm(1.8);sec.left_margin=Cm(2);sec.right_margin=Cm(2)
 for name in ["Normal","Title","Subtitle","Heading 1","Heading 2","Caption","Header","Footer","List Bullet"]:
  st=doc.styles[name];st.font.name="Noto Sans KR";st.font.size=Pt(10.5 if name=="Normal" else 10)
  rf=st._element.get_or_add_rPr().get_or_add_rFonts()
  for key in ["asciiTheme","hAnsiTheme","eastAsiaTheme","cstheme","csTheme"]:
   rf.attrib.pop(qn("w:"+key),None)
  for key in ["ascii","hAnsi","eastAsia","cs"]:rf.set(qn("w:"+key),"Noto Sans KR")
  st.font.color.rgb=RGBColor.from_string("252525")
  st.paragraph_format.space_after=Pt(6);st.paragraph_format.line_spacing=1.15
 doc.styles["Title"].font.size=Pt(23);doc.styles["Title"].font.bold=True
 doc.styles["Heading 1"].font.size=Pt(15);doc.styles["Heading 1"].font.bold=True
 doc.styles["Heading 1"].font.color.rgb=RGBColor.from_string("A54400")
 doc.styles["Heading 1"].paragraph_format.space_before=Pt(14)
 doc.styles["Heading 1"].paragraph_format.keep_with_next=True
 doc.styles["Subtitle"].font.size=Pt(11.5);doc.styles["Subtitle"].font.italic=False
 for border in doc.styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):border.set(qn("w:val"),"nil")
 # Use an actual bullet character so Korean readers render the list consistently.
 numbering=doc.part.numbering_part.element
 for level in numbering.xpath(".//w:lvl[w:numFmt[@w:val='bullet']]"):
  level.find(qn("w:lvlText")).set(qn("w:val"),"•")
  fonts=level.find(qn("w:rPr")).find(qn("w:rFonts"))
  for attribute in ("ascii","hAnsi","eastAsia","cs"):fonts.set(qn("w:"+attribute),"Arial")
 doc.add_paragraph(intro,"Caption");doc.add_paragraph(title,"Title");doc.add_paragraph(subtitle,"Subtitle");doc.add_paragraph(meta,"Caption")
 def hyperlink(par,label,url):
  rel=par.part.relate_to(url,RT.HYPERLINK,is_external=True);h=OxmlElement("w:hyperlink");h.set(qn("r:id"),rel)
  rr=OxmlElement("w:r");pr=OxmlElement("w:rPr");c=OxmlElement("w:color");c.set(qn("w:val"),"A54400");pr.append(c);rr.append(pr)
  t=OxmlElement("w:t");t.text=label;rr.append(t);h.append(rr);par._p.append(h)
 for s in sections:
  doc.add_heading(s["title"],1)
  for index,para in enumerate(s["paragraphs"]):
   bullet=doc.add_paragraph(para,"List Bullet")
   if s["title"].startswith("9.") and index < len(s["paragraphs"])-1:
    bullet.paragraph_format.keep_with_next=True
  if s["table"]:
   heads,rows=s["table"];tb=doc.add_table(rows=1,cols=len(heads));tb.alignment=WD_TABLE_ALIGNMENT.CENTER;tb.autofit=False
   widths=[3.8,2.5,2.2,2.6,3.9] if len(heads)==5 else [4.0,5.0,8.0]
   if len(heads)==5:widths=[4.5,2.5,2.0,2.5,5.5]
   if heads==["응답 번호","원문","해석 요지"]:widths=[2.5,7.8,6.7]
   for i,w in enumerate(widths):tb.columns[i].width=Cm(w)
   for i,h in enumerate(heads):tb.rows[0].cells[i].text=h
   trpr=tb.rows[0]._tr.get_or_add_trPr();repeat=OxmlElement("w:tblHeader");repeat.set(qn("w:val"),"true");trpr.append(repeat)
   for row in rows:
    cells=tb.add_row().cells
    for i,value in enumerate(row):cells[i].text=value
   for ri,row in enumerate(tb.rows):
    no_split=OxmlElement("w:cantSplit");row._tr.get_or_add_trPr().append(no_split)
    for ci,cell in enumerate(row.cells):
     cell.width=Cm(widths[ci]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP
     pr=cell._tc.get_or_add_tcPr();borders=OxmlElement("w:tcBorders")
     for edge in ["top","left","bottom","right"]:
      edge_el=OxmlElement("w:"+edge);edge_el.set(qn("w:val"),"single");edge_el.set(qn("w:sz"),"4");edge_el.set(qn("w:color"),"D9D9D9");borders.append(edge_el)
     pr.append(borders)
     mar=OxmlElement("w:tcMar")
     for side in ["top","left","bottom","right"]:
      el=OxmlElement("w:"+side);el.set(qn("w:w"),"85");el.set(qn("w:type"),"dxa");mar.append(el)
     pr.append(mar)
     if ri==0:
      sh=OxmlElement("w:shd");sh.set(qn("w:fill"),"F7F2EE");pr.append(sh)
     for pp in cell.paragraphs:
      pp.paragraph_format.space_after=Pt(3);pp.paragraph_format.line_spacing=1.1
      if ri==0:pp.paragraph_format.keep_with_next=True
      for rr in pp.runs:rr.font.name="Noto Sans KR";rr.font.size=Pt(9.5);rr.font.bold=(ri==0)
   doc.add_paragraph("")
 doc.add_heading("자료와 재현",1)
 pp=doc.add_paragraph()
 for i,(label,path,local) in enumerate(SOURCES):
  if i:pp.add_run("   ")
  hyperlink(pp,label,path if path.startswith("https://") else "https://01chungee10.github.io/HRDLecture/materials/"+quote(path,safe="/"))
 footer=sec.footer.paragraphs[0];footer.text="사례 속 팀장 교육 결과보고 예시"
 tab=OxmlElement("w:ptab")
 for key,val in [("alignment","right"),("relativeTo","margin"),("leader","none")]:tab.set(qn("w:"+key),val)
 footer.add_run()._r.append(tab);field=OxmlElement("w:fldSimple");field.set(qn("w:instr"),"PAGE");footer._p.append(field)
 doc.core_properties.title=title;doc.core_properties.subject=subtitle;doc.core_properties.author="HRDLecture"
 doc.save(OUT/"03_최종결과보고서.docx")
print(json.dumps({"course_id":E["course_id"],"source":"02_준비자료/04_평가요약.json","results":[p.name for p in sorted(OUT.iterdir()) if p.is_file()]},ensure_ascii=False))