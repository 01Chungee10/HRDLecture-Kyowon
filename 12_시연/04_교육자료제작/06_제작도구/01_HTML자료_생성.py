#!/usr/bin/env python3
"""Build a standalone activity from the shared nine-scene design. Standard library only."""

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
import base64, csv, hashlib, html, io, json
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/"12_시연/04_교육자료제작"
SOURCE=ROOT/"12_시연/03_교육과정설계/04_완성자료/03_교육자료_구성.json"
DESIGN=ROOT/"11_시연강의/08_디자인"
DEST=MODULE/"04_완성자료/02_AX과제선정_학습활동.html"
revision=ROOT/"12_시연/07_결과보고/04_완성자료/05_차기활동지_개정예시.md"
next_practice_cue, = (line for line in revision.read_text(encoding="utf-8").splitlines() if line.startswith("먼저 3분 동안"))
raw=SOURCE.read_bytes()
data=json.loads(raw)
slides,b=data["slides"],data["baseline"]
assert data["course_id"]=="과정01"
assert [s["id"] for s in slides]==["AX%02d"%i for i in range(1,10)]
assert sum(s["minutes"] for s in slides)==data["segment"]["minutes"]==30
assert sum(b[k] for k in ["collection_hours","drafting_hours","review_hours"])==b["total_hours"]==44
assert (b["monthly_reports"],b["final_error_documents"],b["rework_hours_included_in_total"])==(20,4,6)
source_hash=hashlib.sha256(raw).hexdigest()
candidate_names={"C1":"자료 취합","C2":"보고 초안","C3":"검토 지원"}
candidate_labels={
    candidate["id"]: f"{number}번 {candidate_names[candidate['id']]}"
    for number, candidate in enumerate(data["candidates"], 1)
}
def esc(v): return html.escape(str(v),quote=True)
def learner_copy(value):
    text=str(value).replace("가상 운영지원팀","운영지원팀").replace("허용된 가상 실적표","사용 승인을 받은 실적표")
    for candidate in data["candidates"]:
        code=candidate["id"]
        label=candidate_labels[code]
        for name in (candidate["name"],candidate_names[code]):
            text=text.replace(f"{code} {name}",label).replace(f"{name}({code})",label)
    return esc(text)
def button(id_,text,variant="secondary"):
    return '<button type="button" id="%s" data-astryx-variant="%s">%s</button>'%(esc(id_),esc(variant),esc(text))
def field(name,label,hint=""):
    note='<p class="field-hint" id="%s-hint">%s</p>'%(name,esc(hint)) if hint else ""
    aria=' aria-describedby="%s-hint"'%name if hint else ""
    return '<div class="field"><label for="%s">%s</label>%s<textarea id="%s" data-field="%s" rows="3" maxlength="4000"%s></textarea></div>'%(name,esc(label),note,name,name,aria)
def table(v,title):
    heads="".join('<th scope="col">%s</th>'%learner_copy(h) for h in v["headers"])
    rows="".join("<tr>"+"".join(('<th scope="row">%s</th>' if i==0 else "<td>%s</td>")%learner_copy(c) for i,c in enumerate(row))+"</tr>" for row in v["rows"])
    return '<p class="table-hint">좁은 화면에서는 표 안을 좌우로 움직여 읽습니다.</p><div class="table-scroll" role="region" tabindex="0" aria-label="%s 표"><table><caption class="sr-only">%s</caption><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'%(esc(title),esc(title),heads,rows)
