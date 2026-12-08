"""AX 후기 분석값으로 강사 시연 화면 생성."""
from html import escape
import json
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
CLUSTER_FILE = "09_임베딩군집_스니펫.py"
EMBED_FILE = "10_문장임베딩_스니펫.py"

CSS = """
*{box-sizing:border-box}body{margin:0;color:#252525;background:white;font:17px/1.75 'Noto Sans KR','Apple SD Gothic Neo',sans-serif;overflow-wrap:anywhere}
main{width:min(960px,calc(100% - 36px));margin:auto;padding-bottom:60px}
header{padding:40px 0 22px}h1,h2,h3{line-height:1.36;letter-spacing:-.035em;color:#202020}
h1{font-size:clamp(30px,5vw,48px);margin:10px 0}h2{font-size:clamp(24px,3vw,31px);margin:0 0 12px}
h3{font-size:21px;margin:0 0 8px}section{border-top:1px solid #ddd;padding:28px 0}
.kicker,.accent{color:#903800;font-weight:700}.kicker{font-size:14px}.meta,.note,dt{color:#525252;font-size:15px}
blockquote{border-left:4px solid #ef6b13;margin:18px 0;padding:12px 18px;background:#fff5ec;font-weight:600}
figure{margin:16px 0}figcaption{font-weight:700;margin-bottom:6px}.wrap{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px}th,td{text-align:left;vertical-align:top;border-bottom:1px solid #ddd;padding:8px}
th{background:#f5f5f3}.profiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:16px}
article,details{border:1px solid #ddd;border-radius:12px;padding:17px}article blockquote{font-size:16px}article strong{font-weight:700}
dl{margin:10px 0}dd{margin:1px 0 12px}summary{cursor:pointer;font-weight:650}details{margin:14px 0}
button,a{font:inherit}button{padding:8px 14px;cursor:pointer;background:#fff;border:1px solid #a64300;border-radius:6px;color:#842f00;font-weight:650}
a{color:#873300;text-underline-offset:4px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f6f6f4;padding:16px;border-radius:8px;font:15px/1.7 'SFMono-Regular',Consolas,monospace}
.status{display:inline-block;margin-left:10px;font-size:14px}footer{font-size:14px;color:#555}p{margin:10px 0}
.code-actions{display:flex;align-items:center;flex-wrap:wrap;gap:8px 16px;margin:14px 0 4px}.code-actions .status{margin-left:0}
.source-code{max-height:27em;overflow:auto;tab-size:4}.run-zone{margin:18px 0 8px}.run-zone button{background:#8b3d08;color:#fff}
#cluster-run-status:empty{display:none}section[id]{scroll-margin-top:16px}
#cluster-visual-status{color:#75421e;font-size:.94rem;font-weight:650;margin:20px 0 2px}
.cluster-downloads a{display:inline-block;margin-right:18px}.cluster-downloads a[hidden]{display:none}
#cluster-visual[hidden]{display:none}.cluster-static-preview img{display:block;max-width:100%;height:auto}
@media(max-width:520px){body{font-size:16px}header{padding-top:22px}th,td{padding:7px 4px}table{font-size:14px}}
"""

COPY_SCRIPT = """
document.addEventListener('click',async(event)=>{
  const button=event.target.closest('button[data-copy]');
  if(!button)return;
  const source=document.getElementById(button.dataset.copy);
  const status=button.nextElementSibling;
  let copied=false;
  try{await navigator.clipboard.writeText(source.textContent);copied=true;}catch{
    const panel=source.closest('details'); if(panel)panel.open=true;
    const range=document.createRange();range.selectNodeContents(source);
    const selection=window.getSelection();selection.removeAllRanges();selection.addRange(range);
    try{copied=document.execCommand('copy');}catch{}
    if(copied)selection.removeAllRanges();
  }
  status.textContent=copied?'복사 완료':'선택한 내용을 Ctrl+C 또는 ⌘C로 복사하세요.';
});
"""


