"""Build an offline view from saved model outputs and the bundled course theme."""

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
import html
import json
import re
import tempfile

ROOT=Path(__file__).resolve().parent
RESULT=ROOT/"07_실행결과"

def load_json(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None

def load_csv(path):
    if not path.exists():return []
    with path.open(encoding="utf-8-sig",newline="") as f:return list(_hrd_dict_reader(f))

def e(x):return html.escape(str(x))

def setup_plots(font_file=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.font_manager as fm
    font_scope = None
    family = None
    if font_file is not None:
        from fontTools.ttLib import TTFont
        from fontTools.varLib.instancer import instantiateVariableFont
        source = TTFont(font_file)
        if "fvar" in source and any(axis.axisTag == "wght" for axis in source["fvar"].axes):
            font_scope = tempfile.TemporaryDirectory(prefix="hrd-text-font-")
            for weight in (400, 700):
                instance = instantiateVariableFont(source, {"wght": weight}, inplace=False, updateFontNames=True)
                target = Path(font_scope.name) / f"NotoSansKR-{weight}.ttf"
                instance.save(target)
                fm.fontManager.addfont(target)
                if weight == 400:
                    family = fm.FontProperties(fname=target).get_name()
        else:
            fm.fontManager.addfont(font_file)
            family = fm.FontProperties(fname=font_file).get_name()
    families = {font.name for font in fm.fontManager.ttflist}
    family = family or next((x for x in ["Noto Sans KR", "Noto Sans CJK KR", "Noto Sans CJK JP", "Apple SD Gothic Neo", "Malgun Gothic"] if x in families), "DejaVu Sans")
    plt.rcParams.update({"font.family":family,"font.size":12,"axes.unicode_minus":False,
                         "svg.fonttype":"path","svg.hashsalt":"hrd-text-demo-20261201",
                         "figure.facecolor":"white","axes.facecolor":"white",
                         "text.color":"#333333","axes.labelcolor":"#333333",
                         "xtick.color":"#333333","ytick.color":"#333333",
                         "axes.edgecolor":"#808080","grid.color":"#808080",
                         "axes.titlesize":17,"axes.titleweight":"bold"})
    return font_scope

def save_plot(path,draw):
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(9,4.8),layout="constrained")
    draw(ax)
    ax.spines[["top","right"]].set_visible(False)
    fig.savefig(path,format="svg",metadata={"Date":None})
    fig.savefig(path.with_suffix(".png"),dpi=160)
    plt.close(fig)
    svg=path.read_text(encoding="utf-8")
    # Standalone SVG is retained; embedded version starts at the SVG element.
    embedded=svg[svg.index("<svg"):]
    prefix="plot_"+hashlib.sha256(path.name.encode("utf-8")).hexdigest()[:10]+"_"
    ids={old:prefix+old for old in re.findall(r'\bid="([^"]+)"',embedded)}
    embedded=re.sub(r'\bid="([^"]+)"',lambda m:'id="'+ids[m.group(1)]+'"',embedded)
    embedded=re.sub(r'(href=["\'])#([^"\']+)(["\'])',
                    lambda m:m.group(1)+'#'+ids.get(m.group(2),m.group(2))+m.group(3),embedded)
    embedded=re.sub(r'url\(#([^)]+)\)',lambda m:'url(#'+ids.get(m.group(1),m.group(1))+')',embedded)
    return embedded

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font-file",type=Path,help="Noto Sans KR TTF 경로")
    args=parser.parse_args()
    font_scope=setup_plots(args.font_file)  # Preserve temporary font files through both chart saves.
    corpus=load_json(ROOT/"09_생성기록.json")
    kote=load_json(RESULT/"01_KOTE"/"03_KOTE_실행요약.json")
    examples=load_json(RESULT/"03_KOTE_예문"/"01_KOTE_문서별결과.json") or []
    stm=load_json(RESULT/"02_STM"/"09_STM_실행요약.json")
    diagrams=RESULT/"04_차트";diagrams.mkdir(parents=True,exist_ok=True)
    sections=[]
    if kote and kote.get("status")=="executed":
        top=kote["top_emotions"][:8]
        def draw(ax):
            y=list(reversed(range(len(top))))
            ax.barh(y,[x["documents"] for x in top],color="#FF7200",height=.65)
            ax.set_yticks(y,[x["label"] for x in top]);ax.set_xlim(0,kote["documents"]*1.08)
            ax.set_xlabel("해당 정서 점수가 0.4 이상인 문서 수 (중복 가능)")
            ax.set_title("KOTE: 정서별 기준 충족 문서 수",loc="left",pad=18)
            for y0,item in zip(y,top):ax.text(item["documents"]+5,y0,str(item["documents"]),va="center")
            ax.grid(axis="x",alpha=.15);ax.set_axisbelow(True)
        chart=save_plot(diagrams/"01_KOTE_상위정서.svg",draw)
        sections.append(f'''<section id="emotion"><p class="eyebrow">KOTE · 정서별 점수</p>
        <h2>한 후기에는 어떤 감정이 함께 담겼을까요?</h2>
        <p>실습용 후기 {kote['documents']}건에 KOTE를 적용했습니다. 막대는 해당 감정의 점수가 0.4 이상인 후기 수입니다. 감정 두 가지가 기준을 넘은 후기는 두 막대에 모두 들어갑니다.</p>
        <div class="plot">{chart}</div><p class="note">아래에서 후기 한 건을 골라 표시된 감정의 단서가 되는 표현을 찾아보세요.</p></section>''')
    else:
        sections.append('<section id="emotion"><h2>KOTE 결과 미실행</h2><p>05_KOTE_실행.py 실행 후 실제 결과 표시.</p></section>')
    if examples:
        options="".join(f'<option value="{i}">{e(x["document_id"])} · {e(x["text"][:27])}…</option>' for i,x in enumerate(examples))
        sections.append(f'''<section id="examples"><p class="eyebrow">원문 대조 · 실습 예문 8개</p><h2>모델은 이 문장의 어떤 표현을 읽었을까요?</h2>
        <label for="example">검토 문장 선택</label><select id="example">{options}</select>
        <div id="example-result" aria-live="polite"></div><p class="note">‘없음’과 다른 감정의 점수가 함께 높을 때는 문장 전체를 읽으세요. 반어나 부정 표현, 개선을 바라는 문구가 해석을 바꾸는지 살펴볼 수 있습니다.</p></section>''')
    if stm and stm.get("status")=="executed":
        contrast=stm["contrast_table"]
        def draw(ax):
            for r in contrast:
                y=5-r["topic"];mid=r["estimate"]*100;lo=r["ci_low"]*100;hi=r["ci_high"]*100
                ax.plot([lo,hi],[y,y],color="#FF7200",linewidth=3)
                ax.scatter([mid],[y],color="#333333",s=55,zorder=3)
            ax.axvline(0,color="#808080",linestyle="--",linewidth=1)
            ax.set_yticks([4,3,2,1],[f"토픽 {k}" for k in range(1,5)])
            ax.set_xlabel("사전 AI 경험 있음 − 없음: 예상 토픽 비중 차이 (%p), 95% 구간")
            ax.set_title("STM: 사전 AI 경험별 토픽 비중 차이",loc="left",pad=18)
            ax.grid(axis="x",alpha=.15);ax.set_axisbelow(True)
        chart=save_plot(diagrams/"02_STM_사전경험차이.svg",draw)
        topics=stm["topics"]
        representatives=load_csv(RESULT/"02_STM"/"04_토픽별대표원문.csv")
        cards=[]
        for t in topics:
            rep=next((r for r in representatives if int(r['topic'])==t['topic']),None)
            quote=f'<blockquote>{e(rep["text"])}</blockquote><p class="small">근거: {e(rep["document_id"])}</p>' if rep else ''
            cards.append(f'<article><h3>토픽 {t["topic"]} · 평균 비중 {t["mean_proportion"]*100:.1f}%</h3><p>{e(t["frex_words"])}</p>{quote}</article>')
        rows="".join(f'<tr><td>토픽 {r["topic"]}</td><td>{r["estimate"]*100:+.1f}%p</td><td>{r["ci_low"]*100:+.1f}~{r["ci_high"]*100:+.1f}%p</td></tr>' for r in contrast)
        sections.append(f'''<section id="topics"><p class="eyebrow">STM · 토픽 비중</p><h2>AI 경험에 따라 자주 언급한 주제가 달랐을까요?</h2>
        <p>그림은 직무와 근속을 고려했을 때 사전 AI 경험이 있는 집단과 없는 집단의 예상 토픽 비중 차이를 보여 줍니다.</p>
        <div class="plot">{chart}</div><table><thead><tr><th>토픽</th><th>차이</th><th>95% 구간</th></tr></thead><tbody>{rows}</tbody></table>
        <p class="note">비교 방향: 사전 경험 있음(1)−없음(0). 다른 공변량은 패키지의 기본 중앙값 처리 적용. 구간은 토픽 비중의 측정 불확실성을 반영. 모형 선택·전처리의 불확실성은 추가 검토.</p>
        <div class="cards">{''.join(cards)}</div><p>각 주제의 상위 단어와 대표 후기를 함께 읽고, 두 자료에 어울리는 이름을 붙여 보세요.</p></section>''')
        contents=load_csv(RESULT/"02_STM"/"05_직무별표현_별도모형.csv")
        crows="".join(f'<tr><td>{"현장" if r["content_level"]=="frontline" else "사무"}</td><td>{r["topic"]}</td><td>{e(r["top_words"])}</td></tr>' for r in contents)
        drows="".join(f'<tr><td>{r["K"]}</td><td>{r["semantic_coherence_mean"]:.2f}</td><td>{r["exclusivity_mean"]:.2f}</td><td>{"수렴" if r["converged"] else "미수렴"}</td></tr>' for r in stm["K_diagnostics"])
        sections.append(f'''<section id="content"><p class="eyebrow">직무별 표현 · 별도 STM content 모형</p><h2>같은 주제를 현장과 사무직에서는 어떻게 표현할까요?</h2>
        <p>이 표는 직무별 표현을 살핀 별도 모형의 결과입니다. 토픽 번호가 같아도 위 모형과 내용이 다를 수 있습니다. 대표 단어와 원문을 기준으로 비교하세요.</p>
        <div class="table-wrap"><table><thead><tr><th>직무</th><th>토픽</th><th>상위 단어</th></tr></thead><tbody>{crows}</tbody></table></div>
        <details><summary>토픽 수·초기값에 따른 민감도</summary>
        <table><thead><tr><th>K</th><th>평균 coherence</th><th>평균 exclusivity</th><th>수렴</th></tr></thead><tbody>{drows}</tbody></table>
        <p>K=4는 사전에 정한 시연 규격. 지표·대표 원문·다른 초기값의 결과를 함께 검토하여 해석 적절성 판단.</p>
        <p>보조 Random 초기값: {'수렴' if stm['stability']['alternative_converged'] else '미수렴'}. 평균 coherence {stm['stability']['alternative_mean_coherence']:.2f}. 초기값에 따른 토픽 내용·번호 변화는 대표 원문으로 재확인.</p></details></section>''')
    else:
        sections.append('<section id="topics"><h2>STM 결과 미실행</h2><p id="content">Rscript 06_STM_실행.R로 구조적 토픽 모형 적합 후 실제 결과 표시.</p></section>')
    script_data=json.dumps(examples,ensure_ascii=False).replace("</","<\\/")
    page='''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>교육 후기의 정서·주제 분석 · HRD AI</title><style>
    *{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#fff;color:#333;font:18px/1.75 var(--font-family-body,sans-serif)}main{width:min(1120px,100% - 40px);margin:auto}header{padding:64px 0 36px}h1{font-size:clamp(32px,5vw,54px);line-height:1.25;max-width:920px;letter-spacing:-.04em}h2{font-size:clamp(25px,3vw,34px);line-height:1.4}h3{font-size:21px}p{max-width:920px}.eyebrow{font-size:15px;font-weight:700;letter-spacing:.03em;color:#A43F00}.badge{background:#fff3e8;border-radius:30px;padding:5px 13px;font-size:15px;display:inline-block}.nav{position:sticky;top:0;display:flex;gap:10px 22px;flex-wrap:wrap;background:#fff;border-bottom:1px solid #e5e5e5;padding:16px 0;z-index:2}a{color:#A43F00;text-underline-offset:4px}.nav a{text-decoration:none;font-size:16px}section{background:#fff;padding:32px;border:1px solid #e5e5e5;border-radius:18px;margin:28px 0;scroll-margin-top:100px}.plot svg{display:block;width:100%;height:auto}.plot{margin:26px 0}.note,.small{font-size:15px;color:#666}.note{padding:15px 18px;background:#fff3e8;border-left:4px solid #FF7200;border-radius:0 8px 8px 0}select{width:100%;padding:13px 10px;border:1px solid #808080;border-radius:8px;font-size:17px;background:#fff;color:inherit;margin:12px 0}blockquote{border-left:3px solid #FF7200;margin:16px 0;padding:0 0 0 18px}article{padding:22px;background:#f7f7f7;border-radius:12px}.cards{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:24px}table{border-collapse:collapse;width:100%;font-size:16px}th,td{text-align:left;padding:12px;border-bottom:1px solid #e5e5e5}th{background:#f7f7f7}.table-wrap{overflow:auto}.scores{display:flex;gap:10px;flex-wrap:wrap}.scores span{padding:8px 12px;background:#fff3e8;border-radius:8px}.scores b{display:block;font-size:22px}summary{cursor:pointer;padding:18px 0;font-weight:650}footer{padding:30px 0 60px;color:#666;font-size:15px}button:focus-visible,a:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid #A43F00;outline-offset:4px}@media(max-width:700px){main{width:calc(100% - 28px)}section{padding:22px}.cards{grid-template-columns:1fr}header{padding-top:36px}.nav{gap:8px 16px}.nav a{font-size:14px}}@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}@media print{.nav{position:static}section{break-inside:avoid}.cards{display:block}details{display:block}}
    </style><link rel="stylesheet" href="../08_디자인/01_교원테마.css"></head><body><main><header><p class="eyebrow">HRD AI · 텍스트 평가 시연</p><h1>교육 후기의<br>정서·주제 분석</h1><p>후기 한 건에서 감정 표현을 읽고, 비슷한 경험을 쓴 사람들이 어떤 주제를 자주 꺼냈는지 살펴보세요.</p><span class="badge">교육 후기 600건 · 실습 자료</span></header><nav class="nav" aria-label="결과 목차"><a href="#emotion">정서 표현</a><a href="#examples">원문 대조</a><a href="#topics">주제와 사전 경험</a><a href="#content">직무별 표현</a><a href="00_시연안내.md">실행 안내</a></nav>'''+"".join(sections)+'''
    <footer>원문과 분석 결과를 근거로 교육 활동·운영 조건·현업 지원의 개선안 작성.<br><a href="12_출처.json">논문과 구현 출처</a> · <a href="13_결과검토_프롬프트.md">결과 검토 프롬프트</a></footer></main><script>
    const examples='''+script_data+''';
    const escapeHTML=(s)=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    function showExample(){const select=document.getElementById('example');if(!select)return;const r=examples[Number(select.value)];const node=document.getElementById('example-result');node.innerHTML='<blockquote>'+escapeHTML(r.text)+'</blockquote><div class="scores">'+r.top_three.map(x=>'<span>'+escapeHTML(x.label)+'<b>'+x.score.toFixed(3)+'</b></span>').join('')+'</div><p class="small">상위 3개 sigmoid 점수 · 44개 출력 라벨</p>';}
    document.getElementById('example')?.addEventListener('change',showExample);showExample();
    </script></body></html>'''
    (ROOT/"10_텍스트결과보기.html").write_text(page,encoding="utf-8")
    print(json.dumps({"html":"10_텍스트결과보기.html","kote_executed":bool(kote and kote.get("status")=="executed"),"stm_executed":bool(stm and stm.get("status")=="executed"),"examples":len(examples)},ensure_ascii=False))

if __name__=="__main__":main()