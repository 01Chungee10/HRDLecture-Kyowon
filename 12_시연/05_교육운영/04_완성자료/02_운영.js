/* Supabase 연결 상태와 로컬 화면 미리보기를 구분하는 강의용 클라이언트. */
(() => {
  'use strict';
  const $=id=>document.getElementById(id);
  const escape=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const pollLabels=['자료 취합','보고 초안','검토 지원','조건 확인 먼저'];
  let client=null,channel=null,room=null,snapshot=null,preview=false,pending=false,refreshSerial=0,epoch=0,authenticated=false,realtime=false;
  const configKey='hrd_demo_public_config_v1';
  const storage={getItem:k=>{try{return sessionStorage.getItem(k)}catch{return null}},setItem:(k,v)=>{try{sessionStorage.setItem(k,v)}catch{}},removeItem:k=>{try{sessionStorage.removeItem(k)}catch{}}};
  const notify=(s,error=false)=>{$('notice').textContent=s;$('notice').className=error?'error':''};
  const state=(s,kind='')=>{$('connection').textContent=s;$('connection').className='state '+kind};
  function config(){try{return JSON.parse(localStorage.getItem(configKey)||'{}')}catch{return {}}}
  const preset=window.HRD_DEMO_PUBLIC_CONFIG||{},saved=preset.url&&preset.key?preset:config();$('project-url').value=saved.url||'';$('publishable-key').value=saved.key||'';
  const code=new URL(location.href).searchParams.get('room');if(code)$('join-code').value=code;
  function validKey(key){return /^sb_publishable_[A-Za-z0-9_-]+$/.test(key)}
  function saveConfig(value){try{localStorage.setItem(configKey,JSON.stringify(value))}catch{}}
  function setSettings(show){$('connection-panel').hidden=!show;$('settings-toggle').setAttribute('aria-expanded',String(show))}
  $('settings-toggle').addEventListener('click',()=>setSettings($('connection-panel').hidden));
  async function action(fn){if(pending)return;pending=true;try{await fn()}catch(e){notify(e.message||String(e),true)}finally{pending=false}}
  async function rpc(name,args={}){if(!client)throw Error('먼저 Supabase에 연결하세요.');const {data,error}=await client.rpc('hrd_demo_'+name,args);if(error)throw Error(error.message);return data}
  async function connect(){
    const url=$('project-url').value.trim().replace(/\/$/,''),key=$('publishable-key').value.trim();
    if(!/^https:\/\/[a-z0-9-]+\.supabase\.co$/.test(url))throw Error('Supabase 프로젝트의 https 주소를 확인하세요.');
    if(!validKey(key))throw Error('sb_publishable_로 시작하는 공개용 키를 입력하세요.');
    if(!window.HRDSupabase?.createClient)throw Error('Supabase 클라이언트 파일을 찾지 못했습니다. 제작 안내에서 필요한 파일을 확인하세요.');
    epoch++;refreshSerial++;authenticated=false;realtime=false;$('room-forms').hidden=true;
    if(channel&&client)await client.removeChannel(channel);
    channel=null;room=null;snapshot=null;preview=false;$('room').hidden=true;if($('join-hint'))$('join-hint').hidden=false;
    client=window.HRDSupabase.createClient(url,key,{auth:{storage,persistSession:true,autoRefreshToken:true,detectSessionInUrl:false,storageKey:'hrd-demo-'+new URL(url).hostname}});
    state('서버 연결 확인 중');
    try{
      const {data:existing,error:sessionError}=await client.auth.getSession();if(sessionError)throw sessionError;
      if(!existing.session){const {error}=await client.auth.signInAnonymously();if(error)throw error}
      const {data:verified,error:verifyError}=await client.auth.getUser();if(verifyError||!verified.user)throw verifyError||Error('참여 세션 확인 실패.');
      authenticated=true;saveConfig({url,key});$('room-forms').hidden=false;state('서버 연결 완료','live');notify('참여 코드를 입력하세요. 진행자는 새 방을 만들 수 있습니다.');
      if(preset.url&&preset.key){$('config-form').hidden=true;$('config-note').hidden=true;$('settings-toggle').textContent='참여 안내';$('connect-title').textContent='참여 코드·별칭 입력';$('connect-title').nextElementSibling.textContent='진행자에게 받은 코드를 입력하세요.';}
    }catch(e){authenticated=false;state('서버 연결 확인 필요','warn');$('room-forms').hidden=true;throw Error('익명 참여 연결 실패: '+(e.message||e));}
  }
  $('config-form').onsubmit=e=>{e.preventDefault();action(connect)};
  $('join-form').onsubmit=e=>{e.preventDefault();action(async()=>{room=await rpc('join',{p_code:$('join-code').value,p_alias:$('join-alias').value});await enter()})};
  $('create-form').onsubmit=e=>{e.preventDefault();action(async()=>{room=await rpc('create',{p_title:$('new-title').value,p_alias:$('host-alias').value});await enter()})};
  function showInteraction(){ releaseAnchor();$('interaction-title')?.focus({preventScroll:true});$('interaction')?.scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'}); }
  async function enter(){epoch++;const entered=epoch;preview=false;realtime=false;state('시연방의 실시간 변경 연결 중');await refresh();setSettings(false);if(channel)await client.removeChannel(channel);channel=client.channel('hrd-room-'+room.id).on('system','*',payload=>{
      if(epoch!==entered||payload.extension!=='postgres_changes')return;
      if(payload.status==='ok'){realtime=true;state('서버 연결 · 실시간 동기화 중','live');refresh().catch(e=>notify(e.message,true))}
      else{realtime=false;state('실시간 연결 확인 필요','warn')}
    }).on('postgres_changes',{event:'UPDATE',schema:'public',table:'hrd_demo_events',filter:'room_id=eq.'+room.id},()=>{if(epoch===entered)refresh().catch(e=>notify(e.message,true))}).subscribe(status=>{
      if(epoch!==entered)return;
      if(status==='SUBSCRIBED'&&!realtime){state('서버 연결 · 실시간 구독 준비 중')}
      else if(['CHANNEL_ERROR','TIMED_OUT','CLOSED'].includes(status)){realtime=false;state('실시간 연결 확인 필요','warn');notify('기록은 저장돼 있습니다. 연결 상태를 확인한 뒤 같은 코드로 다시 들어오세요.',true)}
    });notify('입장했습니다. 이제 질문을 올리거나 투표와 퀴즈에 답할 수 있습니다.');showInteraction();}
  async function refresh(){if(!room||preview)return;const serial=++refreshSerial,started=epoch,requestedRoom=room.id,requestedClient=client;const data=await rpc('snapshot',{p_room:requestedRoom});if(serial!==refreshSerial||epoch!==started||client!==requestedClient||room?.id!==requestedRoom||preview)return;snapshot=data;render()}
  const count=(kind,value)=>snapshot.counts.filter(x=>x.kind===kind&&(value===undefined||x.value===value)).reduce((a,b)=>a+Number(b.n),0);
  function choices(id,kind,labels){
    const container=$(id);
    if(!container.children.length){labels.forEach(([value,label,aria])=>{const b=document.createElement('button');b.type='button';b.dataset.kind=kind;b.dataset.value=value;b.textContent=label;if(aria)b.setAttribute('aria-label',aria);container.append(b)})}
    for(const b of container.children){b.setAttribute('aria-pressed',String(snapshot.mine[kind]===Number(b.dataset.value)));b.disabled=!snapshot.open}
  }
  function render(){if(!snapshot)return;$('room').hidden=false;if($('join-hint'))$('join-hint').hidden=true;$('room-title').textContent=snapshot.title;$('room-code').textContent=snapshot.code;$('member-count').textContent=(preview?'예시 ':'')+snapshot.members+'명';$('close-room').hidden=preview||!snapshot.host||!snapshot.open;$('room-kind').textContent=preview?'화면 미리보기 · 현재 브라우저에서만 반영':snapshot.open?'실시간 참여 · 서버 저장':'응답 종료 · 기록 조회';
    const drafts=new Map([...document.querySelectorAll('.answer-form')].map(f=>[f.dataset.id,f.querySelector('textarea').value]));
    const active=document.activeElement;const focused=active?.matches('.answer-form textarea')?{id:active.closest('form').dataset.id,start:active.selectionStart,end:active.selectionEnd}:null;
    $('questions').innerHTML=snapshot.questions.length?snapshot.questions.map(q=>`<article class="question"><div class="meta"><span>${escape(q.alias)}</span><button type="button" class="secondary" data-vote="${escape(q.id)}" ${q.voted||!snapshot.open?'disabled':''}>공감 ${Number(q.votes)}</button></div><p>${escape(q.body)}</p>${q.answer?'<p class="answer"><strong>진행자 답변</strong><br>'+escape(q.answer)+'</p>':''}${snapshot.host&&snapshot.open?'<form class="answer-form" data-id="'+escape(q.id)+'"><label>답변<textarea rows="2" maxlength="1200" required>'+escape(drafts.get(q.id)??q.answer)+'</textarea></label><button type="submit">답변 저장</button></form>':''}</article>`).join(''):'<p class="muted">등록된 질문 없음.</p>';
    if(focused){const t=[...document.querySelectorAll('.answer-form')].find(f=>f.dataset.id===focused.id)?.querySelector('textarea');if(t){t.focus({preventScroll:true});t.setSelectionRange(focused.start,focused.end)}}
    choices('poll-options','poll',pollLabels.map((label,value)=>[value,label]));
    const total=count('poll');$('poll-results').innerHTML=pollLabels.map((x,i)=>`<div class="bar-row"><span>${x}</span><div class="bar-track" aria-hidden="true"><div class="bar-fill" style="width:${total?100*count('poll',i)/total:0}%"></div></div><span>${count('poll',i)}명</span></div>`).join('')+`<p class="small">응답 ${total}명 / 참여 ${snapshot.members}명</p>`;
    choices('quiz-options','quiz',['줄어든 시간만 확인한다','최종 오류와 검토 조건도 확인한다'].map((label,value)=>[value,label]));
    $('quiz-feedback').textContent=snapshot.mine.quiz===undefined?'하나를 고르면 해설이 열립니다.':snapshot.mine.quiz===1?'맞습니다. 최종 오류가 늘었는지, 예외 문서를 담당자가 검토할 수 있는지 확인하고 다음 시험 범위를 정하세요.':'보고서는 빨리 만들었어도 오류가 늘었을 수 있습니다. 최종 문서와 담당자의 검토 기록을 열어 보세요.';
    choices('reaction-options','reaction',[1,2,3,4,5].map(value=>[value,String(value),`업무 활용 가능성 ${value}점`]));
    const n=count('reaction'),sum=snapshot.counts.filter(x=>x.kind==='reaction').reduce((a,b)=>a+b.value*b.n,0);$('reaction-summary').textContent=n?`응답 ${n}명 · 평균 ${(sum/n).toFixed(2)}점 / 5점`:'1점: 활용 가능성 낮음 · 5점: 활용 가능성 높음';
    $('question').disabled=!snapshot.open;$('question-form').querySelector('button').disabled=!snapshot.open;
  }
  function localResponse(kind,value){const old=snapshot.mine[kind];if(old!==undefined){const row=snapshot.counts.find(x=>x.kind===kind&&x.value===old);if(row)row.n--}let row=snapshot.counts.find(x=>x.kind===kind&&x.value===value);if(!row){row={kind,value,n:0};snapshot.counts.push(row)}row.n++;snapshot.mine[kind]=value;render();notify('이 브라우저의 미리보기에 응답을 반영했습니다.')}
  document.addEventListener('click',e=>{const response=e.target.closest('button[data-kind]'),vote=e.target.closest('button[data-vote]');if(response)action(async()=>{const kind=response.dataset.kind,value=Number(response.dataset.value);if(preview)return localResponse(kind,value);await rpc('respond',{p_room:room.id,p_kind:kind,p_value:value});await refresh();notify('응답을 저장했습니다.')});if(vote)action(async()=>{if(preview){const q=snapshot.questions.find(x=>x.id===vote.dataset.vote);if(q&&!q.voted){q.votes++;q.voted=true;render()}return}await rpc('vote',{p_room:room.id,p_question:vote.dataset.vote});await refresh()})});
  document.addEventListener('submit',e=>{const f=e.target.closest('.answer-form');if(!f)return;e.preventDefault();action(async()=>{const value=f.querySelector('textarea').value;if(preview){snapshot.questions.find(x=>x.id===f.dataset.id).answer=value;render();notify('이 브라우저의 미리보기 답변을 고쳤습니다.');return}await rpc('answer',{p_room:room.id,p_question:f.dataset.id,p_answer:value});await refresh();notify('진행자의 답변을 저장했습니다.')})});
  $('question-form').onsubmit=e=>{e.preventDefault();action(async()=>{const submitted=$('question').value,value=submitted.trim();if(value.length<2)throw Error('질문을 두 글자 이상 입력하세요.');if(preview)snapshot.questions.push({id:crypto.randomUUID(),body:value,answer:'',alias:'미리보기 참여자',votes:0,voted:false});else await rpc('post',{p_room:room.id,p_body:value});if($('question').value===submitted)$('question').value='';if(preview){render();notify('미리보기 질문 추가. 서버 저장 없음.')}else{await refresh();notify('질문 저장 완료.')}})};
  $('preview').addEventListener('click',()=>action(async()=>{epoch++;refreshSerial++;preview=true;realtime=false;if(channel&&client)await client.removeChannel(channel);channel=null;room=null;snapshot={title:'우리 팀 AX 과제 도출 및 수행',code:'미리보기',members:6,host:true,open:true,questions:[{id:'example-1',alias:'참여자 가',body:'자료 취합을 먼저 시험하려면 어떤 조건을 확인해야 하나요?',answer:'원본 실적표를 열 수 있나요? 팀마다 같은 단위를 쓰는지, 예외 문서는 누가 최종 검토할지도 확인해 보세요.',votes:2,voted:false}],counts:[{kind:'poll',value:0,n:2},{kind:'poll',value:2,n:2},{kind:'poll',value:3,n:1}],mine:{}};state('화면 미리보기 · 서버 저장 없음','warn');setSettings(false);render();notify('미리보기입니다. 질문과 투표는 이 브라우저에만 표시됩니다.');showInteraction()}));
  $('close-room').addEventListener('click',()=>action(async()=>{if(preview)return;await rpc('close',{p_room:room.id});await refresh();notify('응답을 마감했습니다. 참여자는 이전 기록을 볼 수 있습니다.')}));
  async function copy(text){try{await navigator.clipboard.writeText(text);notify('참여 주소를 복사했습니다.')}catch{const d=$('copy-dialog');d.querySelector('textarea').value=text;d.showModal();d.querySelector('textarea').select()}}
  $('copy-close').addEventListener('click',()=>$('copy-dialog').close());
  $('share-room').addEventListener('click',()=>{if(preview){notify('서버에 연결하면 참여 주소를 복사할 수 있습니다.');return}const url=new URL(location.href);url.searchParams.set('room',room.code);copy(url.href)});
  $('export').addEventListener('click',()=>{if(!snapshot)return;const result={kind:preview?'local_preview_only':'live_demo_snapshot',exported_at:new Date().toISOString(),synthetic_course_id:null,course_context_id:'과정01',note:'현재 시연방의 질문·답변과 응답 집계',...snapshot};const blob=new Blob([JSON.stringify(result,null,2)],{type:'application/json;charset=utf-8'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=preview?'01_교육운영_미리보기.json':'02_교육운영_현장기록.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);notify('질문과 응답 집계 파일을 내려받습니다.')});
  window.HRD_OPERATION_DEMO={version:1,getState:()=>({preview,roomId:room?.id||null,connected:authenticated&&!preview,realtime,hasSnapshot:!!snapshot})};
  const toc=[...document.querySelectorAll('.section-nav a')];
  const sections=toc.map(a=>document.getElementById(a.hash.slice(1))).filter(Boolean);
  let scrollFrame=0,activeToc=null;
  function updateToc(){scrollFrame=0;const edge=(document.querySelector('.site-header')?.offsetHeight||0)+(document.querySelector('.section-nav')?.offsetHeight||0)+30;let active=sections[0]?.id;for(const section of sections){if(section.getBoundingClientRect().top<=edge)active=section.id}if(innerHeight+scrollY>=document.documentElement.scrollHeight-5)active=sections.at(-1)?.id;for(const a of toc){if(a.hash==='#'+active)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')}if(active!==activeToc){activeToc=active;const link=toc.find(a=>a.hash==='#'+active),nav=document.querySelector('.section-nav');if(link&&nav&&nav.scrollWidth>nav.clientWidth){const a=link.getBoundingClientRect(),n=nav.getBoundingClientRect();if(a.left<n.left||a.right>n.right)nav.scrollTo({left:nav.scrollLeft+a.left-n.left-(nav.clientWidth-a.width)/2,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'})}}}
  const queueToc=()=>{if(!scrollFrame)scrollFrame=requestAnimationFrame(updateToc)};
  addEventListener('scroll',queueToc,{passive:true});addEventListener('resize',queueToc);updateToc();
  // Keep an explicitly selected section in place when connection forms or fonts
  // finish loading. Any direct user input releases this temporary alignment.
  let navigationAnchor=sections.find(section=>section.id===location.hash.slice(1))||null,anchorFrame=0;
  function releaseAnchor(){navigationAnchor=null;if(anchorFrame)cancelAnimationFrame(anchorFrame);anchorFrame=0}
  function alignAnchor(){anchorFrame=0;const target=navigationAnchor;if(!target?.isConnected||target.id!==location.hash.slice(1))return;const top=parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)||0;if(Math.abs(target.getBoundingClientRect().top-top)>1)target.scrollIntoView({behavior:'instant',block:'start'});queueToc()}
  document.addEventListener('click',event=>{if(event.defaultPrevented||event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;const link=event.target.closest?.('a[href^="#"]');if(link)navigationAnchor=sections.find(section=>section.id===link.hash.slice(1))||null});
  addEventListener('hashchange',()=>{navigationAnchor=sections.find(section=>section.id===location.hash.slice(1))||null;queueToc()});
  for(const type of ['wheel','touchstart','pointerdown','keydown'])addEventListener(type,releaseAnchor,{passive:true,capture:true});
  if(typeof ResizeObserver==='function'){const layoutObserver=new ResizeObserver(()=>{queueToc();if(navigationAnchor&&!anchorFrame)anchorFrame=requestAnimationFrame(alignAnchor)});for(const element of [...sections,document.querySelector('.site-header'),document.querySelector('.section-nav')])if(element)layoutObserver.observe(element)}
  if(preset.url&&validKey(preset.key)){action(connect)}
})();