sections=[]; nav=[]
for s in slides:
    sid=s["id"]; tag="h1" if sid=="AX01" else "h2"
    nav.append('<li><a href="#%s"><span class="nav-number">%s</span><span>%s</span></a></li>'%(sid,sid[-2:],esc(s["title"].split(":")[-1].strip())))
    part=['<section class="stage-section" id="%s" tabindex="-1" aria-labelledby="%s-title"><p class="stage-kicker"><span>%s / 09</span><span>%s분</span></p><%s id="%s-title">%s</%s>'%(sid,sid,sid[-2:],s["minutes"],tag,sid,esc(s["title"]),tag)]
    part.append('<ul class="task-list">'+"".join("<li>%s</li>"%learner_copy(t) for t in s["body"])+"</ul>")
    if "table" in s: part.append(table(s["table"],s["title"]))
    if sid=="AX01":
        part.append('<p class="status-tag">2027년 팀장 교육</p><p>2차시에서 이 활동에 30분을 씁니다.</p><div class="stage-tools">'+button("download-case","대표팀 기초자료 받기")+button("download-blank","빈 활동지 받기")+'</div>')
    elif sid=="AX02":
        part.append('<details><summary>수치를 읽을 때 확인할 점</summary><div class="detail-body"><p>%s</p><p>같은 보고서 20건이 취합, 초안, 검토를 차례로 거칩니다.</p></div></details>'%esc(data["caution"]))
    elif sid=="AX03":
        cards=[]
        for c in data["candidates"]:
            cards.append('<article class="candidate"><h3>%s</h3><p>%s</p><p><strong>시험으로 알아볼 점</strong><br>%s</p><p><strong>먼저 확인할 조건</strong><br>%s</p></article>'%(esc(candidate_labels[c["id"]]),esc(c["example"]),esc(c["hypothesis"]),esc(c["unknown"])))
        part.append('<div class="candidate-grid">'+"".join(cards)+'</div>')
    elif sid=="AX05":
        candidate=next(c for c in data["candidates"] if c["id"]=="C2")
        source_excerpt=(f'운영지원팀의 월간 보고 {b["monthly_reports"]}건에서 초안 작성은 {candidate["current_task_hours"]}시간, '
                        f'{candidate["flag_type"]}는 {candidate["flagged_documents"]}건입니다. '
                        f'자료 준비도는 {candidate["data_readiness"]}/5점, 실행 가능성은 {candidate["feasibility"]}/5점입니다.')
        part.append('<div class="surface"><h3>대조할 실습 원본</h3><p>처리 18건 · 비용 30만원 · 반품 수량 빈칸</p><p>초안에는 “반품 0건”이라고 적혔습니다. 원본 위치와 보류 이유, 승인 전에 확인할 사람을 두 번째 칸에 쓰세요.</p></div>')
        part.append('<div class="form-stack">'+field("practice_data","1. 초안 작성 전에 확정할 자료")+field("practice_review","2. 사람이 확인할 내용")+field("practice_decision","3. 계속·수정·중단을 정할 기준")+'</div><details><summary>작성한 뒤 확인 예시 열기</summary><div class="detail-body"><ol>'+"".join("<li>%s</li>"%esc(t) for t in s["sample_answer"])+'</ol><p id="practice-original-record" hidden><strong>대조할 원문 · 대표팀의 시험 전 기록</strong><br>'+esc(source_excerpt)+'</p><p id="practice-check">내 답에서 빠진 점이 있으면 위 칸에 덧붙이세요.</p></div></details>')
    elif sid=="AX06":
        choices="".join('<label class="choice"><input type="radio" name="candidate" data-field="candidate" value="%s"><span>%s</span></label>'%(esc(c["id"]),esc(candidate_labels[c["id"]])) for c in data["candidates"])
        part.append('<fieldset><legend>먼저 시험할 업무</legend><div class="choice-grid">'+choices+'</div></fieldset><div class="form-stack">'+field("reason_one","선택 이유 1","한 달에 얼마나 자주 하는 일인가요?")+field("reason_two","선택 이유 2","쓸 수 있는 자료나 함께할 담당자가 있나요?")+field("unconfirmed","담당자에게 먼저 물어볼 것")+'</div>')
    elif sid=="AX07":
        part.append('<p class="selection-note" id="chosen-project">위에서 먼저 시험할 과제를 골라 주세요.</p><div class="plan-grid">'+field("plan_scope","과제·범위","어느 단계의 어떤 문서로 시험하나요? 제외할 문서도 적어 주세요.")+field("plan_roles","담당·지원","누가 실행하고 누가 최종 검토하나요? 4주 일정과 함께 자료 사용 승인과 공통 양식을 맡을 사람도 적어 주세요.")+field("plan_measure","확인","시험 전에는 한 건에 132분이 걸렸고 20건 중 4건에 최종 오류가 남았습니다. 4주 뒤 누가 같은 기준으로 두 값을 다시 잴까요?")+field("plan_decision","후속 결정","어떤 결과면 계속하고, 어떤 결과면 바꾸거나 멈출까요? 다음 점검일도 적어 주세요.")+'</div>')
    elif sid=="AX08":
        checks="".join('<label class="check"><input type="checkbox" data-field="self_%s"><span>%s</span></label>'%(i,esc(t)) for i,t in enumerate(data["assessment_criteria"]))
        part.append('<fieldset><legend>내가 직접 확인한 항목에 표시</legend><div class="form-stack">'+checks+'</div></fieldset>'+field("revision","검토 후 바꾼 한 곳","어떤 질문을 받고 무엇을 고쳤나요? 더 확인할 조건이 있으면 함께 적어 주세요."))
    elif sid=="AX09":
        part.append('<div class="plan-grid">'+field("next_indicator","다음 보고 주기에 확인할 지표")+field("next_review","첫 점검 시점과 담당")+field("reuse_scope","다른 팀도 이 방법을 쓰려면","업무와 팀 이름을 적으세요. 그 팀이 양식에서 살펴본 항목 수, 그대로 쓸 수 있는 항목 수, 따로 처리할 예외를 남기세요.")+'</div><div class="stage-tools">'+button("download-plan","내 실행계획 내려받기","primary")+button("download-json","작성 내용 JSON 받기")+'</div><p id="save-state" role="status">이 브라우저에 임시 저장됩니다. 다른 기기에서 보려면 파일을 내려받으세요.</p>')
    part.append('<p class="activity-cue"><strong>할 일</strong> '+esc(s["activity"])+'</p></section>')
    sections.append("".join(part))
