(function(){
'use strict';
const scriptURL=document.currentScript&&document.currentScript.src;
const repoBase=new URL('../../',scriptURL||location.href);
const flow=window.AX_DEMO_FLOW;
const lecture=window.HRD_UNIFIED_LECTURE;
const practiceSequence=(flow?.stages||[]).flatMap(stage=>(lecture?.practiceFlow?.stages?.[stage.id]?.practices||[]).map(practice=>({practice,stageId:stage.id,stageTitle:stage.title})));
const practicePositions=new Map(practiceSequence.map(({practice},index)=>[practice.id,index]));
const $=id=>document.getElementById(id);
const published=repoBase.protocol!=='file:'&&repoBase.pathname.endsWith('/materials/');
const pageURL=new URL(location.href);pageURL.hash='';
const stateNames={author_example:'완성 예시',executed:'실제 실행 결과',template:'빈 작성 양식',draft:'검토 전 초안',provided:'준비 자료'};
let toastTimer,dialogOrigin,scrollQueued=false,anchorOffset=24,currentStage=null;
function el(tag,text,cls){const n=document.createElement(tag);if(text!=null)n.textContent=text;if(cls)n.className=cls;return n;}
function button(id,label,action,primary=false){const b=el('button',label);if(id)b.id=id;b.type='button';b.dataset.action=action;b.dataset.astryxVariant=primary?'primary':'secondary';return b;}
function validPath(path){return typeof path==='string'&&/^(?:[0-9]{2}_[^/]+\/|00_Start_Windows\.cmd$)/.test(path)&&!/[\\\u0000\r\n?#:]/.test(path)&&path.split('/').every(p=>p&&p!=='.'&&p!=='..');}
function resourceURL(path){return validPath(path)?new URL(path.split('/').map(encodeURIComponent).join('/'),repoBase).href:'';}
function viewURL(path){if(!validPath(path))return '';if(path===lecture.canonical)return pageURL.href;return published&&path.endsWith('.md')?new URL('../reading/'+path.split('/').map(encodeURIComponent).join('/')+'.html',repoBase).href:resourceURL(path);}
function resolveOriginal(value){
 if(!value)return '';
 if(value.startsWith('#')){const id=value.slice(1);return '#'+(lecture.lessons.some(l=>l.id===id)?'lesson-'+id:id);}
 const url=new URL(value,new URL(lecture.base,repoBase));
 if(!['http:','https:','file:'].includes(url.protocol))return '';
 const rootPath=decodeURIComponent(repoBase.pathname),path=decodeURIComponent(url.pathname);
 if(url.origin!==repoBase.origin||!path.startsWith(rootPath))return ['http:','https:'].includes(url.protocol)?url.href:'';
 const local=path.slice(rootPath.length),resolved=viewURL(local);
 return resolved?resolved+url.search+url.hash:'';
}
function fragment(markup){
 const template=document.createElement('template');template.innerHTML=markup||'';
 template.content.querySelectorAll('a[href]').forEach(a=>{const href=resolveOriginal(a.getAttribute('href'));if(href){a.href=href;if(href.startsWith('#'))a.removeAttribute('target');}else a.removeAttribute('href');});
 template.content.querySelectorAll('img[src]').forEach(img=>{img.src=resolveOriginal(img.getAttribute('src'));img.loading='lazy';img.decoding='async';});
 template.content.querySelectorAll('h3').forEach(old=>{const n=el('h4');n.className=old.className;n.append(...old.childNodes);old.replaceWith(n);});
 template.content.querySelectorAll('table').forEach(table=>{const wrap=el('div',null,'table-wrap');wrap.tabIndex=0;wrap.setAttribute('role','region');wrap.setAttribute('aria-label','표 가로로 보기');table.replaceWith(wrap);wrap.append(table);});
 return template.content;
}
function asFile(value){return typeof value==='string'?{path:value,label:value.split('/').pop()}:value;}
function fileList(values){
 const list=el('ul',null,'file-list');
 for(const value of values||[]){const f=asFile(value);if(!f||!validPath(f.path))continue;
  const filename=f.filename||f.path.split('/').pop(),row=el('li',null,'file-row'),a=el('a',f.label||filename);
  a.href=viewURL(f.path);a.target='_blank';a.rel='noopener noreferrer';if(f.description)a.title=f.description;row.append(a);
  if(!f.path.endsWith('.html')){const download=el('a','내려받기','file-download');download.href=resourceURL(f.path);download.download=filename;download.setAttribute('aria-label',filename+' 내려받기');row.append(download);}
  list.append(row);
 }return list;
}
function requestParts(prompt){const parts=Array.isArray(prompt?.sections)&&prompt.sections.length?prompt.sections:prompt?.text?[{label:'기본 요청',text:prompt.text}]:[];return parts.filter(p=>p&&typeof p.text==='string'&&p.text.trim());}
function cleanLabel(label){return String(label||'요청문').replace(/^강사 시연 · /,'').replace(/^참여자 복습 · /,'');}
function copyPanel(stage,linked=[]){
 const coveredPrompts=new Set(linked.map(p=>(p.promptText||lecture.prompts[p.promptKey]?.text||'').trim()));
 const prompts=requestParts(stage.prompt).filter(p=>!coveredPrompts.has(p.text.trim())).map(p=>({...p,label:cleanLabel(p.label),target:p.text.startsWith('$literature-review')?'Codex 입력창':stage.id==='start'||p.label.includes('Enterprise')?'ChatGPT Enterprise':'ChatGPT Enterprise · Codex 입력창',source:stage.prompt.path}));
 const snippets=(stage.id==='start'?[]:stage.snippets||[]).map(p=>({...p,source:p.source||stage.reproduce}));
 const windows=snippets.filter(p=>p.kind!=='python'&&(!p.target.includes('macOS')||p.target.includes('PowerShell'))).map(p=>({...p,target:p.target.includes('PowerShell')?'Windows PowerShell':p.target}));
 const python=snippets.filter(p=>p.kind==='python');
 const choices=[...prompts,...windows,...python];if(!choices.length)return null;
 const panel=el('section',null,'copy-panel');panel.setAttribute('aria-labelledby','copy-heading-'+stage.id);
 const heading=el('h4',prompts.length?'다른 요청문과 실행 명령':'실행 명령과 Python 코드');heading.id='copy-heading-'+stage.id;
 const label=el('label','복사할 내용');label.htmlFor='demo-source-'+stage.id;
 const select=el('select');select.id=label.htmlFor;select.dataset.demoSource=stage.id;
 for(const [name,entries] of [['AI 요청문',prompts],['Windows 실행',windows],['Python 코드',python]]){
  if(!entries.length)continue;const group=el('optgroup');group.label=name;
  entries.forEach(item=>{const option=el('option',item.label+' · '+item.target);option.value=String(choices.indexOf(item));group.append(option);});select.append(group);
 }
 const toolbar=el('div',null,'demo-copy-tools'),copy=button('copy-'+stage.id,'선택 항목 복사','copy-choice',true),hint=el('p',null,'copy-destination'),code=el('pre',null,'prompt-text'),source=el('a','사용법과 원문 열기','source-link');
 code.tabIndex=0;source.target='_blank';source.rel='noopener noreferrer';
 function update(){const choice=choices[Number(select.value)]||choices[0];code.textContent=choice.text;hint.textContent='붙여넣을 곳 · '+choice.target+(choice.instructions?' · '+choice.instructions:'');source.href=viewURL(choice.source);source.hidden=!source.getAttribute('href');}
 select.addEventListener('change',update);
 panel.addEventListener('click',event=>{if(event.target.closest('button[data-action="copy-choice"]')){const c=choices[Number(select.value)]||choices[0];void copyText(c.text,c.target);}});
 toolbar.append(select,copy);panel.append(heading,label,toolbar,hint,code,source);update();return panel;
}
function screenshotFigure(shot){
 const figure=el('figure'),a=el('a'),img=el('img');
 a.href=resourceURL(shot.path);a.target='_blank';a.rel='noopener noreferrer';a.setAttribute('aria-label',shot.alt+' 원본 크기로 열기');
 img.width=shot.width;img.height=shot.height;img.alt=shot.alt;img.loading='lazy';img.decoding='async';img.src=a.href;a.append(img);
 figure.append(a,el('figcaption',shot.caption));return figure;
}
function renderScreenshots(stage,usedPaths=new Set()){
 const shots=(stage.screenshots||[]).filter(s=>validPath(s.path)&&!usedPaths.has(s.path));if(!shots.length)return null;
 const section=el('section',null,'operation-screens');section.id=stage.id+'-screenshots';
 section.append(el('h4','앱에서 확인할 화면'));
 shots.forEach(shot=>section.append(screenshotFigure(shot)));return section;
}
function renderBriefing(){
 const media=lecture.briefing;if(!media||!validPath(media.video)||!validPath(media.poster))return null;
 const section=el('section',null,'lecture-briefing');section.id='lecture-briefing';section.tabIndex=-1;section.setAttribute('aria-labelledby','lecture-briefing-title');
 const heading=el('h3','강의 흐름을 영상으로 먼저 살펴봅니다');heading.id='lecture-briefing-title';
 section.append(el('p','5분 30초 · 무음 자막 검토본','lesson-label'),heading,el('p','자료를 읽고, 요청하고, 결과를 검토하는 흐름을 짧게 살펴봅니다. 영상의 문서와 화면은 강의 내용을 설명하는 연출입니다. 음성 없이 자막으로 내용을 확인합니다.'));
 const video=el('video');video.controls=true;video.playsInline=true;video.preload='metadata';video.poster=resourceURL(media.poster);video.setAttribute('aria-label','강의 브리핑 · 5분 30초 무음 자막 검토본');
 const source=el('source');source.src=resourceURL(media.video);source.type='video/mp4';video.append(source);
 if(validPath(media.captions)){const captions=el('track');captions.kind='captions';captions.src=resourceURL(media.captions);captions.srclang='ko';captions.label='한국어 자막';video.append(captions);}
 const fallback=el('a','브리핑 영상 파일 열기');fallback.href=source.src;video.append(fallback);section.append(video);
 const links=el('div',null,'briefing-links'),open=el('a','영상만 크게 열기');open.href=source.src;open.target='_blank';open.rel='noopener noreferrer';links.append(open);
 if(validPath(media.guide)){const guide=el('a','브리핑 대본 읽기');guide.href=viewURL(media.guide);guide.target='_blank';guide.rel='noopener noreferrer';links.append(guide);}
 section.append(links);return section;
}
function projectSkillURL(file){
 const path=file.path;if(file.projectSkill!==true||typeof path!=='string'||!/^\.agents\/skills\/(literature-review|script-to-motion)\/(?:[^/]+\/)*[^/]+\.md$/.test(path)||path.split('/').some(part=>part==='.'||part==='..'))return '';
 const expected='https://github.com/01chungee10/HRDLecture-Kyowon/blob/main/'+path;return file.href===expected?expected:'';
}
function practiceFiles(values){
 const list=el('ul',null,'practice-files');
 for(const value of values||[]){
  const f=typeof value==='string'?{path:value,label:value,kind:'learner_output'}:value;if(!f)continue;
  const kind=f.kind||'clone_file',filename=f.filename||f.path?.split('/').pop()||f.label||'참조 자료',item=el('li'),head=el('div',null,'practice-file-head');
  const skillHref=projectSkillURL(f);
  if(kind==='clone_file'&&(validPath(f.path)||skillHref)){
   const a=el('a',filename);a.href=skillHref||viewURL(f.path);a.target='_blank';a.rel='noopener noreferrer';head.append(a);
   if(validPath(f.path)&&!/\.html$/i.test(f.path)){const download=el('a','내려받기','file-download');download.href=resourceURL(f.path);download.download=filename;download.setAttribute('aria-label',filename+' 내려받기');head.append(download);}
  }else head.append(el('strong',filename));
  const labels={clone_file:'제공 파일',learner_output:'내 실습 결과',external_state:'앱에서 준비'};
  head.append(el('span',labels[kind]||'참조 자료','practice-file-kind'));item.append(head);
  const detail=[f.label&&f.label!==filename?f.label:'',f.role||f.description||'',f.required===false?'선택 자료':''].filter(Boolean).join(' · ');if(detail)item.append(el('p',detail,'practice-file-note'));
  if(f.path&&f.path!==filename)item.append(el('code',f.path,'practice-output-path'));
  if(validPath(f.fallbackPath)){const fallback=el('p',null,'practice-fallback');fallback.append(document.createTextNode('내 결과가 없을 때 제공 예시: '));const a=el('a',f.fallbackPath.split('/').pop());a.href=viewURL(f.fallbackPath);a.target='_blank';a.rel='noopener noreferrer';fallback.append(a);item.append(fallback);}
  list.append(item);
 }return list;
}
function practicePrompt(practice){
 const prompt=practice.promptText||lecture.prompts[practice.promptKey]?.text||'';
 return [practice.promptPrefix,prompt].filter(Boolean).join('\n\n');
}
function practiceStep(number,title){
 const step=el('section',null,'practice-step'),heading=el('h5');heading.append(el('span',String(number),'practice-step-number'),document.createTextNode(title));step.append(heading);return step;
}
function renderPracticeScreenshots(practice,stage,usedPaths,step){
 const shotKeys=new Set((practice.screenshotIds||[]).filter(key=>(practice.screenshotSteps?.[key]||2)===step));
 const shots=(stage.screenshots||[]).filter(shot=>validPath(shot.path)&&[shot.id,shot.filename,shot.path].some(key=>shotKeys.has(key))&&!usedPaths.has(shot.path));
 if(!shots.length)return null;const pictures=el('div',null,'operation-screens practice-captures');
 shots.forEach(shot=>{pictures.append(screenshotFigure(shot));usedPaths.add(shot.path);});return pictures;
}
function practiceOrderLabel(practice){const position=practicePositions.get(practice.id);return '실습 '+String(position+1).padStart(2,'0')+' / '+practiceSequence.length;}
function renderPracticeSequence(practice,stage){
 const position=practicePositions.get(practice.id),previous=practiceSequence[position-1],next=practiceSequence[position+1];
 const nav=el('nav',null,'practice-sequence-nav');nav.setAttribute('aria-label','실습 진행 순서');
 if(previous){const back=el('a','이전 순서 · '+previous.practice.title,'practice-sequence-previous');back.href='#practice-'+previous.practice.id;nav.append(back);}
 if(next){const sameStage=next.stageId===stage.id,forward=el('a',(sameStage?'다음 순서 · ':'다음 단계 · ')+(sameStage?next.practice.title:next.stageTitle),'practice-sequence-next');forward.href='#'+(sameStage?'practice-'+next.practice.id:next.stageId);forward.dataset.sequenceNext=next.practice.id;nav.append(forward);}
 else nav.append(el('p','마지막 실습입니다. 저장한 내 결과를 확인하고 필요한 자료를 정리합니다.','practice-sequence-end'));
 return nav;
}
function renderLinkedPractice(practice,stage,usedPaths){
 const article=el('article',null,'linked-practice');article.id='practice-'+practice.id;article.tabIndex=-1;article.dataset.practice=practice.id;
 const heading=el('h4',practice.title);heading.id=article.id+'-title';article.setAttribute('aria-labelledby',heading.id);
 const progress=el('div',null,'practice-progress');progress.append(el('p',practiceOrderLabel(practice),'practice-order'));
 if(practice.optional)progress.append(el('p','선택 실습','lesson-label'));article.append(progress);
 const app=el('p',null,'practice-app');app.append(el('strong','지금 열 앱 · '),document.createTextNode(practice.targetApp||lecture.prompts[practice.promptKey]?.target||'AI 대화'));
 article.append(heading,app);
 if(practice.description)article.append(el('p',practice.description));
 const command=practice.kind==='command',python=practice.kind==='python',workflow=practice.kind==='workflow',prepare=practiceStep(1,'참조 파일을 열고 준비합니다');
 if(practice.inputs?.length)prepare.append(practiceFiles(practice.inputs));else prepare.append(el('p',practice.prepareNote||'이 단계에서 사용할 앱과 강의 폴더를 엽니다.'));
 const preparedScreens=renderPracticeScreenshots(practice,stage,usedPaths,1);if(preparedScreens)prepare.append(preparedScreens);article.append(prepare);
 const attach=practiceStep(2,practice.fileMode==='workspace'?'Codex에서 작업 폴더와 참조 경로를 확인합니다':command||python?'작업 폴더와 실행 환경을 확인합니다':'앱에서 파일을 선택하거나 첨부합니다');
 if(practice.environment?.length)attach.append(practiceFiles(practice.environment));
 const actions=el('ol',null,'practice-attach-steps');(practice.attachSteps||[]).forEach(text=>actions.append(el('li',text)));if(actions.children.length)attach.append(actions);
 const attachedScreens=renderPracticeScreenshots(practice,stage,usedPaths,2);if(attachedScreens)attach.append(attachedScreens);article.append(attach);
 const prompt=practiceStep(3,command?'실행할 명령을 복사합니다':python?'실행할 Python 코드를 복사합니다':workflow?'실습 페이지에서 명단과 본문을 준비합니다':'파일명이 포함된 요청문을 복사합니다'),text=practicePrompt(practice),target=practice.targetApp||lecture.prompts[practice.promptKey]?.target||'입력창';
 if(text){const code=el('pre',text,'prompt-text');code.tabIndex=0;code.id=article.id+'-prompt';
  const copy=button(null,command?'명령 복사':python?'코드 복사':'요청문 복사','copy-practice',true);copy.dataset.practiceKey=practice.id;copy.setAttribute('aria-describedby',article.id+'-destination');
  const destination=el('p','붙여넣을 곳 · '+target,'copy-destination');destination.id=article.id+'-destination';prompt.append(destination,code,copy);
 }
 if(workflow){const instructions=el('ul');(practice.instructions||[]).forEach(value=>instructions.append(el('li',value)));prompt.append(instructions);const source=practice.inputs?.find(input=>validPath(input.path));if(source){const link=el('a','명단과 메일 본문 실습 열기');link.href=viewURL(source.path);link.target='_blank';link.rel='noopener noreferrer';prompt.append(link);}}
 if(validPath(practice.promptSource)){const source=el('a',command||python?'실행 안내 원문':'요청문 원문과 사용법','source-link');source.href=viewURL(practice.promptSource);source.target='_blank';source.rel='noopener noreferrer';prompt.append(source);}
 const promptScreens=renderPracticeScreenshots(practice,stage,usedPaths,3);if(promptScreens)prompt.append(promptScreens);article.append(prompt);
 const check=practiceStep(4,'결과를 확인하고 다음 실습에 넘깁니다');
 if(practice.checks?.length){const list=el('ul',null,'practice-checks');practice.checks.forEach(text=>list.append(el('li',text)));check.append(list);}
 if(practice.outputs?.length){check.append(el('p','저장하거나 비교할 결과','practice-subheading'),practiceFiles(practice.outputs));}
 const resultScreens=renderPracticeScreenshots(practice,stage,usedPaths,4);if(resultScreens)check.append(resultScreens);
 if(practice.next){const next=el('div',null,'practice-next');if(practice.next.description)next.append(el('p',practice.next.description));if(practice.next.files?.length)next.append(practiceFiles(practice.next.files));
  const targetId=practice.next.practiceId?'practice-'+practice.next.practiceId:practice.next.stageId;if(targetId){const link=el('a',practice.next.practiceId?'이 결과를 쓰는 실습':'이 결과를 쓰는 단계');link.href='#'+targetId;next.append(link);}check.append(next);
 }article.append(check,renderPracticeSequence(practice,stage));return article;
}
function renderLesson(lesson){
 const article=el('article',null,'lesson'+(lesson.optional?' optional-lesson':'')+(lesson.id==='break'?' break-lesson':''));
 article.id='lesson-'+lesson.id;article.tabIndex=-1;article.dataset.lesson=lesson.id;
 if(lesson.id!=='opening'){const h=el('h3',lesson.title.replace(/\n/g,' '));h.id=article.id+'-title';article.setAttribute('aria-labelledby',h.id);if(lesson.optional)article.append(el('p','선택 심화 · 별도 자료','lesson-label'));article.append(h);}
 else article.setAttribute('aria-label',lesson.title.replace(/\n/g,' '));
 const body=el('div',null,'lesson-content');body.append(fragment(lesson.content));article.append(body);
 if(lesson.source){const source=el('div',null,'lesson-source');source.append(fragment(lesson.source));article.append(source);}
 if(lesson.state&&lesson.state!=='강의 구성')article.append(el('p',lesson.state,'lesson-state'));
 if(lesson.note&&lesson.note.includes('notes-resources')){const refs=el('div',null,'lesson-references');refs.append(fragment(lesson.note));article.append(refs);}
 return article;
}
function commandRow(number,title,text,note){
 const row=el('div',null,'setup-step'),head=el('h4',number+' · '+title),code=el('pre',null,'setup-code'),copy=button(null,'명령 복사','copy-value');
 code.append(el('code',text));copy.dataset.copyValue=text;copy.dataset.destination='Windows PowerShell';
 row.append(head,el('p',note),code,copy);return row;
}
function windowsSetup(){
 const section=el('section',null,'windows-setup');section.id='windows-start';section.tabIndex=-1;
 section.append(el('h3','Windows에서 강의 자료 열기'),el('p','Windows에서 PowerShell을 엽니다. 아래 명령을 한 줄씩 실행합니다. 자료를 이미 내려받았다면 HRDLecture-Kyowon 폴더의 00_Start_Windows.cmd를 두 번 클릭합니다.'));
 section.append(commandRow('1','강의 자료 내려받기','git clone https://github.com/01Chungee10/HRDLecture-Kyowon.git','처음 한 번만 내려받습니다. Git이 설치되어 있어야 합니다.'),
 commandRow('2','강의 폴더로 이동','cd HRDLecture-Kyowon','방금 내려받은 폴더에서 다음 명령을 실행합니다.'),
 commandRow('3','통합 강의 화면 열기','.\\00_Start_Windows.cmd','로컬 서버와 브라우저가 열립니다. 강의 중에는 실행 창을 열어 둡니다.'));
 section.append(el('p','각 실습의 ‘지금 열 앱’을 따라 ChatGPT·Codex 등으로 전환합니다. 결과를 저장한 뒤 이 페이지로 돌아와 다음 순서로 내려갑니다.','setup-note'));
 section.append(el('h4','코드를 실행할 때'),commandRow('4','VS Code에서 강의 폴더 열기','code .','VS Code의 파일 → 폴더 열기에서 HRDLecture-Kyowon를 선택해도 됩니다.'),commandRow('5','Codex 시작','codex.cmd','VS Code에서 터미널 → 새 터미널을 열고 실행합니다. 처음 사용한다면 안내에 따라 본인 계정으로 로그인합니다.'));
 const tools=el('div',null,'setup-links'),guide=el('a','Windows 준비와 실행 안내');guide.href=viewURL('00_강의안내/12_Windows_시연안내.md');guide.target='_blank';guide.rel='noopener noreferrer';
 const publicLink=el('a','배포 주소 열기');publicLink.href='https://01chungee10.github.io/HRDLecture/';publicLink.target='_blank';publicLink.rel='noopener noreferrer';
 tools.append(guide,publicLink);section.append(tools,el('p','웹에서 자료를 보거나 ChatGPT Enterprise로 첨부 실습을 할 때는 개발 도구 설치 없이 이 페이지를 사용할 수 있습니다.','setup-note'));
 return section;
}
const stageActions={
 start:['Windows에서 강의 폴더와 통합 페이지를 엽니다.','첨부 메뉴에서 준비 파일을 선택하고 읽기 확인 요청문을 입력합니다.','답변이 파일의 실제 항목을 가리키는지 확인합니다.'],
 research:['출처카드에서 발언자·발표일·적용 범위를 확인합니다.','조사 요청문을 입력하고 팀장에게 물을 질문을 고릅니다.','검토한 동향보고서를 다음 요구분석의 입력으로 저장합니다.'],
 needs:['원본 문서와 표에서 숫자·기준일·출처 위치를 확인합니다.','분석 요청문을 입력하고 요구 JSON을 원본과 대조합니다.','교육으로 연습할 행동과 현업에서 준비할 일을 정합니다.'],
 design:['검토한 요구분석 결과와 설계 조건을 첨부합니다.','학습목표·활동·평가기준을 요청하고 30분 활동이 목표에 맞는지 확인합니다.','채택한 설계안과 자료 구성 JSON을 개발 단계에 넘깁니다.'],
 content:['설계안과 같은 사례로 이미지·영상·활동지를 요청합니다.','완성한 PPTX와 HTML을 열고 숫자와 판단 기준을 대조합니다.','참가자가 열 자료를 운영 공지에 연결합니다.'],
 operations:['워크숍 안내를 참가자 화면에서 열고 공지를 수정합니다.','질문·답변·투표를 확인하고 두 사람의 메일 미리보기를 비교합니다.','운영 기록을 내보내 평가 자료와 함께 읽습니다.'],
 evaluation:['참석·설문·업무기록에서 분석 질문과 표본을 확인합니다.','후기 군집의 점을 눌러 대표 원문을 읽고 Python 코드를 재실행합니다.','시간·행동·오류의 변화와 해석 조건을 개선안에 적습니다.'],
 report:['요구분석·설계·운영·평가 결과를 첨부합니다.','보고서의 결론과 수치를 원자료·계산표와 대조합니다.','다음 기수 활동지에 반영할 행동과 담당자를 정합니다.']
};
function researchContext(){
 const block=el('article',null,'lesson');block.id='research-context';block.tabIndex=-1;block.append(el('h3','경영 메시지에서 현업에 물을 질문으로'));
 block.append(el('p','교원그룹의 AX 추진계획을 읽고, 팀장 교육에서 먼저 확인할 업무를 고릅니다. 출처카드에서 회장이 말한 회원 상담의 변화와 그룹이 추진하는 부서별 과제를 구분하고, 원문·발표일·적용 범위를 확인합니다.'));
 block.append(el('p','이번에는 운영지원팀의 월간 보고를 골라 팀장에게 물을 질문 하나를 만듭니다. 공개 동향과 내부 업무 문제를 연결해 작성한 보고서를 다음 단계의 사전 인터뷰·업무기록과 대조합니다.'));
 block.append(el('p','원문 읽기 → 팀장에게 물을 질문 → 확인할 사전자료','callout'));return block;
}
function renderStage(stage){
 const section=el('section',null,'stage-section');section.id=stage.id;section.tabIndex=-1;section.setAttribute('aria-labelledby',stage.id+'-title');
 const kicker=el('p',null,'stage-kicker');kicker.append(el('span',stage.number+' · '+(stage.navTitle||stage.title)));if(Number.isFinite(stage.minutes))kicker.append(el('span',stage.minutes+'분'));section.append(kicker);
 const h=el(stage.id==='start'?'h1':'h2',stage.title);h.id=stage.id+'-title';section.append(h);
 if(stage.id==='start'){const w=flow.workshop||{};section.append(el('p',[w.date,w.start+'–'+w.end,w.minutes+'분','강사 한충석'].join(' · '),'workshop-meta'),el('p','운영지원팀의 월간 보고를 사례로 분석·설계·개발·운영·평가를 이어갑니다. 내부 명부·설문·업무기록은 실습용 데이터입니다.','stage-goal'));}
 else {if(stage.goal)section.append(el('p',stage.goal,'stage-goal'));for(const t of Array.isArray(stage.task)?stage.task:[stage.task])if(t)section.append(el('p',t,'stage-description'));}
 if(stage.id==='start'){
  const links=el('nav',null,'workshop-links');links.setAttribute('aria-label','강의 자료와 참여');
  for(const [label,href] of [['Windows에서 시작','#windows-start'],['강의 브리핑','#lecture-briefing'],['질문 남기기','https://01chungee10.github.io/Board/kyowon.html']]){
   const a=el('a',label);a.href=href;if(!href.startsWith('#')){a.target='_blank';a.rel='noopener noreferrer';}links.append(a);
  }section.append(links);const briefing=renderBriefing();if(briefing)section.append(briefing);
 }
 const lessons=lecture.lessons.filter(l=>l.stage===stage.id);
 if(stage.id==='research')section.append(researchContext());
 lessons.filter(l=>!l.optional&&l.id!=='break').forEach(l=>section.append(renderLesson(l)));
 const practice=el('section',null,'practice-block');practice.id=stage.id+'-practice';practice.append(el('p','파일을 열고 직접 진행합니다','practice-label'),el('h3',stage.id==='start'?'시연 준비':'직접 시연하기'));
 const steps=el('ol',null,'action-steps');(stageActions[stage.id]||[]).forEach(t=>steps.append(el('li',t)));practice.append(steps);
 if(stage.id==='start')practice.append(windowsSetup());
 const linked=lecture.practiceFlow?.stages?.[stage.id]?.practices||[],usedPaths=new Set();
 if(linked.length){
  const index=el('nav',null,'practice-index');index.setAttribute('aria-label',(stage.navTitle||stage.title)+' 실습');const links=el('ul');
  linked.forEach(item=>{const li=el('li'),a=el('a',String(practicePositions.get(item.id)+1).padStart(2,'0')+' · '+item.title);a.href='#practice-'+item.id;li.append(a);links.append(li);});index.append(links);practice.append(index);
  linked.forEach(item=>practice.append(renderLinkedPractice(item,stage,usedPaths)));
 }else if(stage.inputs?.length){const material=el('section',null,'material-block');material.append(el('h4','첨부하거나 열 자료'),fileList(stage.inputs));practice.append(material);}
 const panel=copyPanel(stage,linked);if(panel)practice.append(panel);
 const shots=renderScreenshots(stage,usedPaths);if(shots)practice.append(shots);else if(stage.screenshots?.length){const firstCapture=practice.querySelector('.practice-captures');if(firstCapture)firstCapture.id=stage.id+'-screenshots';}
 const results=(stage.results||[]).filter(r=>!asFile(r)?.path?.includes('11_시연강의/01_발표/01_시연슬라이드.html'));
 if(results.length){const zone=el('section',null,'result-zone');zone.append(el('h4','준비된 결과 열기'));
  results.forEach((value,index)=>{const f=asFile(value);if(!f||!validPath(f.path))return;const row=el('div',null,'result-row'),a=el('a',f.label||'결과 보기','result-link');a.href=viewURL(f.path);a.target='_blank';a.rel='noopener noreferrer';if(/\.(pptx|docx|xlsx)$/i.test(f.path))a.download=f.filename||f.path.split('/').pop();if(f.description)a.title=f.description;row.append(a,el('span',stateNames[f.status]||f.status||'준비 자료','status-tag'));zone.append(row);});practice.append(zone);
 }
 const guides=[];if(stage.guide)guides.push({path:stage.guide,label:'단계별 진행안내'});if(stage.reproduce)guides.push({path:stage.reproduce,label:'직접 실행하는 방법'});
 if(guides.length){const help=el('div',null,'guide-links');help.append(fileList(guides));practice.append(help);}
 if(stage.nextFiles?.length){const handoff=el('section',null,'handoff');handoff.append(el('h4',stage.id==='report'?'다음 기수 설계에 쓸 파일':'다음 단계에 쓸 파일'),fileList(stage.nextFiles));practice.append(handoff);}
 section.append(practice);
 const optional=lessons.filter(l=>l.optional);if(optional.length){const extra=el('section',null,'extension-section');extra.id='evaluation-extensions';extra.append(el('p','선택 심화','lesson-label'),el('h3','추가 자료로 살펴보는 분석 방법'),el('p','아래 RDD 지원자 800명과 텍스트 600문서는 각각 별도로 만든 확장 사례입니다. 본 과정의 후기와 평가값은 앞의 결과를 사용합니다.'));
 const skip=el('a','결과보고로 바로 이동');skip.href='#report';extra.append(skip);optional.forEach(l=>extra.append(renderLesson(l)));section.append(extra);}
 lessons.filter(l=>l.id==='break').forEach(l=>section.append(renderLesson(l)));
 return section;
}
function notify(message){$('toast').textContent=message;$('toast').hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').hidden=true,4500);}
function openDialog(id,trigger){dialogOrigin=trigger||document.activeElement;const d=$(id);if(typeof d.showModal==='function')d.showModal();else d.setAttribute('open','');}
async function copyText(text,destination){
 try{if(!navigator.clipboard||!window.isSecureContext)throw new Error('manual');await navigator.clipboard.writeText(text);notify('복사 완료 · '+destination+'에 붙여넣으세요.');}
 catch(_){$('copy-text').value=text;openDialog('copy-dialog');$('copy-text').focus();$('copy-text').select();}
}
function showPrompt(key,trigger){
 const p=lecture.prompts[key];if(!p)return;
 $('prompt-title').textContent=p.title;$('prompt-dialog').dataset.key=key;$('prompt-text').value=p.text;$('prompt-status').textContent='붙여넣을 곳 · '+p.target;
 const source=resolveOriginal(p.source);$('prompt-source').hidden=!source;if(source)$('prompt-source').href=source;
 $('prompt-handoff').textContent=p.handoff||'';$('prompt-handoff').hidden=!p.handoff;
 const inputs=$('prompt-inputs');inputs.replaceChildren();
 (p.groups||[]).forEach(group=>{const box=el('section',null,'input-group');box.append(el('h3',group.label));const list=el('ul');(group.items||[]).forEach(item=>{const li=el('li');if(item.href){const a=el('a',item.name);a.href=resolveOriginal(item.href);a.target='_blank';a.rel='noopener noreferrer';li.append(a);}else li.textContent=item.name;list.append(li);});box.append(list);inputs.append(box);});
 openDialog('prompt-dialog',trigger);
}
async function copyPrompt(key,trigger){const p=lecture.prompts[key];if(!p)return;try{if(!navigator.clipboard||!window.isSecureContext)throw new Error('manual');await navigator.clipboard.writeText(p.text);notify('복사 완료 · '+p.target+'에 붙여넣으세요.');}catch(_){if(!$('prompt-dialog').open)showPrompt(key,trigger);$('prompt-text').focus();$('prompt-text').select();$('prompt-status').textContent='본문을 선택했습니다. Ctrl+C로 복사합니다.';}}
if(!flow||!Array.isArray(flow.stages)||!lecture||!Array.isArray(lecture.lessons)){$('loading').textContent='강의 자료를 불러오지 못했습니다. 07_시연흐름.js와 18_통합강의본문.js 파일이 같은 폴더에 있는지 확인합니다.';return;}
const stages=flow.stages.filter(s=>s&&/^[a-z][a-z0-9_-]*$/.test(s.id)),nav=$('toc-list'),main=$('stage-list');
stages.forEach(stage=>{const li=el('li'),a=el('a');a.href='#'+stage.id;a.append(el('span',stage.number,'nav-number'),el('span',stage.id==='start'?'도입·Windows 준비':stage.navTitle||stage.title));li.append(a);nav.append(li);main.append(renderStage(stage));});
$('loading').hidden=true;
if(window.HRD_ASTRYX)window.HRD_ASTRYX.upgradeButtons(document.querySelectorAll('button'));
document.addEventListener('click',event=>{
 const target=event.target.closest('button');
 if(target){
  if(target.dataset.close){const d=$(target.dataset.close);if(typeof d.close==='function')d.close();else d.removeAttribute('open');return;}
  if(target.dataset.copyKey){void copyPrompt(target.dataset.copyKey,target);return;}
  if(target.dataset.prompt){showPrompt(target.dataset.prompt,target);return;}
  if(target.dataset.action==='copy-practice'){const practice=Object.values(lecture.practiceFlow?.stages||{}).flatMap(stage=>stage.practices||[]).find(item=>item.id===target.dataset.practiceKey);if(practice)void copyText(practicePrompt(practice),practice.targetApp||lecture.prompts[practice.promptKey]?.target||'입력창');return;}
  if(target.dataset.action==='copy-value'){void copyText(target.dataset.copyValue,target.dataset.destination||'입력창');return;}
  if(target.id==='copy-prompt'){void copyPrompt($('prompt-dialog').dataset.key,target);return;}
  if(target.id==='select-prompt'){$('prompt-text').focus();$('prompt-text').select();$('prompt-status').textContent='선택한 본문을 Ctrl+C로 복사합니다.';return;}
  if(target.id==='large-text'){const enabled=document.body.classList.toggle('large-text');target.setAttribute('aria-pressed',String(enabled));target.querySelector('.xb3r6kr')?.replaceChildren(document.createTextNode(enabled?'기본 글자':'글자 크게'));measure();return;}
  if(target.id==='print-page'){window.print();return;}
  if(target.id==='fullscreen'){void fullscreen();return;}
 }
 const link=event.target.closest('a[href]');if(!link||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey||event.button!==0)return;
 const url=new URL(link.href,location.href);if(url.origin!==location.origin||url.pathname!==location.pathname||!url.hash)return;
 const dest=targetAtHash(url.hash);if(!dest)return;event.preventDefault();history.pushState(null,'',url.hash);scrollToTarget(dest,true);
});
document.querySelectorAll('dialog').forEach(d=>d.addEventListener('close',()=>{if(dialogOrigin?.isConnected)dialogOrigin.focus({preventScroll:true});}));
async function fullscreen(){try{if(document.fullscreenElement)await document.exitFullscreen();else if(document.documentElement.requestFullscreen)await document.documentElement.requestFullscreen();else throw new Error('unsupported');}catch(_){notify('브라우저의 전체 화면 메뉴를 사용해 주세요.');}}
const explorer=document.querySelector('.response-explorer');
if(explorer){
 const points=Array.from(explorer.querySelectorAll('[data-response]')),cards=Array.from(explorer.querySelectorAll('[data-response-card]')),select=explorer.querySelector('select');
 function choose(id){if(!points.some(p=>p.dataset.response===id))return;select.value=id;points.forEach(p=>{const on=p.dataset.response===id;p.setAttribute('aria-pressed',String(on));p.setAttribute('tabindex',on?'0':'-1');});cards.forEach(c=>c.hidden=c.dataset.responseCard!==id);}
 select.addEventListener('change',()=>choose(select.value));
 explorer.addEventListener('click',event=>{const point=event.target.closest('[data-response]');if(point){choose(point.dataset.response);point.focus({preventScroll:true});}});
 explorer.addEventListener('keydown',event=>{const point=event.target.closest('[data-response]');if(!point||event.altKey||event.ctrlKey||event.metaKey)return;let i=points.indexOf(point);
  switch(event.key){case 'ArrowRight':case 'ArrowDown':i=(i+1)%points.length;break;case 'ArrowLeft':case 'ArrowUp':i=(i+points.length-1)%points.length;break;case 'Home':i=0;break;case 'End':i=points.length-1;break;case 'Enter':case ' ':break;default:return;}
  event.preventDefault();choose(points[i].dataset.response);points[i].focus({preventScroll:true});
 });
}
function targetAtHash(hash){let id;try{id=decodeURIComponent(hash.replace(/^#/,''));}catch(_){return null;}return $(id)||$('lesson-'+id);}
function scrollToTarget(target,focus){target.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth',block:'start'});if(focus){if(!target.hasAttribute('tabindex'))target.tabIndex=-1;target.focus({preventScroll:true});}}
const sections=Array.from(document.querySelectorAll('.stage-section'));
function setCurrent(){
 scrollQueued=false;const current=sections.filter(s=>s.getBoundingClientRect().top<=anchorOffset+40).slice(-1)[0]||sections[0];if(!current)return;
 nav.querySelectorAll('a').forEach(a=>{if(a.hash==='#'+current.id)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');});
 if(currentStage!==current.id){currentStage=current.id;const a=nav.querySelector('[aria-current]'),box=matchMedia('(max-width:56rem)').matches?nav.querySelector('ol'):document.querySelector('.toc-shell');
  if(a&&box){const ar=a.getBoundingClientRect(),br=box.getBoundingClientRect();if(box.scrollWidth>box.clientWidth&&(ar.left<br.left||ar.right>br.right))box.scrollLeft+=ar.left-br.left-(box.clientWidth-ar.width)/2;else if(box.scrollHeight>box.clientHeight&&(ar.top<br.top||ar.bottom>br.bottom))box.scrollTop+=ar.top-br.top-(box.clientHeight-ar.height)/2;}
 }
}
function schedule(){if(!scrollQueued){scrollQueued=true;requestAnimationFrame(setCurrent);}}
function measure(){anchorOffset=matchMedia('(max-width:56rem)').matches?document.querySelector('.toc-shell').getBoundingClientRect().height+16:24;document.documentElement.style.setProperty('--ax-anchor',anchorOffset+'px');schedule();}
window.addEventListener('scroll',schedule,{passive:true});window.addEventListener('resize',measure);
if(window.ResizeObserver)new ResizeObserver(measure).observe(document.querySelector('.toc-shell'));
window.addEventListener('hashchange',()=>{const target=targetAtHash(location.hash);if(target)scrollToTarget(target,false);});
measure();if(location.hash){const target=targetAtHash(location.hash);if(target)requestAnimationFrame(()=>target.scrollIntoView({block:'start'}));}
window.AX_DEMO_UI=Object.freeze({repoBase:repoBase.href,resourceURL,viewURL,resolveOriginal,stageIds:stages.map(s=>s.id),lessonIds:lecture.lessons.map(l=>l.id),practiceIds:stages.flatMap(s=>(lecture.practiceFlow?.stages?.[s.id]?.practices||[]).map(p=>p.id)),layout:'unified-vertical-scroll'});
})();
