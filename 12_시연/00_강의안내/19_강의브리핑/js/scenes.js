/* Original HRDLecture film. Technique references: aimotion 24 (seeded paper material,
   height-aware shadows / multiplane depth) and 109 (hinge transforms / perspective).
   No demo scene, artwork, palette, copy, runtime or asset is reused. */
Video.define(({tl,cue,cues,scene,onFrame,rand,fitCanvas,data})=>{
  const W=1920,H=1080,PI=Math.PI;
  const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
  const mix=(a,b,p)=>a+(b-a)*p;
  const ease=p=>{p=clamp(p);return p*p*(3-2*p);};
  const pulse=(p,a,b)=>ease((p-a)/Math.max(.001,b-a));
  const out=p=>1-Math.pow(1-clamp(p),3);
  const cv=document.getElementById('workbench'), wipe=document.getElementById('paper-wipe');
  const ctx=fitCanvas(cv,W,H,2);
  const PAPER=[251,248,240],INK=[46,48,49],ORANGE=[228,109,32],METAL=[74,77,77];
  const cols=c=>'rgb('+c.map(v=>Math.round(clamp(v,0,255))).join(',')+')';
  const make=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c;};
  const rng=rand(1292026),grain=make(512,512),gg=grain.getContext('2d');
  const pix=gg.createImageData(512,512);
  for(let i=0;i<512*512;i++){const a=238+rng()*17;pix.data[i*4]=a;pix.data[i*4+1]=a-1;pix.data[i*4+2]=a-5;pix.data[i*4+3]=255;}
  gg.putImageData(pix,0,0);gg.strokeStyle='rgba(158,145,119,.13)';gg.lineWidth=.6;
  for(let i=0;i<1600;i++){const x=rng()*512,y=rng()*512;gg.beginPath();gg.moveTo(x,y);gg.quadraticCurveTo(x+3+rng()*10,y+rng()*3,x+9+rng()*26,y-2+rng()*4);gg.stroke();}
  const floor=make(W,H),fc=floor.getContext('2d');
  let g=fc.createLinearGradient(0,0,W,H);g.addColorStop(0,'#fffefa');g.addColorStop(.45,'#f7f4ed');g.addColorStop(1,'#e6e4df');fc.fillStyle=g;fc.fillRect(0,0,W,H);
  fc.globalAlpha=.15;fc.fillStyle=fc.createPattern(grain,'repeat');fc.fillRect(0,0,W,H);fc.globalAlpha=1;
  g=fc.createRadialGradient(500,130,100,700,300,1500);g.addColorStop(0,'rgba(255,255,255,.6)');g.addColorStop(1,'rgba(173,166,149,.12)');fc.fillStyle=g;fc.fillRect(0,0,W,H);
  fc.save();fc.beginPath();fc.moveTo(-220,40);fc.lineTo(560,-100);fc.lineTo(1800,1080);fc.lineTo(850,1080);fc.closePath();fc.fillStyle='rgba(255,255,255,.35)';fc.fill();fc.restore();
  const textures=new Map(), designs=new Map();
  function texture(label='',accent=false,code=false){
    if(designs.has(label))return designs.get(label);
    const key=label+accent+code;if(textures.has(key))return textures.get(key);
    const c=make(800,500),p=c.getContext('2d');p.fillStyle=accent?'#ec7b31':'#fffdf7';p.fillRect(0,0,800,500);
    p.globalAlpha=accent?.09:.18;p.fillStyle=p.createPattern(grain,'repeat');p.fillRect(0,0,800,500);p.globalAlpha=1;
    const wash=p.createLinearGradient(0,0,800,500);wash.addColorStop(0,'rgba(255,255,255,.22)');wash.addColorStop(1,'rgba(93,79,48,.12)');p.fillStyle=wash;p.fillRect(0,0,800,500);
    if(label){
      p.font=code?"600 118px 'D2Coding', 'Pretendard', monospace":"750 110px 'Pretendard', sans-serif";
      p.textAlign='center';p.textBaseline='middle';p.fillStyle=accent?'#fff8ed':'#393a39';p.fillText(label,400,225);
      p.fillStyle=accent?'rgba(255,246,230,.48)':'rgba(227,111,35,.75)';p.fillRect(140,328,520,7);
    }else{
      p.fillStyle='rgba(76,73,65,.16)';for(let j=0;j<6;j++)p.fillRect(80,95+j*48,570-(j%3)*65,8);
      p.fillStyle='rgba(224,111,37,.48)';p.fillRect(80,95+3*48,400,10);
    }
    textures.set(key,c);return c;
  }
  ['', '자료','분석','설계','개발','운영','평가','가상 사례','공개 자료','업무 기록','근거','목표','활동','기준','PPTX','HTML','원자료','검토','파일','결과','안내','질문','응답','후기','개선안','보고서'].forEach(x=>texture(x));
  const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  const sub=(a,b)=>a.map((v,i)=>v-b[i]);
  const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
  const norm=a=>{const d=Math.hypot(...a)||1;return a.map(x=>x/d);};
  const L=norm([-.5,-.65,1.2]);
  function rot(v,a,b=0){const x=v[0]*Math.cos(a)-v[1]*Math.sin(a),y=v[0]*Math.sin(a)+v[1]*Math.cos(a);return[x,y*Math.cos(b)-v[2]*Math.sin(b),y*Math.sin(b)+v[2]*Math.cos(b)];}
  function camera(yaw,el,dist,tx,ty,tz){
    const f=[Math.sin(yaw)*Math.cos(el),-Math.cos(yaw)*Math.cos(el),-Math.sin(el)];
    const r=[Math.cos(yaw),Math.sin(yaw),0],u=[Math.sin(yaw)*Math.sin(el),-Math.cos(yaw)*Math.sin(el),Math.cos(el)];
    return {f,r,u,C:[tx-dist*f[0],ty-dist*f[1],tz-dist*f[2]],F:1740};
  }
  let cam,faces,lines,spheres,viewY=610,worldAlpha=1;
  const project=P=>{const v=sub(P,cam.C),z=dot(v,cam.f);return[960+cam.F*dot(v,cam.r)/z,viewY-cam.F*dot(v,cam.u)/z,z];};
  function poly(points,color=PAPER,img=null,transparent=false){faces.push({points,color,img,transparent,alpha:worldAlpha});}
  function line(points,color=ORANGE,width=5){lines.push({points,color,width});}
  function xform(p,x,y,z,yaw=0,tilt=0){const q=rot(p,yaw,tilt);return[q[0]+x,q[1]+y,q[2]+z];}
  function sheet(x,y,z,w,h,yaw=0,tilt=0,label='',accent=false){
    const Q=[[-w/2,-h/2,0],[w/2,-h/2,0],[w/2,h/2,0],[-w/2,h/2,0]].map(p=>xform(p,x,y,z,yaw,tilt));
    const under=Q.map(p=>[p[0],p[1],p[2]-3]);
    for(let k=0;k<4;k++)poly([under[k],under[(k+1)%4],Q[(k+1)%4],Q[k]],[210,204,192]);
    poly(Q,accent?ORANGE:PAPER,texture(label,accent));return Q;
  }
  function beam(x,y,z,w,h,d,color=METAL,yaw=0){
    const q=[[-w/2,-h/2,0],[w/2,-h/2,0],[w/2,h/2,0],[-w/2,h/2,0]].map(p=>xform(p,x,y,z,yaw));
    const t=q.map(p=>[p[0],p[1],p[2]+d]);
    poly([q[0],q[1],t[1],t[0]],color.map(v=>v*.68));poly([q[1],q[2],t[2],t[1]],color.map(v=>v*.8));
    poly([q[2],q[3],t[3],t[2]],color.map(v=>v*.62));poly([q[3],q[0],t[0],t[3]],color.map(v=>v*.88));poly(t,color);
  }
  function disc(x,y,z,r,h,color=ORANGE){
    const bottom=[],top=[];for(let i=0;i<32;i++){const a=i*PI/16;bottom.push([x+r*Math.cos(a),y+r*Math.sin(a),z]);top.push([x+r*Math.cos(a),y+r*Math.sin(a),z+h]);}
    for(let i=0;i<32;i++)poly([bottom[i],bottom[(i+1)%32],top[(i+1)%32],top[i]],color.map(v=>v*.82));poly(top,color);
  }
  function bead(x,y,z,r,color=ORANGE){spheres.push({p:[x,y,z],r,color});}
  function ribbon(points,width=30){
    for(let i=1;i<points.length;i++){const a=points[i-1],b=points[i],dx=b[0]-a[0],dy=b[1]-a[1],len=Math.hypot(dx,dy)||1,n=[-dy/len*width/2,dx/len*width/2];
      poly([[a[0]+n[0],a[1]+n[1],a[2]],[b[0]+n[0],b[1]+n[1],b[2]],[b[0]-n[0],b[1]-n[1],b[2]],[a[0]-n[0],a[1]-n[1],a[2]]],ORANGE);}
  }
  function stack(x,y,p,count=8,top='자료',scale=1){
    for(let k=0;k<count;k++){const rise=(k===count-1?36*p:0),spread=(k-count/2)*mix(3,16,p);sheet(x+spread,y+k*3,20+k*7+rise,620*scale,425*scale,-.16+(k-count/2)*.02,0,k===count-1?top:'');}
    ribbon(Array.from({length:36},(_,i)=>{const u=i/35;return[x-410+u*820,y+70+Math.sin(u*PI*2)*65,95+Math.sin(u*PI)*80*p];}),24);
  }
  function lens(x,y,z,tilt=0){
    const rr=145,outer=[],inner=[];
    for(let i=0;i<64;i++){const a=i*PI/32;outer.push(xform([rr*Math.cos(a),rr*Math.sin(a),0],x,y,z,0,tilt));inner.push(xform([(rr-18)*Math.cos(a),(rr-18)*Math.sin(a),0],x,y,z,0,tilt));}
    for(let i=0;i<64;i++)poly([outer[i],outer[(i+1)%64],inner[(i+1)%64],inner[i]],i<30?[89,91,88]:[167,168,160]);
    beam(x+185,y+120,z-28,240,42,28,METAL,.58);
    line([inner[35],inner[39],inner[43],inner[47]],[255,253,242],8);
    poly(inner,[230,234,229]);line([[x-100,y-25,z+3],[x+100,y-25,z+3]],ORANGE,12);
  }
  function bridge(x,y,p,support=1){
    const labels=['목표','활동','기준'];
    for(let i=0;i<3;i++){const a=mix(.95,.16,ease(p))*((i%2)*2-1),xx=x+(i-1)*240;sheet(xx,y,125+Math.abs(Math.sin(a))*58,242,330,.08,a,labels[i]);beam(xx,y+40,-8,60,70,125*support,[196,194,186],.08);}
    ribbon([[-420+x,y+5,135],[x-180,y+5,145],[x+120,y+5,145],[x+420,y+5,135]],24);
  }
  function book(x,y,p,left='PPTX',right='HTML'){
    beam(x,y,10,670,425,28,[58,61,62],.12);
    for(let k=0;k<5;k++){sheet(x-166,y,43+k*3,320,405,.12,-.04,left);sheet(x+166,y,43+k*3,320,405,.12,.04,right);}
    const angle=mix(1.1,.1,out(p));sheet(x-168,y,75,332,416,.12,-angle,left);sheet(x+168,y,75,332,416,.12,angle,right);
    ribbon([[x-20,y-260,78],[x-20,y-80,93],[x+12,y+180,75],[x+110,y+350,25]],24);
  }
  function envelope(x,y,p,label='안내'){
    sheet(x,y,32,670,400,.06,0,label);const flap=160*Math.sin(mix(.95,.15,p));
    poly([[x-335,y+200,35],[x,y+10,35+flap],[x+335,y+200,35]],PAPER);
    poly([[x-335,y-200,35],[x,y+90,38],[x-335,y+200,36]],[237,233,222]);
    poly([[x+335,y-200,35],[x,y+90,38],[x+335,y+200,36]],[242,238,227]);disc(x+5,y+36,40,40,8,ORANGE);
  }
  const seedpoints=Array.from({length:36},(_,i)=>({i,x:(rng()-.5)*950,y:(rng()-.5)*600,r:18+rng()*10,a:rng()*PI*2}));
  function clusters(x,y,p,mode=0){
    const centers=[[-250,10],[80,-155],[290,105]];
    for(let k=0;k<3;k++)disc(x+centers[k][0],y+centers[k][1],8,147,14,[239,237,228]);
    seedpoints.forEach((q,i)=>{const group=i%3,c=centers[group],a=i*2.39996,r=25+Math.sqrt(Math.floor(i/3))*26,end=[c[0]+Math.cos(a)*r,c[1]+Math.sin(a)*r],k=ease(clamp((p-i*.004)/.74));
      bead(x+mix(q.x,end[0],k),y+mix(q.y,end[1],k),35+Math.sin(PI*k)*90,q.r,mode&&i%5===0?[110,114,112]:ORANGE);});
  }
  function measurement(x,y,p,missing=false){
    const heights=[105+100*ease(p),112+35*ease(p)];
    for(let i=0;i<2;i++){const xx=x+(i?190:-190);beam(xx,y,5,160,260,24,[220,219,211],.06);beam(xx,y,29,115,210,heights[i],i?METAL:ORANGE,.06);
      for(let j=0;j<5;j++){if(missing&&i===1&&j===2)continue;sheet(xx,y-38+j*23,45+heights[i]+j*4,120,100,.06,0,'');}}
    line([[x-430,y+200,30],[x+450,y+200,30]],[113,115,108],6);
    for(let k=0;k<9;k++)line([[x-400+k*100,y+190,30],[x-400+k*100,y+212,30]],[113,115,108],3);
  }
  function scroll(x,y,p){
    const n=18,width=650,len=930;
    for(let i=0;i<n;i++){const u=i/n,v=(i+1)/n,curve=q=>{const v0=q*len-len/2;return[v0,30+Math.pow(Math.max(0,(Math.abs(v0)-300)/165),2)*150];},a=curve(u),b=curve(v);
      poly([[x-width/2,y+a[0],a[1]],[x+width/2,y+a[0],a[1]],[x+width/2,y+b[0],b[1]],[x-width/2,y+b[0],b[1]]],PAPER);}
    for(let i=0;i<6;i++){const yy2=y-230+i*90;poly([[x-240,yy2-3,34],[x+230,yy2-3,34],[x+230,yy2+3,34],[x-240,yy2+3,34]],[190,187,177]);}
  }

  // Documents below quote the canonical synthetic teaching case. They are drawn as
  // objects in the film, not presented as screenshots or measured embedding coordinates.
  function designed(key,w,h,draw){
    const c=make(w,h),p=c.getContext('2d');
    p.fillStyle='#fffdf7';p.fillRect(0,0,w,h);
    p.globalAlpha=.17;p.fillStyle=p.createPattern(grain,'repeat');p.fillRect(0,0,w,h);p.globalAlpha=1;
    const wash=p.createLinearGradient(0,0,w,h);wash.addColorStop(0,'rgba(255,255,255,.22)');wash.addColorStop(1,'rgba(105,86,55,.08)');p.fillStyle=wash;p.fillRect(0,0,w,h);
    draw(p,w,h);designs.set(key,c);return c;
  }
  function txt(p,s,x,y,size=52,color='#303334',weight=600,align='left'){
    p.font=weight+" "+size+"px 'Pretendard', sans-serif";p.fillStyle=color;p.textAlign=align;p.textBaseline='middle';p.fillText(s,x,y);
  }
  function rule(p,x,y,w,color='#e47a35',h=6){p.fillStyle=color;p.fillRect(x,y,w,h);}
  function doc(key,header,lines,footer='',accent=false){
    return designed(key,1000,650,(p,w,h)=>{
      rule(p,65,65,74,accent?'#d36b27':'#a4a39c',10);
      txt(p,header,65,145,66,'#303334',730);
      lines.forEach((s,j)=>txt(p,s,65,260+j*93,54,'#565852',520));
      if(footer){
        p.font="500 42px 'Pretendard', sans-serif";
        const words=footer.split(' '),rows=[];let row='';
        for(const word of words){const next=row?row+' '+word:word;if(row&&p.measureText(next).width>870){rows.push(row);row=word;}else row=next;}
        if(row)rows.push(row);rows.slice(0,2).forEach((line,j)=>txt(p,line,65,rows.length===1?553:528+j*45,42,'#7d7d73',500));
      }
    });
  }
  doc('@cover','교육 담당자의 AI 업무',['자료 조사에서','다음 교육의 개선안까지'],'교원그룹 인재개발팀 워크숍',true);
  doc('@research','자료 조사',['발언과 실행계획','발표일과 적용 범위'],'공개 자료의 근거를 남깁니다');
  doc('@design','교육 설계안',['우리 팀 AI 활용 과제','선택 이유 · 4주 시험 계획'],'같은 설계로 발표자료와 웹 활동지 제작',true);
  doc('@operation','교육 운영 기록',['공지와 참여','질문 · 응답 · 투표 · 퀴즈'],'반응을 기록으로 남깁니다');
  doc('@report','다음 교육 개선안',['원자료에서 확인한 문제','다음 운영에서 바꿀 일'],'판단의 근거와 해석 범위를 함께 남깁니다',true);
  doc('@profile','한충석',['현대제철 컬처디자인팀','AI 업무 활용 연구','조직문화 진단 · 개입 설계'],'학습소모임 리더 · 사내강사 등을 통한 AX 지원');
  doc('@public','교원그룹 공개 자료',['경영진의 발언','그룹의 실행계획'],'발표일 · 적용 범위를 함께 확인');
  doc('@synthetic','실습용 업무기록',['가상 팀의 업무와 교육 운영','교육 후 반응과 업무 변화'],'실제 교원그룹 내부 실적이 아닙니다',true);
  designed('@record',1100,720,p=>{
    txt(p,'실습용 업무기록',75,72,38,'#a85626',650);
    txt(p,'운영지원팀 · 월간 보고',75,145,61,'#303334',700);
    [['자료 취합','24시간'],['보고 초안','12시간'],['검토 지원','8시간']].forEach((r,i)=>{
      const yy=274+i*126;txt(p,r[0],75,yy,60,'#4b4e4c',560);txt(p,r[1],1005,yy,86,i===0?'#c3662a':'#424643',720,'right');
      rule(p,75,yy+57,930,'#d9d7ce',3);
    });
    txt(p,'교육 전 2차 · 월 작업시간',75,656,35,'#787b73',500);
  });
  doc('@practice','교육에서 연습',['세 후보를 같은 기준으로 비교','한 과제의 4주 시험 계획'],'팀장이 선택 이유와 검토 방법을 설명');
  doc('@support','현업에서 지원',['공통 양식과 접근 권한','최종검토자와 시험 시간'],'권한·절차·업무 조건을 함께 확인');
  doc('@plan','우리 팀 AI 활용 과제',['과제의 선택 이유','담당 · 기간 · 자료 · 비교 방법'],'4주 시험 계획을 직접 작성합니다',true);
  doc('@example','완성된 예시',['후보의 비교 기준','선택 이유와 시험 방법'],'먼저 전체 과정을 봅니다');
  doc('@hint','일부만 채운 계획',['자료와 비교 기준은 힌트로','담당과 시험 기간은 직접 작성'],'도움을 조금씩 줄입니다');
  doc('@own','직접 작성한 계획',['선택 이유를 설명하고','기준에 따라 다시 검토'],'각 팀의 과제를 결정합니다',true);
  doc('@ppt','발표자료',['우리 팀 AI 활용 과제','후보 비교 → 선택 이유'],'교육 설계안과 대조',true);
  doc('@web','웹 활동지',['선택 이유를 작성하고','4주 시험 계획을 검토'],'같은 목표 · 같은 평가 기준');
  doc('@inputs','업무 기록 · 설계안',['자료 취합 24시간','후보를 비교하고 계획을 작성'],'ChatGPT에 원자료와 요청을 함께 전달');
  doc('@answer','검토할 답변',['원문과 수치가 맞는가','내 업무에 채택할 부분은 무엇인가'],'교육 담당자가 확인합니다',true);
  doc('@files','작업 폴더',['교육 설계안','발표자료 · 웹 활동지'],'Codex가 읽고 고친 실제 파일');
  doc('@result','파일을 열어 확인',['내용을 원자료와 대조','링크와 활동을 직접 실행'],'화면이 아닌 결과물로 검토',true);
  doc('@recipient','수신자별 정보',['이름 · 교육 일정 · 링크','수신자와 안내 내용을 대조'],'Excel에서 준비하는 실습용 정보');
  doc('@letter','교육 안내',['이름과 일정을 채운 안내','수신자 · 본문을 미리 확인'],'Outlook에서 메일 미리보기',true);
  doc('@participants','교육에 참석한 집단',['교육 전의 조건','교육 뒤의 행동과 생산성'],'사전 조건을 맞춘 집단 비교',true);
  doc('@comparison','참석하지 않은 집단',['교육 전의 조건','교육 뒤의 행동과 생산성'],'같은 기준으로 변화를 비교');
  doc('@limits','해석할 수 있는 범위',['표본과 빠진 자료','교육 전 변화의 흐름'],'결과와 한계를 같은 보고서에 기록');
  const remarks=[
    ['취합 순서',0],['원본 대조',0],['접근 권한',1],['확인 시간',1],['시험 일정',1],
    ['오류 검토',1],['양식 확인',0],['비교 자료',1],['기초 설명',1],['효과 확인',1],
    ['측정 기준',1],['권한·양식',1],['오류율 확인',1],['적용 일정',1],['검토 기준',1]
  ];
  remarks.forEach((r,i)=>designed('@r'+i,700,170,p=>{rule(p,24,30,16,r[1]?'#797e76':'#d77837',110);txt(p,r[0],80,88,92,'#434943',620);}));
  designed('@quote1',1000,650,p=>{
    txt(p,'실습용 후기 · 대표 원문',60,65,35,'#a65a2b',600);
    ['자료를 취합하는 순서를 나누니','시작할 업무가','분명해졌습니다.'].forEach((s,i)=>txt(p,s,60,182+i*91,55,'#353936',650));
    rule(p,60,444,780,'#d97836',5);
    txt(p,'안심/신뢰 0.92   기쁨 0.76   기대감 0.71',60,518,40,'#a1582c',650);
    txt(p,'KOTE 모델 점수 일부 · 원문과 대조',60,589,34,'#757a72',500);
  });
  designed('@quote2',1000,650,p=>{
    txt(p,'실습용 후기 · 대표 원문',60,65,35,'#a65a2b',600);
    ['보고 초안은 빨리 만들 수 있었지만','오류 검토는','더 연습해야겠습니다.'].forEach((s,i)=>txt(p,s,60,182+i*91,51,'#353936',650));
    rule(p,60,444,780,'#d97836',5);
    txt(p,'다음 조치: 오류를 검토할 연습 시간',60,528,46,'#a1582c',650);
    txt(p,'묶음의 해석을 원문에서 다시 확인',60,598,34,'#757a72',500);
  });
  // The lens uses the actual numeric row, in the same orientation as the record.
  [0,1,2].forEach(i=>designed('@lens'+i,512,512,p=>{
    p.clearRect(0,0,512,512);
    const metal=p.createLinearGradient(40,20,475,485);
    metal.addColorStop(0,'#f9f8e9');metal.addColorStop(.28,'#87918a');metal.addColorStop(.52,'#c3c9bc');metal.addColorStop(.77,'#4b5652');metal.addColorStop(1,'#e2e3d4');
    p.fillStyle=metal;p.beginPath();p.arc(256,256,253,0,PI*2);p.fill();
    p.save();p.beginPath();p.arc(256,256,229,0,PI*2);p.clip();
    p.fillStyle='#fffdf7';p.fillRect(0,0,512,512);
    p.globalAlpha=.13;p.fillStyle=p.createPattern(grain,'repeat');p.fillRect(0,0,512,512);p.globalAlpha=1;
    p.drawImage(designs.get('@record'),720,214+i*126,325,120,38,178,436,161);
    const glass=p.createLinearGradient(60,50,450,480);glass.addColorStop(0,'rgba(255,255,255,.34)');glass.addColorStop(.55,'rgba(255,255,255,0)');glass.addColorStop(1,'rgba(166,187,173,.09)');p.fillStyle=glass;p.fillRect(0,0,512,512);p.restore();
  }));
  designed('@g1',900,220,p=>{txt(p,'업무 절차·양식',450,108,95,'#454a44',650,'center');});
  designed('@g2',900,220,p=>{txt(p,'실습·현업 적용',450,108,95,'#454a44',650,'center');});
  designed('@pass',800,300,p=>{txt(p,'자료 취합 · 24시간',400,144,78,'#bc612a',700,'center');});
  designed('@change',800,220,p=>{txt(p,'변화',400,103,86,'#454a44',650,'center');});
  ['자료 조사','설계 · 제작','교육 운영','평가 · 보고'].forEach((label,k)=>designed('@scroll'+k,800,220,p=>{
    txt(p,label,400,92,76,'#353c36',650,'center');rule(p,155,166,490,'#dc7636',6);
  }));

  const miniLabels={
    '@research':'자료 조사','@design':'교육 설계안','@report':'결과 보고',
    '@public':'공개 자료','@plan':'4주 시험 계획','@inputs':'업무 기록 · 설계안',
    '@files':'작업 폴더','@recipient':'수신자별 정보','@practice':'학습목표',
    '@result':'평가 기준'
  };
  Object.entries(miniLabels).forEach(([key,label])=>designed('@mini'+key,1000,650,p=>{
    rule(p,70,90,130,'#cc7438',12);txt(p,label,500,320,104,'#373d37',650,'center');rule(p,170,430,660,'#d4d5ca',5);
  }));
  designed('@evidence',700,200,p=>{txt(p,'근거',350,100,92,'#a95f2c',650,'center');});
  function docPile(key,x,y,p,w=1000,h=650){
    for(let k=0;k<4;k++)sheet(x-k*5,y+k*3,18+k*5,w,h,-.09+k*.008,0,k===3?key:'');
  }
  function scopeLegacy(x,y,z,focus=0){
    const rr=168,outer=[],inner=[];
    for(let k=0;k<64;k++){const a=k*PI/32;outer.push([x+rr*Math.cos(a),y+rr*Math.sin(a),z]);inner.push([x+(rr-16)*Math.cos(a),y+(rr-16)*Math.sin(a),z]);}
    for(let k=0;k<64;k++)poly([outer[k],outer[(k+1)%64],inner[(k+1)%64],inner[k]],k<32?[88,96,92]:[181,184,174]);
    const Q=[[x-152,y-152,z-1],[x+152,y-152,z-1],[x+152,y+152,z-1],[x-152,y+152,z-1]];
    poly(Q,PAPER,texture('@scope'+focus),true);
    beam(x+190,y+135,z-24,200,34,24,METAL,.59);
    line([inner[35],inner[39],inner[43],inner[47]],[255,255,246],6);
  }
  function scope(x,y,z,focus=0){
    const r=130;
    const q=[[-r,-r,0],[r,-r,0],[r,r,0],[-r,r,0]].map(a=>xform(a,x,y,z,-.066));
    poly(q,PAPER,texture('@lens'+focus),true);
    beam(x+169,y+128,z-25,178,30,24,METAL,.62);
  }
  function smallStack(x,y,key,p,w=500,h=345){
    for(let k=0;k<4;k++)sheet(x-k*5,y+k*5,20+k*6,w,h,-.06,0,k===3?(designs.has('@mini'+key)?'@mini'+key:key):'');
  }
  designed('@entryDesign',1000,650,p=>{
    rule(p,65,65,74,'#d36b27',10);txt(p,'교육 설계안',65,145,70,'#303334',730);
    txt(p,'우리 팀의 AI 활용 과제',65,264,58,'#565b53',560);
    
    rule(p,65,520,870,'#d8d8ce',3);txt(p,'학습목표와 활동으로 연결',65,590,43,'#7d8077',500);
  });
  designed('@entryReport',1000,650,p=>{
    rule(p,65,65,74,'#d36b27',10);txt(p,'다음 교육의 개선안',65,145,66,'#303334',730);
    txt(p,'확인한 결과와 해석의 범위',65,264,52,'#565b53',560);
    
    rule(p,65,520,870,'#d8d8ce',3);txt(p,'무엇을 바꿀지 설명합니다',65,590,43,'#7d8077',500);
  });
  function workJourney(p,known=false){
    // One selected row leaves the source and becomes part of the next document.
    docPile('@record',-410,-100,p,820,536);
    docPile(known?'@entryReport':'@entryDesign',350,115,p,900,585);
    const move=pulse(p,.16,.76);
    const x=mix(-410,290,move),y=mix(-164,220,move),z=39+175*Math.sin(PI*move);
    sheet(x,y,z,520,155,mix(-.09,-.066,move),.025*Math.sin(PI*move),'@pass');
    if(move>.88)ribbon([[30,296,39],[30+520*pulse(p,.78,.95),296,39]],8);
  }
  function recordScene(i,p){
    const travel=pulse(p,.1,.78);
    if(i===7||i===8){
      docPile('@public',0,10,p,1090,710);
      const width=720*pulse(p,i===7?.3:.08,.78);
      ribbon([xform([-470,135,0],-15,19,35,-.066),xform([-470+width,135,0],-15,19,35,-.066)],8);
      if(i===8){sheet(350,-145,115,370,160,-.06,.06,'근거');}
    }else if(i===9){
      smallStack(-620,-90,'@public',p,420,290);
      docPile('@record',160,25,p,1040,680);
      sheet(mix(-480,120,travel),mix(-110,-280,travel),70+110*Math.sin(travel*PI),350,100,.03,.03,'@evidence');
    }else{
      docPile('@record',-70,15,p,1110,730);
      const scan=pulse(p,.04,.44),focus=scan<.28?2:scan<.58?1:0;
      const ly=mix(190,-90,scan);
      scope(280,ly,105,focus);
      ribbon([xform([-480,-29,0],-85,24,37,-.066),xform([-480+940*pulse(p,.47,.77),-29,0],-85,24,37,-.066)],9);
      if(p>.72){const s=pulse(p,.72,.96);sheet(mix(-30,-240,s),mix(260,340,s),90+70*Math.sin(s*PI),520,150,-.05,0,'@pass');}
    }
  }
  function splitWork(p){
    const s=pulse(p,.05,.65);
    smallStack(-490-40*s,0,'@practice',p,660,440);
    smallStack(330+80*s,20,'@support',p,660,440);
    sheet(mix(0,-490,s),180,80+160*Math.sin(s*PI),500,150,-.04,0,'@pass');
  }
  function planning(i,p){
    if(i===12){
      docPile('@plan',180,20,p,990,645);
      const a=pulse(p,.15,.72);sheet(mix(-660,-640,a),mix(160,80,a),39+100*Math.sin(PI*a),380,130,-.04,.03,'@pass');
    }else if(i===13){
      const keys=['@practice','@plan','@result'];
      keys.forEach((k,j)=>{const s=pulse(p,j*.18,.38+j*.18);sheet((j-1)*470,35,35+Math.sin((1-s)*.8)*140,480,330,(j-1)*.07,(1-s)*.45,designs.has('@mini'+k)?'@mini'+k:k);});
    }else{
      const step=p<.31?0:p<.65?1:2;
      const keys=['@example','@hint','@own'];
      const flip=pulse(p,step===0?0:step===1?.31:.65,step===0?.19:step===1?.50:.85);
      docPile(keys[step],0,0,p,1070,700);
      for(let k=0;k<3-step;k++)beam(-415+k*70,300,0,42,120,28,[189,190,179],0);
      sheet(355,-190,86+45*(1-flip),320,220,.1,.06,step===0?'예시':step===1?'힌트':'직접 작성');
    }
  }
  function hingedOutput(side,angle,key){
    const w=710,h=465,cy=120,z=52;
    const u=side<0?[w,0,0,w]:[0,w,w,0],v=[-h/2,-h/2,h/2,h/2];
    const q=u.map((a,k)=>[side*(22+a*Math.cos(angle)),cy+v[k],z+a*Math.sin(angle)]);
    const under=q.map(a=>[a[0],a[1],a[2]-3]);
    for(let k=0;k<4;k++)poly([under[k],under[(k+1)%4],q[(k+1)%4],q[k]],[209,204,192]);
    poly(q,PAPER,texture(key));
  }
  function unfoldOutput(i,p){
    const s=pulse(p,.12,.69);
    if(i===15||i===16){
      // A connected gatefold: the same design sheet feeds both leaves.
      smallStack(0,-315,'@design',p,580,377);
      const angle=mix(i===15?.44:.32,.025,s);
      hingedOutput(-1,angle,'@ppt');hingedOutput(1,angle,'@web');
      ribbon([[0,-120,55],[0,352,55]],24);
      const verify=pulse(p,.65,.92);
      ribbon([[-650,336,67],[-650+570*verify,336,67]],8);
      ribbon([[80,336,67],[80+570*verify,336,67]],8);
      return;
    }
    const origin=i===17?'@inputs':'@files',l=origin,r=i===17?'@answer':'@result';
    smallStack(0,-260,origin,p,600,390);
    sheet(-390,90,80,700,470,-.06,-.22*(1-s),l);
    sheet(390,95,86,700,470,.06,.22*(1-s),r);
    const check=pulse(p,.5,.9);
    ribbon([xform([-300,213,0],-390,90,83,-.06,-.22*(1-s)),xform([-300+530*check,213,0],-390,90,83,-.06,-.22*(1-s))],8);
    ribbon([xform([-300,213,0],390,95,89,.06,.22*(1-s)),xform([-300+530*check,213,0],390,95,89,.06,.22*(1-s))],8);
    sheet(mix(-420,400,check),-135,160+Math.sin(PI*check)*100,370,106,.02,.02,'@evidence');
  }
  function mailWork(i,p){
    const s=pulse(p,.08,.79);
    if(i===19){
      smallStack(-360,-80,'@design',p,650,430);
      envelope(340,80,s,'안내');
      sheet(mix(-280,290,s),-20,70+Math.sin(PI*s)*180,520,330,.05,.08,'@letter');
    }else if(i===20){
      docPile('@operation',0,0,p,1060,700);
      const words=['질문','응답','투표','기록'];
      words.forEach((w,k)=>{const q=pulse(p,.08+k*.12,.45+k*.13);sheet(mix(-650+(k%2)*130,570,q),-180+k*110,65+Math.sin(PI*q)*110,300,170,(k-1.5)*.05,.08,w);});
    }else{
      smallStack(-460,-40,'@recipient',p,690,455);
      sheet(385,60,65,780,510,.05,-.06,'@letter');
      const q=pulse(p,.18,.67);sheet(mix(-430,650,q),200,95+Math.sin(PI*q)*120,300,150,.03,.02,'확인');
    }
  }

  designed('@ceramic',900,900,p=>{
    p.clearRect(0,0,900,900);
    const g=p.createRadialGradient(290,230,35,450,450,448);
    g.addColorStop(0,'#fffef5');g.addColorStop(.62,'#eeeee4');g.addColorStop(.92,'#d4d9ce');g.addColorStop(.985,'#f7f7ed');g.addColorStop(1,'#aeb6a8');
    p.fillStyle=g;p.beginPath();p.arc(450,450,446,0,PI*2);p.fill();
    p.save();p.beginPath();p.arc(450,450,443,0,PI*2);p.clip();p.globalAlpha=.07;p.fillStyle=p.createPattern(grain,'repeat');p.fillRect(0,0,900,900);p.restore();
  });
  function tray(x,y,r){
    disc(x,y,2,r,12,[223,228,214]);
    poly([[x-r,y-r,15],[x+r,y-r,15],[x+r,y+r,15],[x-r,y+r,15]],PAPER,texture('@ceramic'),true);
  }
  const remarkStart=remarks.map((r,i)=>({x:(rng()-.5)*1320,y:(rng()-.5)*620,a:(rng()-.5)*.32}));
  function reviewWorld(i,p){
    if(i===23){
      const s=pulse(p,.08,.78);
      for(let k=0;k<5;k++)sheet(-150+k*75,-125+k*65,15+k*4,680,440,-.14+k*.04,.03,'');
      sheet(mix(-200,0,s),mix(20,0,s),70+110*s,1110,720,-.045,.03,'@quote1');
      ribbon([[-470,136,193],[-470+780*pulse(p,.4,.78),136,193]],9);
      return;
    }
    const gather=pulse(p,.10,.48),reveal=i===24?pulse(p,.68,.94):0;
    // Two groups, exactly as the current case: 3 and 12 unique sentences.
    worldAlpha=1-.72*reveal;
    tray(-500,-5,250);tray(260,0,445);
    sheet(-500,-275,22,450,110,0,0,'@g1');sheet(260,-345,22,600,146,0,0,'@g2');
    let n0=0,n1=0;
    remarks.forEach((r,k)=>{
      const g=r[1],n=g?n1++:n0++,end=g?[260+(n%3-1)*290+Math.floor(n/3)*5,-190+Math.floor(n/3)*120+(n%3)*10]:[-500,-130+n*132],a=remarkStart[k];
      let x=mix(a.x,end[0],gather),y=mix(a.y,end[1],gather),z=36+Math.sin(PI*gather)*105;
      if(k===5&&i===24){
        x=mix(x,0,reveal);y=mix(y,15,reveal);z=mix(z,245,reveal);
        worldAlpha=1;
        sheet(x,y,z,mix(258,1070,reveal),mix(63,696,reveal),mix(a.a*(1-gather),-.03,reveal),.02,reveal>.2?'@quote2':'@r'+k);
        worldAlpha=1-.72*reveal;
      }else{
        y-=reveal*170;z-=reveal*15;sheet(x,y,z,258,63,a.a*(1-gather),.02,'@r'+k);
      }
    });
    worldAlpha=1;
  }
  function compareWork(i,p){
    const s=pulse(p,.10,.72);
    if(i===27){
      docPile('@limits',180,0,p,1000,650);
      // A vacant position remains visible: no invented result or interpolated observation.
      sheet(-650,-85,75,360,250,-.06,.04,'표본');sheet(-650,225,55,360,250,-.06,0,'사전 흐름');
      return;
    }
    smallStack(-440,-100,'@participants',p,760,510);
    smallStack(440,-100,'@comparison',p,760,510);
    const y=220,end=mix(-780,780,s);
    line([[-780,y,35],[end,y,35]],[141,145,132],5);
    for(const x of [-700,-200,200,700])if(x<=end)beam(x,y,20,22,42,24,[175,177,164]);
    if(i===26){
      const q=pulse(p,.36,.86);sheet(-440,mix(360,300,q),80,400,110,-.04,.03,'@change');
      sheet(440,mix(360,300,q),80,400,110,.04,.03,'@change');
    }
  }
  function ending(i,p){
    if(i===28){
      docPile('@report',-220,-20,p,1000,650);
      const q=pulse(p,.08,.78);
      sheet(mix(-600,570,q),mix(245,-240,q),95+150*Math.sin(PI*q),380,135,-.06,.02,'@pass');
      sheet(mix(660,570,q),mix(-170,150,q),100+160*Math.sin(PI*q),500,325,.04,.03,'@quote2');
    }else if(i===29){
      const q=pulse(p,.04,.92);scroll(0,0,q);
      sheet(0,mix(-310,300,q),245,750,206,0,0,'@scroll'+(q<.25?0:q<.5?1:q<.75?2:3));
    }else{
      workJourney(p,true);
    }
  }
  const titles=[
    ['교육 업무를 잇는 AI','자료 조사부터 결과 보고까지','left'],
    ['교원그룹 인재개발팀 워크숍','한 사례를 끝까지','center'],
    ['강사 소개','','right'],
    ['분석에서 평가까지','ADDIE','left'],
    ['교육 업무의 다섯 단계','','center'],
    ['가상 교육 사례','우리 팀 AI 활용 과제','right'],
    ['사례의 성격','','left'],
    ['교육요구 분석','어디서 시작할까요?','left'],
    ['공개 자료','발언과 실행계획','right'],
    ['회사 방향에서 팀의 업무로','','left'],
    ['실습용 업무기록','어디에 시간이 쓰일까요?','left'],
    ['교육 담당자의 판단','연습과 현업 지원','center'],
    ['학습목표','선택 이유를 설명하기','right'],
    ['목표 · 활동 · 평가','','left'],
    ['학습 지원','예시에서 독립 수행으로','center'],
    ['설계에서 제작으로','','left'],
    ['같은 목표 · 같은 기준','두 가지 학습자료','center'],
    ['ChatGPT','원자료와 함께 요청','left'],
    ['Codex','파일을 열어 확인','right'],
    ['교육 운영','','left'],
    ['참여를 기록으로','','right'],
    ['XLMultimail','보내기 전 미리보기','left'],
    ['교육 평가','운영 기록에서 개선의 근거로','center'],
    ['KOTE','점수에서 원문으로','left'],
    ['문장 임베딩','비슷한 후기를 묶고 다시 읽기','left'],
    ['서로 다른 질문','반응과 업무 변화','right'],
    ['사전 조건을 맞춘 두 집단','변화의 차이','left'],
    ['해석의 범위','','right'],
    ['평가에서 다음 교육으로','','left'],
    ['수업 뒤에도 같은 순서로','하나의 세로 스크롤 웹페이지','right'],
    ['교원그룹 인재개발팀 워크숍','자료 조사부터 결과 보고까지','center']
  ];
  const roots=[],root=document.getElementById('scene-text');
  titles.forEach((a,i)=>{
    const sec=document.createElement('section');sec.className='scene';sec.id='s'+String(i+1).padStart(2,'0');
    sec.innerHTML='<div class="annotation '+a[2]+'"><p class="eyebrow">'+a[0]+'</p>'+(a[1]?'<h1 class="hero">'+a[1]+'</h1>':'')+'</div>';
    if(i===24)sec.innerHTML+='<p class="case-note">실습용 후기 68건 · 고유 문장 15개 · 2개 묶음 / 위치는 개념 연출</p>';
    root.appendChild(sec);roots.push(sec.querySelector('.annotation'));
    scene('#'+sec.id,i===0?0:cues[i].start,i===30?null:cues[i+1].start);
    const nodes=sec.querySelectorAll('.eyebrow,.hero');
    tl.fromTo(nodes,{y:18,opacity:0},{y:0,opacity:1,duration:.65,ease:'power3.out',stagger:.08},cues[i].start);
    if(i<30)tl.to(nodes,{y:-12,opacity:0,duration:.22,ease:'power2.in'},cues[i+1].start-.27);
    if(i===24)tl.to(sec.querySelectorAll('.annotation,.case-note'),{opacity:0,duration:cues[i].duration*.1,ease:'power2.inOut'},cues[i].start+cues[i].duration*.65);
  });
  function path(g,p){g.beginPath();p.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));g.closePath();}
  function tri(g,img,A,B,C,U,V,T){
    const den=U[0]*(V[1]-T[1])+V[0]*(T[1]-U[1])+T[0]*(U[1]-V[1]);if(Math.abs(den)<.0001)return;
    const solve=(v0,v1,v2)=>[(v0*(V[1]-T[1])+v1*(T[1]-U[1])+v2*(U[1]-V[1]))/den,(v0*(T[0]-V[0])+v1*(U[0]-T[0])+v2*(V[0]-U[0]))/den,(v0*(V[0]*T[1]-T[0]*V[1])+v1*(T[0]*U[1]-U[0]*T[1])+v2*(U[0]*V[1]-V[0]*U[1]))/den];
    const q=solve(A[0],B[0],C[0]),r=solve(A[1],B[1],C[1]);g.save();path(g,[A,B,C]);g.clip();g.transform(q[0],r[0],q[1],r[1],q[2],r[2]);g.drawImage(img,0,0);g.restore();
  }
  // Immutable, height-specific soft shadows. No filtered canvas is uploaded each frame.
  const shadowImages=[1.5,4,8].map((blur,i)=>{
    const canvas=make(512,512),g=canvas.getContext('2d'),alpha=[.16,.115,.085][i];
    g.fillStyle='rgba(55,49,37,'+alpha+')';g.shadowColor='rgba(55,49,37,'+alpha+')';g.shadowBlur=blur;
    g.fillRect(32,32,448,448);return canvas;
  }),sphereSprite=new Map();
  function sphereImage(color){
    const key=color.join();if(sphereSprite.has(key))return sphereSprite.get(key);
    const c=make(160,160),g=c.getContext('2d'),rad=g.createRadialGradient(48,40,3,76,82,76);
    rad.addColorStop(0,cols(color.map(v=>v*.55+114)));rad.addColorStop(.34,cols(color));rad.addColorStop(.82,cols(color.map(v=>v*.64)));rad.addColorStop(1,cols(color.map(v=>v*.40)));
    g.fillStyle=rad;g.beginPath();g.arc(80,80,76,0,PI*2);g.fill();sphereSprite.set(key,c);return c;
  }
  [ORANGE,METAL,[110,114,112]].forEach(sphereImage);
  function paint(){
    ctx.drawImage(floor,0,0);
    for(const f of faces){
      if(f.transparent||f.points.length!==4)continue;
      const n=norm(cross(sub(f.points[1],f.points[0]),sub(f.points[2],f.points[0])));
      if(n[2]<.55)continue;
      const height=f.points.reduce((a,q)=>a+q[2],0)/4;
      const a=f.points.map(p=>[p[0]+p[2]*.42,p[1]+p[2]*.58,0]);
      const center=a.reduce((acc,p)=>acc.map((v,i)=>v+p[i]/4),[0,0,0]);
      const q=a.map(p=>project(p.map((v,i)=>center[i]+(v-center[i])*(512/448))));
      const im=shadowImages[height<50?0:height<130?1:2];ctx.save();ctx.globalAlpha=f.alpha;
      tri(ctx,im,q[0],q[1],q[2],[0,0],[512,0],[512,512]);tri(ctx,im,q[0],q[2],q[3],[0,0],[512,512],[0,512]);ctx.restore();
    }
    faces.forEach((f,j)=>{f.order=j;f.q=f.points.map(project);f.depth=f.q.reduce((s,p)=>s+p[2],0)/f.q.length;});
    faces.sort((a,b)=>(a.points.reduce((s,p)=>s+p[2],0)/a.points.length)-(b.points.reduce((s,p)=>s+p[2],0)/b.points.length)||b.depth-a.depth||a.order-b.order);
    for(const f of faces){
      if(f.q.some(p=>p[2]<10))continue;
      ctx.save();ctx.globalAlpha=f.alpha;
      const n=norm(cross(sub(f.points[1],f.points[0]),sub(f.points[2],f.points[0]))),brightness=.52+.48*Math.abs(dot(n,L));
      if(!f.transparent){path(ctx,f.q);ctx.fillStyle=cols(f.color.map(v=>v*brightness));ctx.fill();}
      if(f.img&&f.q.length===4){const q=f.q,im=f.img;tri(ctx,im,q[0],q[1],q[2],[0,0],[im.width,0],[im.width,im.height]);tri(ctx,im,q[0],q[2],q[3],[0,0],[im.width,im.height],[0,im.height]);if(!f.transparent){path(ctx,q);ctx.fillStyle='rgba(42,37,31,'+(.5*(1-brightness))+')';ctx.fill();}}
      ctx.restore();
    }
    for(const l of lines){ctx.beginPath();l.points.map(project).forEach((p,i)=>i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1]));ctx.strokeStyle=cols(l.color);ctx.lineWidth=l.width;ctx.lineCap='round';ctx.stroke();}
    spheres.sort((a,b)=>project(b.p)[2]-project(a.p)[2]);
    for(const s of spheres){const q=project(s.p),size=s.r*2*cam.F/q[2];ctx.drawImage(sphereImage(s.color),q[0]-size/2,q[1]-size/2,size,size);}
  }

  function film(t){
    let i=cues.findIndex((c,k)=>t<(cues[k+1]?cues[k+1].start:c.end+10));if(i<0)i=30;
    const c=cues[i],p=clamp((t-c.start)/c.duration),inspect=pulse(p,.18,.78);
    let yaw=-.08,el=59,dist=1740,tx=0,ty=0,tz=20;
    // Each move has one role: find a line, open an output, reveal a group, compare.
    if(i===0){yaw=-.24;el=54;dist=mix(1920,1640,inspect);}
    if(i===1){yaw=mix(-.12,.08,inspect);el=64;dist=mix(2050,1960,inspect);tx=mix(-90,80,inspect);}
    if(i===2){yaw=.06;el=64;dist=mix(1810,1510,inspect);tx=30;}
    if(i===3||i===4){yaw=mix(-.26,.04,inspect);el=i===4?66:51;dist=i===4?1850:1700;}
    if(i===5){yaw=.18;el=59;dist=mix(1960,1680,inspect);}
    if(i===6){yaw=-.07;el=67;dist=1680;}
    if(i>=7&&i<=11){yaw=mix(-.15,.02,inspect);el=i===10?68:60;dist=i===10?mix(1810,1600,inspect):i===9?2000:i===11?1900:1750;tx=i===9?40:0;}
    if(i>=12&&i<=14){yaw=i===13?mix(-.22,.12,inspect):.06;el=i===14?62:54;dist=i===13?1910:1740;}
    if(i>=15&&i<=18){yaw=mix(-.16,.16,inspect);el=60;dist=mix(2170,2070,inspect);ty=-25;}
    if(i>=19&&i<=21){yaw=i===20?.1:mix(.15,-.08,inspect);el=i===21?65:57;dist=i===20?1950:1900;}
    if(i>=22&&i<=24){yaw=i===23?-.04:mix(.14,-.06,inspect);el=i===23?67:72;dist=i===24?mix(1960,1730,pulse(p,.65,.94)):i===23?1810:1980;tz=i===24?mix(25,110,pulse(p,.65,.94)):20;}
    if(i>=25&&i<=27){yaw=i===26?mix(-.1,.1,inspect):.08;el=i===27?65:59;dist=i===27?1960:2040;}
    if(i>=28){yaw=i===30?mix(.16,-.12,inspect):-.06;el=i===29?69:61;dist=i===30?mix(1920,2070,inspect):i===29?1910:1850;}
    viewY=i===0?550:i===1?530:i===2?520:i===7||i===8?570:i===10?530:i===12||i===14?550:i>=15&&i<=18?570:i===23?570:i===24?mix(610,550,pulse(p,.65,.94)):i===25||i===26?560:i===29?570:i===30?510:610;
    cam=camera(yaw,el*PI/180,dist,tx,ty,tz);faces=[];lines=[];spheres=[];worldAlpha=1;
    if(i===0)docPile('@cover',0,0,p,1130,735);
    else if(i===1)workJourney(p);
    else if(i===2)docPile('@profile',0,0,p,1100,715);
    else if(i===3||i===4){
      const labels=['분석','설계','개발','운영','평가'],u=i===3?.35+p*.4:p;
      labels.forEach((label,k)=>{const q=pulse(u,k*.12,.3+k*.12);sheet((k-2)*215,20,60+60*(1-q),225,455,-.04,(1-q)*.52,label);});
      const q=pulse(p,.12,.87);ribbon([[-540,225,50],[-540+1080*q,225,50]],15);
    }else if(i===5){smallStack(0,0,'@plan',p,1010,660);for(let k=0;k<5;k++){const a=k*PI*2/5;bead(Math.cos(a)*590,Math.sin(a)*310,48+50*Math.sin(PI*p),29,k?METAL:ORANGE);}}
    else if(i===6)docPile('@synthetic',0,0,p,1110,720);
    else if(i<=10)recordScene(i,p);
    else if(i===11)splitWork(p);
    else if(i<=14)planning(i,p);
    else if(i<=18)unfoldOutput(i,p);
    else if(i<=21)mailWork(i,p);
    else if(i<=24)reviewWorld(i,p);
    else if(i<=27)compareWork(i,p);
    else ending(i,p);
    paint();
    // The wipe's state is written from t on every frame; there is no retained canvas image.
    let wx=null;
    for(const k of [7,15,22]){const d=t-cues[k].start;if(d>-.40&&d<.52)wx=-2450+ease((d+.40)/.92)*4900;}
    wipe.style.visibility=wx===null?'hidden':'visible';
    wipe.style.transform='translate3d('+(wx===null?-2450:wx)+'px,0,0)';
  }
  onFrame(film);
});