stream=io.StringIO(newline="")
writer=_hrd_writer(stream)
writer.writerow(["team_id","as_of","candidate_id","task_name","task_hours_monthly","report_count","flagged_documents","flag_definition","data_readiness","feasibility"])
for c in data["candidates"]:
    writer.writerow([b["team_id"],b["as_of"],c["id"],c["name"],c["current_task_hours"],b["monthly_reports"],c["flagged_documents"],c["flag_type"],c["data_readiness"],c["feasibility"]])
case_csv=stream.getvalue()
payload={"course":data,"caseCSV":case_csv,"sourceHash":source_hash,"nextPracticeCue":next_practice_cue,"candidateNames":candidate_names}
theme=(DESIGN/"01_교원테마.css").read_text()
font=base64.b64encode((DESIGN/"02_NotoSansKR.woff2").read_bytes()).decode()
theme=theme.replace("url('02_NotoSansKR.woff2')","url('data:font/woff2;base64,"+font+"')")
styles="\n".join([(DESIGN/"07_AstryxUI.css").read_text(),theme,(DESIGN/"05_Astryx보완.css").read_text(),(ROOT/"12_시연/00_강의안내/08_시연화면.css").read_text()])
styles+="""
.sr-only{position:absolute;inline-size:1px;block-size:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.activity-page .task-list{list-style:disc}
.activity-page .table-scroll{overflow-x:auto;border:1px solid var(--kyowon-border);border-radius:.5rem;margin-block:1rem 1.5rem}
.activity-page table{border-collapse:collapse;inline-size:100%;min-inline-size:31rem}
.activity-page th,.activity-page td{text-align:start;padding:.8rem 1rem;border-block-end:1px solid var(--kyowon-border);vertical-align:top}
.activity-page thead{background:var(--kyowon-soft)}
.activity-page tbody th{font-weight:650}
.activity-page tbody tr:last-child>*{border-block-end:0}
.table-hint,.field-hint{color:var(--kyowon-muted)}
.candidate-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1rem;margin-block:1.5rem}
.candidate{padding:1.25rem;background:var(--kyowon-soft);border-radius:.75rem}
.candidate p:last-child{margin:0}
.example-note,.selection-note{padding:1rem 1.25rem;background:var(--kyowon-orange-soft);border-radius:.5rem}
.form-stack{display:grid;gap:1.5rem;margin-block:1.5rem}
.field{display:grid;gap:.5rem}.field label{font-weight:650}.field p{margin:0}
.plan-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1.5rem;margin-block:1.5rem}
.activity-page fieldset{border:1px solid var(--kyowon-border);border-radius:.75rem;padding:1.25rem;margin-block:1.5rem}
.activity-page legend{font-weight:650;padding-inline:.5rem;font-size:1rem}
.choice-grid{display:flex;flex-wrap:wrap;gap:1rem}
.choice,.check{display:flex;gap:.75rem;align-items:flex-start;cursor:pointer}
.choice input,.check input{margin-block-start:.35em;inline-size:1.25rem;block-size:1.25rem;flex-shrink:0;accent-color:var(--kyowon-link)}
.activity-cue{border-inline-start:.2rem solid var(--kyowon-orange);padding-inline-start:1rem;margin-block-start:1.75rem!important}
.activity-page .page-footer details{margin-block:1rem}.activity-page .page-footer pre{font-size:1rem;white-space:pre-wrap;overflow-wrap:anywhere}
@media(max-width:70rem){.candidate-grid{grid-template-columns:minmax(0,1fr)}}
@media(max-width:44rem){.plan-grid{grid-template-columns:minmax(0,1fr)}.activity-page fieldset{padding:1rem}}
"""
script=r"""
(function(){
'use strict';
const payload=JSON.parse(document.getElementById('activity-data').textContent);
const course=payload.course,inputs=Array.from(document.querySelectorAll('[data-field]'));
const nextEdition=new URLSearchParams(location.search).get('edition')==='next';
const stateSuffix=':'+course.segment.id+':v1'+(nextEdition?':next':'');
const key='ax-lab:'+course.course_id+stateSuffix;
const legacyKey='ax-lab:SYN_AX_PRODUCTIVITY_2027_01'+stateSuffix;
if(nextEdition){
 const practice=document.getElementById('AX05');
 practice.querySelector('.stage-kicker span:last-child').textContent='4분 · 작성 3분 / 대조 1분';
 practice.querySelector('.activity-cue').lastChild.textContent=' '+payload.nextPracticeCue;
 practice.querySelector('summary').textContent='작성한 뒤 예시와 원문 열기';
 document.getElementById('practice-original-record').hidden=false;
 document.getElementById('practice-check').textContent='고친 답과 원문에서 찾은 근거를 위의 해당 칸에 함께 적어 주세요.';
}
const allowed=new Set(inputs.map(n=>n.dataset.field));
let values={},canStore=true,timer;
try{const saved=JSON.parse(localStorage.getItem(key)??localStorage.getItem(legacyKey)??'{}');if(saved&&typeof saved==='object'&&!Array.isArray(saved))Object.keys(saved).forEach(k=>{if(allowed.has(k)){if(k==='candidate'){if(['C1','C2','C3'].includes(saved[k]))values[k]=saved[k];}else if(k.startsWith('self_'))values[k]=saved[k]===true;else if(typeof saved[k]==='string')values[k]=saved[k].slice(0,4000);}});}catch(_){canStore=false;}
const byId=id=>document.getElementById(id);
function updateSelection(){const name=payload.candidateNames[values.candidate];byId('chosen-project').textContent=name?'선택한 과제: '+name:'위에서 먼저 시험할 과제를 골라 주세요.';}
function save(){try{localStorage.setItem(key,JSON.stringify(values));canStore=true;}catch(_){canStore=false;}byId('save-state').textContent=canStore?'이 브라우저에 임시 저장했습니다. 다른 기기에서 보려면 파일을 내려받으세요.':'임시 저장이 꺼져 있습니다. 창을 닫기 전에 파일을 내려받으세요.';}
inputs.forEach(n=>{const k=n.dataset.field;if(n.type==='radio')n.checked=values[k]===n.value;else if(n.type==='checkbox')n.checked=values[k]===true;else n.value=typeof values[k]==='string'?values[k]:'';n.addEventListener(n.type==='checkbox'||n.type==='radio'?'change':'input',()=>{values[k]=n.type==='checkbox'?n.checked:n.value;updateSelection();save();});});
updateSelection();if(!canStore)byId('save-state').textContent='임시 저장이 꺼져 있습니다. 창을 닫기 전에 파일을 내려받으세요.';
function notify(t){byId('toast').textContent=t;byId('toast').hidden=false;clearTimeout(timer);timer=setTimeout(()=>byId('toast').hidden=true,5000);}
function download(name,type,text){const blob=new Blob([text],{type}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);notify('다운로드를 시작했습니다. 파일을 열어 작성한 내용을 확인해 보세요.');}
function markdown(blank){const v=blank?{}:values,get=k=>v[k]||'(미작성)',candidateName=payload.candidateNames[v.candidate];
const lines=['# 우리 팀 AX 과제 선정과 실행계획 작성','',(nextEdition?'2027년 팀장 교육 · 다음 기수 활동지':'2027년 팀장 교육 · 개인 활동지'),'작성 상태: '+(blank?'빈 양식':'개인 작성 결과'),'사례: 운영지원팀 · 교육 전(7월 27일)','월 보고 20건, 취합 24시간·초안 12시간·검토 8시간. 총 44시간에 재작업 6시간 포함.','최종 오류 문서 20건 중 4건(20%).','','## 보고 초안에 필요한 세 가지 조건',...(nextEdition?[payload.nextPracticeCue]:[]),'확정할 자료: '+get('practice_data'),'사람의 검토: '+get('practice_review'),'후속 판단: '+get('practice_decision'),'','## 선택','과제: '+(candidateName||'(미선택)'),'이유 1: '+get('reason_one'),'이유 2: '+get('reason_two'),'확인할 조건: '+get('unconfirmed'),'','## 4주 실행계획','과제·범위: '+get('plan_scope'),'담당·지원: '+get('plan_roles'),'확인: '+get('plan_measure'),'후속 결정: '+get('plan_decision'),'','## 자기 확인'];
course.assessment_criteria.forEach((t,i)=>lines.push('- ['+(v['self_'+i]?'x':' ')+'] '+t));
lines.push('','검토 후 바꾼 곳: '+get('revision'),'','## 다음 점검','지표: '+get('next_indicator'),'시점·담당: '+get('next_review'),'다른 업무 적용·수신팀·재사용 범위: '+get('reuse_scope'),'','공통 설계: 03_교육과정설계/04_완성자료/03_교육자료_구성.json','원본 SHA-256: '+payload.sourceHash,'','');return lines.join('\n');}
if(window.HRD_ASTRYX)window.HRD_ASTRYX.upgradeButtons(document.querySelectorAll('button'));
byId('download-case').addEventListener('click',()=>download('03_대표팀_기초자료.csv','text/csv;charset=utf-8','\ufeff'+payload.caseCSV));
byId('download-blank').addEventListener('click',()=>download('04_팀장과제선정_빈활동지.md','text/markdown;charset=utf-8',markdown(true)));
byId('download-plan').addEventListener('click',()=>download('03_팀장과제선정_내실행계획.md','text/markdown;charset=utf-8',markdown(false)));
byId('download-json').addEventListener('click',()=>download('04_팀장과제선정_작성내용.json','application/json;charset=utf-8',JSON.stringify({course_id:course.course_id,segment_id:course.segment.id,...(nextEdition?{edition:'next'}:{}),status:'개인 작성 결과',saved_at:new Date().toISOString(),source_sha256:payload.sourceHash,values},null,2)));
const sections=Array.from(document.querySelectorAll('.stage-section')),nav=document.querySelector('.toc'),toc=document.querySelector('.toc-shell');let offset=24,queued=false,activeToc=null;
function current(){queued=false;const t=sections.filter(s=>s.getBoundingClientRect().top<=offset+40).slice(-1)[0]||sections[0];nav.querySelectorAll('a').forEach(a=>{if(a.hash==='#'+t.id)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');});if(activeToc!==t.id){activeToc=t.id;const link=nav.querySelector('[aria-current]'),box=matchMedia('(max-width:56rem)').matches?nav.querySelector('ol'):toc;if(link&&box){const a=link.getBoundingClientRect(),b=box.getBoundingClientRect();if(box.scrollWidth>box.clientWidth&&(a.left<b.left||a.right>b.right))box.scrollTo({left:box.scrollLeft+a.left-b.left-(box.clientWidth-a.width)/2,behavior:'auto'});else if(box.scrollHeight>box.clientHeight&&(a.top<b.top||a.bottom>b.bottom))box.scrollTo({top:box.scrollTop+a.top-b.top-(box.clientHeight-a.height)/2,behavior:'auto'});}}}
function schedule(){if(!queued){queued=true;requestAnimationFrame(current);}}
function measure(){offset=matchMedia('(max-width:56rem)').matches?toc.getBoundingClientRect().height+16:24;document.documentElement.style.setProperty('--ax-anchor',offset+'px');document.body.style.setProperty('--ax-anchor',offset+'px');schedule();}
nav.addEventListener('click',e=>{const a=e.target.closest('a');if(!a)return;const s=sections.find(x=>'#'+x.id===a.hash);if(!s)return;e.preventDefault();history.pushState(null,'',a.hash);s.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth',block:'start'});s.focus({preventScroll:true});});
window.addEventListener('scroll',schedule,{passive:true});window.addEventListener('resize',measure);if(window.ResizeObserver)new ResizeObserver(measure).observe(toc);measure();
if(location.hash){const s=sections.find(x=>'#'+x.id===location.hash);if(s)requestAnimationFrame(()=>s.scrollIntoView({block:'start'}));}
window.AX_ACTIVITY=Object.freeze({courseId:course.course_id,segmentId:course.segment.id,sectionIds:sections.map(s=>s.id),minutes:course.segment.minutes,sourceHash:payload.sourceHash});
})();
"""
bundle=(DESIGN/"06_AstryxUI.js").read_text().replace("</script","<\\/script")
license_text=(DESIGN/"03_OFL.txt").read_text()
document='''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>02_팀장과제선정_활동지</title><style>'''+styles+'''</style></head>
<body class="ax-page activity-page"><a class="skip-link" href="#AX01">본문으로 이동</a><header class="site-header"><a class="wordmark" href="#AX01">HRD <strong>× AI</strong></a><p>우리 팀 AX 과제 선정 · 학습활동</p></header><div class="page-shell"><aside class="toc-shell"><nav class="toc" aria-label="학습 순서"><p class="eyebrow">30분 학습활동</p><ol>'''+"".join(nav)+'''</ol></nav></aside><main>'''+"".join(sections)+'''</main></div>
<footer class="page-footer"><details><summary>자료 출처와 사용 안내</summary><p>공통 설계: 03_교육과정설계/04_완성자료/03_교육자료_구성.json</p><p>기초 수치: 02_교육요구분석/02_준비자료/05_팀업무_사전기록.csv에 수록한 운영지원팀의 교육 전(7월 27일) 기록. 공통 설계에서 추린 실습용 데이터입니다.</p><p>Noto Sans KR 글꼴과 Astryx 0.7.17 구성요소를 포함한 단일 HTML입니다.</p><p>설계 SHA-256: '''+source_hash+'''</p></details><details><summary>글꼴 이용조건</summary><pre>'''+esc(license_text)+'''</pre></details></footer><p id="toast" class="toast" role="status" aria-live="polite" hidden></p><script id="activity-data" type="application/json">'''+json.dumps(payload,ensure_ascii=False).replace("</","<\\/")+'''</script><script>'''+bundle+'''</script><script>'''+script.replace("</script","<\\/script")+'''</script></body></html>'''
DEST.parent.mkdir(parents=True,exist_ok=True)
DEST.write_bytes(document.encode("utf-8"))
prep=MODULE/"02_준비자료"; prep.mkdir(parents=True,exist_ok=True)
(prep/"01_교육자료_구성.json").write_bytes(raw)
design_doc=SOURCE.with_name("01_교육과정_설계안.md")
if design_doc.exists(): (prep/"02_교육과정_설계안.md").write_bytes(design_doc.read_bytes())
(prep/"03_대표팀_기초자료.csv").write_bytes(case_csv.encode("utf-8-sig"))
print(json.dumps({"file":str(DEST.relative_to(ROOT)),"bytes":DEST.stat().st_size,"scenes":len(slides),"minutes":sum(s["minutes"] for s in slides),"source_sha256":source_hash,"single_html":True,"browser_observation":"not performed"},ensure_ascii=False))