def table(headers, rows):
    top = "".join(f'<th scope="col">{escape(str(h))}</th>' for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{escape(str(x))}</td>" for x in row) + "</tr>" for row in rows)
    return f'<div class="wrap"><table><thead><tr>{top}</tr></thead><tbody>{body}</tbody></table></div>'


def copy_panel(key, label, content):
    return (f'<button type="button" data-copy="{key}">{label}</button>'
            f'<span role="status" class="status"></span><pre id="{key}">{escape(content)}</pre>')


def code_panel(key, filename, label):
    code = (SOURCE / filename).read_text(encoding="utf-8")
    source_marker = ' data-cluster-python' if key == "cluster-python" else ""
    return (f'<div class="code-actions"><button type="button" data-copy="{key}">{label} 코드 복사</button>'
            f'<span role="status" class="status"></span><a href="{filename}" download>Python 파일 내려받기</a></div>'
            f'<details><summary>Python 소스 펼치기</summary><pre id="{key}" class="source-code" tabindex="0"{source_marker}>'
            f'{escape(code)}</pre></details>')


def terminal_commands(key, filename, option=""):
    script = f'"./{filename}"{option}'
    return (copy_panel(key + "-mac", "macOS 명령 복사", "python3 " + script)
            + copy_panel(key + "-win", "Windows PowerShell 명령 복사", "python " + script))


def render(s, features, by_text, prompt, command, powershell, survey_href, visualization, response_label):
    # Keep source text literal in the JSON script without allowing an HTML closing tag.
    preview = json.dumps(visualization, ensure_ascii=False, allow_nan=False, separators=(",", ":")).replace("<", "\\u003c")
    chart_css = (SOURCE / "14_군집시각화.css").read_text(encoding="utf-8")
    scripts = ["15_병합과정.js", "13_군집시각화.js", "11_브라우저군집_실행.js"]
    chart_js = "\n".join((SOURCE / filename).read_text(encoding="utf-8") for filename in scripts)
    kote, cluster = s["kote"], s["clustering"]
    cards = []
    for p in s["profiles"]:
        members = table(["응답 예시", "고유 원문", "응답 건수"],
                        [(response_label(m["example_id"]), m["text"], m["n_responses"]) for m in p["members"]])
        cards.append(f"""<article><p class="kicker">{p['id']} · 고유 {p['n_unique']}문장 · {p['n_responses']}건</p>
<h3>{escape(p['name'])}</h3><blockquote>{escape(p['representative_text'])}</blockquote>
<p class="meta">군집 안의 다른 후기들과 평균 거리가 가장 짧은 문장 · {escape(response_label(p['representative_id']))}</p><p>{escape(p['interpretation'])}</p>
<dl><dt>개선 후보</dt><dd>{escape(p['action'])}</dd><dt>담당 역할</dt><dd>{escape(p['owner'])}</dd>
<dt>30일 뒤에 확인할 지표</dt><dd>{escape(p['indicator'])}</dd></dl><details><summary>이 군집의 모든 고유 문장</summary>{members}</details></article>""")
    sens = []
    for entry in [kote, *kote["sensitivity"]]:
        counts = {item["label"]: item["n_responses"] for item in entry["top_labels"]}
        sens.append((entry["threshold"], entry["n_unlabeled"], entry["n_multilabel"],
                     entry["n_none_with_others"], counts.get("안타까움/실망", 0)))
    sensitivity = table(["임계값", "기준을 넘은 감정 없음", "복수 라벨", "‘없음’과 다른 감정 동시", "안타까움/실망"], sens)
    candidates = table(["군집 수", "최소 군집 크기(고유 문장)", "평균 실루엣"],
                       [(r["k"], r["min_unique"], f"{r['silhouette']:.3f}") for r in cluster["candidates"]])
    label_table = table(["시연 임계값 이상 라벨", "응답 건수", "고유 문장 수"],
                        [(q["label"], q["n_responses"], q["n_unique"]) for q in kote["top_labels"][:5]])
    mixed = ""
    example_id = "AX_S004"
    example = next((i for i, t in enumerate(features["texts"]) if example_id in by_text[t]), None)
    if example is not None:
        selected = sorted(zip(features["labels"], features["emotions"][example]), key=lambda x: -x[1])
        votes = " · ".join(f"{lab} {score:.3f}" for lab, score in selected if score >= kote["threshold"])
        sentence = features["texts"][example]
        reading = ""
        if sentence == "연습은 유용했지만 화면 전환이 빨라 다시 확인할 시간이 부족했습니다.":
            reading = "<p>이 응답자는 연습이 유용했다고 했습니다. 부족했던 건 다음 화면으로 넘어가기 전에 결과를 다시 볼 시간입니다. 다음 기수에서는 같은 연습을 두고 화면을 넘기는 시점을 바꿔 볼 수 있습니다.</p>"
        mixed = f'<blockquote>{escape(sentence)}</blockquote><p class="meta">{response_label(example_id)} · 임계값 이상 {escape(votes)}</p>{reading}'
    p = s['provenance']
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>후기에서 현업 적용 조건 읽기</title><style>{CSS}\n{chart_css}</style></head><body><main>
<header><p class="kicker">2027년 팀장 교육</p><h1>후기에서 현업 적용 조건 읽기</h1>
<p>실습용 데이터입니다. 설문 {s['n_total']}건 중 주관식 답변은 {s['n_valid']}건이고 {s['n_missing']}건은 빈칸입니다. 반복된 문장을 한 번씩만 세면 {s['n_unique']}개입니다.</p></header>
<section><h2>한 문장에 담긴 두 가지 평가</h2>{mixed}
<details><summary>KOTE 집계와 임계값별 변화</summary>
<p>KOTE는 감정 44개에 각각 점수(sigmoid)를 매깁니다. {kote['threshold']}점 이상을 후보로 잡으면 한 후기에 두 개 이상이 표시되는 경우가 {kote['n_multilabel']}건입니다. ‘없음’도 독립된 후보이므로 다른 감정과 함께 나올 수 있습니다. 응답 건수에는 같은 문장이 나온 횟수도 포함합니다.</p>
{label_table}<figure><figcaption>임계값 민감도 · 유효 후기 {s['n_valid']}건 기준</figcaption>{sensitivity}</figure>
<p class="note">이 모델은 한국어 온라인 댓글로 학습했습니다. 교육 후기에서의 정확도는 검증되지 않았으므로, 점수가 높게 나온 문장을 골라 원문을 다시 읽는 데 사용합니다.</p></details></section>
<section id="run-clusters"><h2>문장 임베딩으로 후기 군집 직접 계산</h2>
<p>아래 버튼을 눌러 보세요. Python이 E5 문장 벡터 사이의 코사인 거리를 구하고, 평균연결법으로 가까운 문장부터 묶습니다. 군집도의 점을 누르면 그 후기가 몇 번 나왔는지 알 수 있습니다.</p>
<div class="run-zone"><button id="run-python-cluster" type="button" data-runtime-url="12_Pyodide/">이 페이지에서 Python 실행</button>
<p id="cluster-run-status" role="status"></p>
<div class="cluster-downloads"><a id="cluster-run-download" hidden download="01_후기문장별_군집.csv">결과 CSV 저장</a>
<a id="cluster-svg-download" hidden download="02_후기군집도.svg">군집도 SVG 저장</a></div></div>
<p id="cluster-visual-status" hidden></p><section id="cluster-visual" hidden aria-label="군집 계산 시각화"></section>
<noscript><figure class="cluster-static-preview"><figcaption>사전 계산 결과 · 후기 문장 분포</figcaption>
<img src="16_후기군집_미리보기.svg" alt="두 주성분에 투영한 후기 군집도. 군집별 대표 문장은 아래 원문 표에서 확인할 수 있습니다."></figure></noscript>
<details id="cluster-run-log" hidden><summary>Python 실행 기록</summary><pre id="cluster-run-output"></pre></details>
{code_panel("cluster-python", CLUSTER_FILE, "군집분석")}
<details><summary>VS Code·노트북에서 같은 코드 실행</summary>
<ol><li>복제한 저장소의 루트 폴더를 VS Code에서 엽니다. 개별 다운로드 시에는 <a data-survey-input href="{escape(survey_href, quote=True)}" download>반응설문 CSV</a>와
<a data-embedding-input href="05_문장별모델값.json" download>문장 임베딩 JSON</a>을 같은 작업 폴더에 둡니다.</li>
<li>Python 노트북 셀에 복사한 코드를 붙여넣고 <kbd>Shift</kbd> + <kbd>Enter</kbd>로 실행합니다.
VS Code에서는 <code>.py</code> 파일에 붙여넣어 저장하고 <strong>Run Python File</strong>을 누릅니다. Python 3.10 이상, 표준 라이브러리 사용.</li>
<li>출력에서 군집 수·실루엣·대표 문장을 확인합니다. <code>후기군집실습/</code>의 <code>군집도.svg</code>를 열어 문장 분포를 보고, <code>문장별_군집.csv</code>에서 원문을 골라 다음 요청문에 첨부합니다. Python 노트북에서는 셀 출력에도 군집도가 표시됩니다.
저장소에서 실행하면 <code>08_실습산출물/05_AX시연/</code> 아래에 저장합니다.</li></ol>
<p>파일로 실행하려면 내려받은 Python·CSV·JSON 파일이 있는 폴더에서 터미널을 열고, 운영체제에 맞는 명령을 복사합니다.</p>
{terminal_commands("cluster-file", CLUSTER_FILE)}</details>
</section><section><h2>비슷한 후기의 업무 조건</h2>
<p>384차원 E5 문장 벡터에 코사인 거리와 평균연결법을 적용해 {cluster['k']}개 묶음을 얻었습니다. 군집들이 얼마나 잘 나뉘었는지를 나타내는 실루엣 값은 {cluster['silhouette']:.3f}으로 낮습니다. 아래 대표 후기와 같은 묶음의 다른 후기를 읽고, 제안한 지원이 어느 문장에 들어맞는지 살펴보세요.</p>
<div class="profiles">{''.join(cards)}</div>
<details><summary>군집 수 선정과 민감도</summary>{candidates}
<p>{escape(cluster['selection'])} 문장을 하나씩 빼고 같은 수의 군집으로 다시 묶었습니다. 남은 문장이 기존과 얼마나 비슷하게 묶였는지 나타내는 조정 랜드지수(ARI)는 평균 {cluster['loo_ari_mean']:.3f}, 범위 {cluster['loo_ari_min']:.3f}~{cluster['loo_ari_max']:.3f}입니다.</p>
<p class="note">ARI가 1이면 남은 문장이 처음과 똑같이 묶였다는 뜻입니다. 어떤 후기를 뺐느냐에 따라 구성이 바뀌므로 군집 이름은 참고용으로 읽으세요.</p></details></section>
<section id="embed-text"><h2>원문에서 문장 임베딩 재생성</h2>
<p>설문에서 빈칸과 중복 문장을 빼고 multilingual-e5-small로 문장 벡터를 만듭니다. 새로 저장한 <code>내_문장임베딩.json</code>을 위 군집 코드가 우선 읽습니다.</p>
{code_panel("embedding-python", EMBED_FILE, "E5 임베딩")}
<details><summary>모델 준비와 실행 방법</summary>
<p>로컬 Python 환경에서 torch·transformers를 준비합니다. 이번 시연 환경은 Python {escape(str(p['python']))}, torch {escape(str(p['versions']['torch']))}, transformers {escape(str(p['versions']['transformers']))}입니다.
복제한 저장소의 루트 또는 설문 CSV가 있는 폴더에서 실행합니다. 모델이 로컬에 있으면 그대로 실행하고, 처음 받을 때는 노트북의 <code>allow_download</code>를 <code>True</code>로 바꾸거나 실행 명령 끝에 <code>--download-model</code>을 붙입니다.
15개 문장 × 384차원 출력 후 <a href="#run-clusters">군집 코드</a>를 같은 환경에서 실행합니다.</p>
<p>Python 파일과 CSV를 같은 폴더에 둡니다. 모델을 처음 받을 때는 아래 명령을 실행하세요.</p>
{terminal_commands("first-e5", EMBED_FILE, " --download-model")}
<p>모델을 이미 받아 두었다면 다음 명령을 사용하세요.</p>
{terminal_commands("cached-e5", EMBED_FILE)}</details>
</section><section><h2>최종보고서로 넘길 개선안</h2>
<p>아래 두 파일과 직접 계산한 문장별 군집 CSV를 내려받으세요. 앞 단계의 운영일지와 설계안도 첨부한 뒤 후속 요청문을 입력합니다. 바꾸기로 한 일은 누가 맡고, 30일 뒤 무엇을 확인할지 평가 메모에 적습니다.</p>
<p><a href="02_분석요약.json" download>분석요약 JSON</a>　<a href="03_후기별결과.csv" download>후기별 근거 CSV</a></p>
{copy_panel('next-prompt','후속 요청문 복사',prompt)}
<details><summary>강사용 군집 재실행</summary><p>저장소의 첫 폴더에서 아래 명령을 실행하면 보관된 모델 출력으로 군집과 후기별 결과를 다시 계산합니다.</p>
{copy_panel('run-command','macOS 명령 복사',command)}
<p>Windows에서는 Python 환경을 활성화한 뒤 PowerShell에서 실행하세요.</p>
{copy_panel('run-powershell','Windows PowerShell 명령 복사',powershell)}</details></section>
<footer><p>모델 출처　<a href="https://huggingface.co/{s['kote_model']}/tree/{p['kote_revision']}">KOTE 분류기</a> ·
<a href="https://huggingface.co/{s['embedding_model']}/tree/{p['embedding_revision']}">multilingual-e5-small</a> · <a href="12_Pyodide/LICENSE-Pyodide">Pyodide 0.27.7 라이선스</a></p></footer>
</main><script id="cluster-preview-data" type="application/json">{preview}</script>
<script>{COPY_SCRIPT}</script><script>{chart_js}</script></body></html>"""
