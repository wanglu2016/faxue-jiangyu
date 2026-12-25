"use strict";
const{P,L}=SJ,KEY=Object.keys(P),COLP={yan:'#6f93bd',er:'#bd96b6',bi2:'#d98a72',she:'#c4574a',ya:'#f3efd9',bi:'#8caa74',shou:'#e6bd5b',f1:'#d98a72',f2:'#8caa74',f3:'#8d95c4',f4:'#c8ab7c',f5:'#5f9a92',tui:'#5f9a92',zu:'#c8ab7c',t1:'#d98a72',t2:'#8caa74',t3:'#8d95c4',t4:'#e6bd5b',t5:'#bd96b6',xia:'#8d95c4'};
let cur=7,part=null,tab='jia',view='jia',q=6;
const rgb=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16)/255),FAL=rgb('#e3e5d8'),SKIN=rgb('#eceee2');
// ——— 按价钱搭出一个人：面积就是价钱 ———
function build(v){const tot=KEY.reduce((s,k)=>s+(v[k]||0)*(/^(yan|er|bi|shou|f|tui|zu|t\d)/.test(k)&&k!=='bi2'?2:1),0),A=k=>v[k]?v[k]/tot*3.1:0,B=[],O=[],J={};
  const small=.0022,seg=(k,ax,ay,bx,by,ra,rb,side)=>{B.push([ax,ay,bx,by,ra,rb,k,side]);return[bx,by]};
  // 头：五官按价钱画，头要装得下
  const re=Math.sqrt((A('yan')||small*2)/Math.PI),rn=Math.sqrt((A('bi2')||small*2)/Math.PI/1.35),rm=Math.sqrt((A('she')||small*2)/Math.PI/1.5),rt=Math.sqrt((A('ya')||small*.8)/Math.PI/1.1),rr=Math.sqrt((A('er')||small*2)/Math.PI/1.3);
  const hh=re*2+rn*2.3+rm*2+rt*2.1,R=Math.max(.135,hh*.5+.03,re*2.1),torsoW=Math.max(.13,R*.62),neck=.06,tH=Math.max(.36,R*1.2),hy=-tH/2-neck-R;
  let y=hy-hh/2+re;const ex=Math.max(R*.4,re*1.06);O.push([-ex,y,-ex,y,re,re,'yan',-1],[ex,y,ex,y,re,re,'yan',1]);y+=re*.55+rn*.9;O.push([0,y-rn*.55,0,y+rn*.45,rn*.62,rn*1.02,'bi2',0]);y+=rn*1.35+rt*1.0;
  if(rm>rt){O.push([-rm*.45,y+rm*.5,rm*.45,y+rm*.5,rm,rm,'she',0]);O.push([0,y+rm*.5-rm*.75,0,y+rm*.5-rm*.55,rt*.95,rt*.95,'ya',0])}else{O.push([0,y+rt*.3,0,y+rt*.75,rt,rt,'ya',0]);O.push([-rm*.5,y+rt*1.9,rm*.5,y+rt*1.9,rm,rm,'she',0])}
  seg('_t',0,-tH*.32,0,tH*.38,torsoW,torsoW*.86,0);seg('_n',0,-tH*.5,0,hy+R*.6,.05,.05,0);seg('_h',0,hy-R*.12,0,hy+R*.12,R*.98,R*.9,0);
  const xg=A('xia'),rx=Math.sqrt((xg||small)/Math.PI/1.2);
  for(const s of[-1,1]){seg('er',s*(R*.93+rr*.5),hy-rr*.45,s*(R*.93+rr*.5),hy+rr*.35,rr*1.02,rr*.8,s);
    // 臂、手、五指
    const a=A('bi')||.018,wa=Math.sqrt(a/11),la=a/2/wa*.98,sx=s*(torsoW*.92),sy=-tH*.36,an=.34;let p=seg('bi',sx,sy,sx+s*la*.5*Math.cos(.62),sy+la*.5*Math.sin(.62),wa*1.12,wa,s);p=seg('bi',p[0],p[1],p[0]+s*la*.5*Math.cos(an-.55),p[1]+la*.5*Math.sin(an-.55),wa,wa*.82,s);
    const F=['f1','f2','f3','f4','f5'],AF=F.map(k=>A(k)||.0016),wf=AF.map(a=>Math.sqrt(a/6.4)),sum=wf.slice(1).reduce((x,y)=>x+y,0)*2.2;const rh=A('shou')?Math.sqrt(A('shou')/Math.PI):Math.max(.05,sum/2.3),hx=p[0]+s*rh*.92,hy2=p[1]-rh*.16;seg('shou',hx,hy2,hx+s*rh*.12,hy2,rh,rh*.96,s);
    const Rf=Math.max(rh*.92,sum/2.3);let ang=-Math.min(1.35,sum/Rf/2*1.05)-.12;
    F.forEach((k,i)=>{const w=wf[i],l=AF[i]/2/w;let t;if(!i)t=-Math.min(1.35,sum/Rf/2*1.05)-.12-Math.max(.62,(w+wf[1])*1.25/Rf);else{const st=w*2.2/Rf;t=ang+st/2;ang+=st}const c=Math.cos(t),n=Math.sin(t),r0=i?Rf*.93:Math.max(rh*.8,Rf*.7);seg(k,hx+s*r0*c,hy2+r0*n,hx+s*(r0+l)*c,hy2+(r0+l)*n,w,w*.88,s)});
    // 腿、脚、五趾
    const E=['t1','t2','t3','t4','t5'],AE=E.map(k=>A(k)||.0011),we=AE.map(a=>Math.sqrt(a/4.6)),se=we.reduce((x,y)=>x+y,0)*2.12,z=A('zu')||.012,rz=Math.sqrt(z/(Math.PI+1.1)),Re=Math.max(rz*1.05,se/2.2);
    const g=A('tui')||.03,wl=Math.sqrt(g/9.5),ll=g/2/wl,lx=s*Math.max(torsoW*.55,wl*1.1,rx>.12?rx*.98+wl*.7:0),ly=tH*(rx>.12?.42:.48),ex2=Math.max(Math.abs(lx)+ll*.12,Math.min(Math.abs(lx)+ll*.55,Re+we[0]*1.4-rz*.4))-Math.abs(lx);let r=seg('tui',lx,ly,lx+s*ex2*.6,ly+ll*.48,wl*1.14,wl,s);r=seg('tui',r[0],r[1],r[0]+s*ex2*.4,r[1]+ll*.48,wl,wl*.78,s);
    const zx=r[0]+s*rz*.45,zy=r[1]+rz*.72;seg('zu',zx-s*rz*.35,zy,zx+s*rz*.35,zy+rz*.08,rz,rz,s);if(Re>rz*1.12)seg('_f',zx-s*Re*.42,zy+Re*.46,zx+s*Re*.42,zy+Re*.46,Re*.5,Re*.5,s);let u=Math.PI/2+Math.min(1.1,se/Re/2);
    E.forEach((k,i)=>{const w=we[i],l=AE[i]/2/w*.7,st=w*2.12/Re;u-=st/2;const c=Math.cos(s>0?u:Math.PI-u),n=Math.sin(u);u-=st/2;seg(k,zx+Re*.95*c,zy+Re*.95*n,zx+(Re*.95+l)*c,zy+(Re*.95+l)*n,w,w*.92,s)})}
    O.push([0,tH*.5+rx*.2,0,tH*.5+rx*.62,rx,rx,'xia',0]);
  return{B,O}}
// ——— 显卡画：有符号距离场 ———
const gl=$('#gl').getContext('webgl',{alpha:true,premultipliedAlpha:false,antialias:false});const NB=40,NO=6;let prog,loc={};
if(gl){const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw gl.getShaderInfoLog(o);return o};prog=gl.createProgram();gl.attachShader(prog,sh(gl.VERTEX_SHADER,'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}'));
gl.attachShader(prog,sh(gl.FRAGMENT_SHADER,`precision highp float;uniform vec2 c,o;uniform float s;uniform vec4 B[${NB}];uniform vec4 BR[${NB}];uniform vec3 BC[${NB}];uniform vec4 O[${NO}];uniform vec4 OR[${NO}];uniform vec3 OC[${NO}];
const vec3 ink=vec3(.11,.129,.118);
float cap(vec2 p,vec4 q,vec2 r){vec2 a=p-q.xy,b=q.zw-q.xy;float h=clamp(dot(a,b)/max(dot(b,b),1e-9),0.,1.);return length(a-b*h)-mix(r.x,r.y,h);}
float fur(vec2 p,float an,float sp){float t=dot(p,vec2(-sin(an),cos(an)));return abs(fract(t/sp)-.5)*sp;}
void main(){vec2 p=(gl_FragCoord.xy-o)/s;p.y=-p.y;p+=.0032*vec2(sin(p.y*27.+1.)+.5*sin(p.y*53.+p.x*9.),sin(p.x*25.+2.)+.5*sin(p.x*49.+p.y*11.));float px=1./s,d1=1e3,d2=1e3,sm=1e3,id=-1.;vec3 col=vec3(1.);vec4 br=vec4(0.);
for(int i=0;i<${NB};i++){float d=cap(p,B[i],BR[i].xy);float k=.022;float h=clamp(.5+.5*(sm-d)/k,0.,1.);sm=mix(sm,d,h)-k*h*(1.-h);if(d<d1){if(BR[i].z!=id)d2=d1;d1=d;id=BR[i].z;col=BC[i];br=BR[i];}else if(BR[i].z!=id&&d<d2)d2=d;}
float a=smoothstep(px,-px,sm);vec3 k=col;float sp=max(.0135,5.*px);if(br.w>0.){float f=fur(p,br.z*1.7,sp);k=mix(k,k*.72,smoothstep(px*.9,0.,f-px*.25)*.8);}
float e=(d2-d1)*.5;k=mix(k,vec3(.95,.957,.925),smoothstep(2.6*px,1.6*px,e));k=mix(k,ink,smoothstep(1.1*px,.3*px,e));
k=mix(k,vec3(.95,.957,.925),smoothstep(-5.2*px,-4.2*px,sm));k=mix(k,ink,smoothstep(-2.2*px,-1.2*px,sm));vec4 r=vec4(k,a);
for(int i=0;i<${NO};i++){float d=cap(p,O[i],OR[i].xy);if(OR[i].x<=0.)continue;float m=smoothstep(px,-px,d);vec3 q=OC[i];if(OR[i].w>0.){float f=fur(p,OR[i].z*1.7+.6,sp);q=mix(q,q*.74,smoothstep(px*.9,0.,f-px*.25)*.8);}q=mix(q,vec3(.95,.957,.925),smoothstep(-4.4*px,-3.6*px,d));q=mix(q,ink,smoothstep(-2.*px,-1.1*px,d));r.rgb=mix(r.rgb,q,m);r.a=max(r.a,m);}
gl_FragColor=r;}`));gl.linkProgram(prog);gl.useProgram(prog);const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);const l=gl.getAttribLocation(prog,'p');gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,2,gl.FLOAT,false,0,0);for(const n of['c','o','s','B','BR','BC','O','OR','OC'])loc[n]=gl.getUniformLocation(prog,n)}
let now={...L[cur].v},from=null,to=null,t0=0,G=null,cam=null;
function camera(G){let a=9,b=9,c=-9,d=-9;for(const q of[...G.B,...G.O]){const r=Math.max(q[4],q[5]);a=Math.min(a,q[0]-r,q[2]-r);b=Math.min(b,q[1]-r,q[3]-r);c=Math.max(c,q[0]+r,q[2]+r);d=Math.max(d,q[1]+r,q[3]+r)}const nar=S.w<620,mx=nar?92:170,mt=nar?88:66,mb=nar?16:26,k=Math.min((S.w-2*mx)/(c-a),(S.h-mt-mb)/(d-b));return{k,x:S.w/2-(a+c)/2*k,y:mt+(S.h-mt-mb)/2-(b+d)/2*k}}
const S=Stage($('#face'),{still:true,size(){},draw,click(x,y){if(view==='jia'){const k=hitPart(x,y);part=k===part?null:k;hash();S.draw();if(k){tabGo('jia');body(tab)}}else{const i=hitStep(x,y);if(i>=0){q=i;S.draw();body(tab)}}},hover(x,y,X,Y){if(view==='jia'){const k=hitPart(x,y);S.ctx.canvas.classList.toggle('hit',!!k);const v=k&&L[cur].v[k];k?tip(`<b>${P[k]}</b>　${v?fmt(v)+' '+L[cur].u:'没有标价'}`,X,Y):tip()}else{const i=hitStep(x,y);S.ctx.canvas.classList.toggle('hit',i>=0);if(i!==hq){hq=i;S.draw()}}}});let hq=-1;
const fmt=v=>v%1?v.toFixed(1):''+v;
function hitPart(x,y){if(!G||!cam)return null;const u=(x-cam.x)/cam.k,v=(y-cam.y)/cam.k,D=q=>{const bx=q[2]-q[0],by=q[3]-q[1],ax=u-q[0],ay=v-q[1],h=clamp((ax*bx+ay*by)/Math.max(1e-9,bx*bx+by*by),0,1);return Math.hypot(ax-bx*h,ay-by*h)-lerp(q[4],q[5],h)};for(const q of G.O.slice().reverse())if(D(q)<.004)return q[6];let b=null,m=.02;for(const q of G.B){const d=D(q);if(d<m){m=d;b=q[6]}}return b&&b[0]!=='_'?b:null}
function draw(){const g=S.ctx,d=S.dpr;g.setTransform(d,0,0,d,0,0);g.clearRect(0,0,S.w,S.h);$('#gl').hidden=view!=='jia';if(view!=='jia')return stairs(g);
  if(from){const t=clamp((performance.now()-t0)/750,0,1),e=t*t*(3-2*t);now={};for(const k of KEY){const a=from[k]||0,b=to[k]||0;now[k]=lerp(a,b,e)}if(t>=1){now={...to};from=null}else requestAnimationFrame(()=>S.draw())}
  G=build(now);cam=camera(G);const v=L[cur].v;
  if(gl){const c=gl.canvas,w=Math.round(S.w*d),h=Math.round(S.h*d);if(c.width!==w||c.height!==h){c.width=w;c.height=h}gl.viewport(0,0,w,h);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.uniform2f(loc.o,cam.x*d,h-cam.y*d);gl.uniform1f(loc.s,cam.k*d);
    const pack=(Q,n)=>{const a=new Float32Array(n*4),r=new Float32Array(n*4),k=new Float32Array(n*3);for(let i=0;i<n;i++){const q=Q[i];if(!q){a.set([99,99,99,99],i*4);continue}a.set(q.slice(0,4),i*4);const nm=q[6],on=v[nm];const dim=part&&nm!==part;r.set([q[4],q[5],nm[0]==='_'?90:KEY.indexOf(nm)+1+(q[7]>0?40:0),on&&!dim?1:0],i*4);let cc=nm[0]==='_'?SKIN:on?rgb(COLP[nm]):FAL;if(dim)cc=cc.map((x,j)=>lerp(x,FAL[j],.72));k.set(cc,i*3)}return[a,r,k]};
    const[a,r,k]=pack(G.B,NB),[a2,r2,k2]=pack(G.O,NO);gl.uniform4fv(loc.B,a);gl.uniform4fv(loc.BR,r);gl.uniform3fv(loc.BC,k);gl.uniform4fv(loc.O,a2);gl.uniform4fv(loc.OR,r2);gl.uniform3fv(loc.OC,k2);gl.drawArrays(gl.TRIANGLES,0,3)}
  {const e=G.O[0],R=e[4]*cam.k;for(const q of[G.O[0],G.O[1]]){const x=q[0]*cam.k+cam.x,y=q[1]*cam.k+cam.y;g.fillStyle=INK;g.beginPath();g.arc(x,y,Math.max(2,R*.3),0,7);g.fill();if(R>12){g.fillStyle='#f6f7f2';g.beginPath();g.arc(x+R*.1,y-R*.1,R*.09,0,7);g.fill()}}}
  // 引线与标价
  if(!from){const nar=S.w<620,fs=nar?11.5:14,A={},put=(k,q)=>{if(!A[k])A[k]=q};for(const q of G.O)if(q[7]>=0||q[6]!=='yan')put(q[6],q);for(const q of G.B)if(q[6][0]!=='_'){const right=/^(er|shou|f)/.test(q[6]);if(q[7]===(right?1:-1))put(q[6],q)}A.yan=G.O[0];
    const cols=[[],[]];for(const k of KEY){const q=A[k];if(!q||!v[k])continue;const x=(q[0]+q[2])/2*cam.k+cam.x,y=(q[1]+q[3])/2*cam.k+cam.y,rt=/^(er|shou|f|she|xia)/.test(k)?1:0;cols[rt].push({k,x,y,ly:y})}
    cols.forEach((C,rt)=>{C.sort((a,b)=>a.ly+(rt?-.12:.3)*a.x-b.ly-(rt?-.12:.3)*b.x);const gap=nar?27:23,top=nar?96:84,bot=S.h-(nar?10:20);for(let i=0;i<C.length;i++)C[i].ly=Math.max(C[i].ly,i?C[i-1].ly+gap:top);for(let i=C.length-1;i>=0;i--)C[i].ly=Math.min(C[i].ly,i===C.length-1?bot:C[i+1].ly-gap);
      const lx=rt?S.w-(nar?84:150):(nar?84:150);g.textBaseline='middle';for(const c of C){const on=part===c.k,dim=part&&!on;g.globalAlpha=dim?.4:1;g.strokeStyle=on?ZHU:'rgba(28,33,30,.5)';g.lineWidth=on?1.6:.8;g.beginPath();g.moveTo(c.x,c.y);g.lineTo(rt?lx-14:lx+14,c.ly);g.lineTo(rt?lx-4:lx+4,c.ly);g.stroke();g.fillStyle=on?ZHU:INK;g.beginPath();g.arc(c.x,c.y,2.2,0,7);g.fill();g.textAlign=rt?'left':'right';
        if(nar){g.font=`500 ${fs}px ${SANS}`;g.fillText(P[c.k],rt?lx:lx,c.ly-6);g.font=`400 ${fs}px ${SANS}`;g.fillStyle='#4a534c';g.fillText(fmt(v[c.k]),lx,c.ly+7)}else{g.font=`500 ${fs}px ${SANS}`;const w=g.measureText(P[c.k]).width;g.fillText(P[c.k],lx,c.ly);g.font=`400 ${fs}px ${SANS}`;g.fillStyle='#4a534c';g.fillText(fmt(v[c.k]),rt?lx+w+7:lx-w-7,c.ly)}g.globalAlpha=1}})}}
// ——— 一拳：二十级台阶 ———
let ST=[];
function stairs(g){const nar=S.w<620,fs=nar?11.5:15.5,ml=nar?8:26,mr=nar?8:28,w0=fs*1.5*4.2,bw=(S.w-ml-mr-w0)/20,X=i=>i?ml+w0+(i-1)*bw:ml,yb=S.h-(nar?42:52),yt=nar?210:238,H=(yb-yt)/20;ST=[];const Yi=i=>yb-i*H;
  g.textAlign='center';g.textBaseline='middle';const GR=[[1,5,'笞','竹板打腿','#c8ab7c'],[6,10,'杖','大竹杖','#e6bd5b'],[11,15,'徒','做苦役','#8caa74'],[16,18,'流','流放','#8d95c4'],[19,20,'死','','#c4574a']];
  g.fillStyle='#e3e5d8';g.fillRect(ml,yb,w0,6);for(const[a,b,z,t,c]of GR){for(let i=a;i<=b;i++){const x=X(i),y=Yi(i);g.fillStyle=c;g.fillRect(x,y,bw,yb+6-y);g.strokeStyle='rgba(28,33,30,.28)';g.lineWidth=.6;for(let k=y+7;k<yb+4;k+=7){g.beginPath();g.moveTo(x+3,k);g.lineTo(x+bw-3,k);g.stroke()}g.strokeStyle='#f3f4ec';g.lineWidth=3;g.strokeRect(x,y,bw,yb+6-y);g.strokeStyle=INK;g.lineWidth=.9;g.strokeRect(x,y,bw,yb+6-y)}
    const x=(X(a)+X(b)+bw)/2;g.fillStyle=INK;g.font=`400 ${nar?19:26}px ${HUI}`;g.fillText(z,x,yb+(nar?25:28))}
  g.fillStyle='#5c655f';g.font=`400 ${nar?11:13}px ${SANS}`;g.fillText('不罚',ml+w0/2,yb+(nar?24:26));
  const by={};SJ.Q.forEach((r,i)=>(by[r[0]]=by[r[0]]||[]).push(i));
  for(const k in by){const x=+k?X(+k)+bw/2:ml+w0/2,y=Yi(+k),n=by[k].length,cw=+k?Math.max(fs*1.2,bw/2):fs*1.5;by[k].forEach((qi,j)=>{const t=SJ.Q[qi][1].replace(/、/g,' '),cx=x+(j-(n-1)/2)*cw,on=q===qi||hq===qi,h=t.length*fs*1.07,y0=y-14;g.strokeStyle=on?ZHU:'rgba(28,33,30,.45)';g.lineWidth=on?2:1;g.beginPath();g.moveTo(cx,y0+1);g.lineTo(cx,y-1);g.stroke();
      ST.push([cx-cw/2,y0-h-4,cx+cw/2,y+2,qi]);if(q===qi){g.fillStyle=ZHU;g.fillRect(cx-fs*.66,y0-h-3,fs*1.32,h+4)}g.fillStyle=q===qi?'#fff':on?ZHU:INK;g.font=`400 ${fs}px ${HUI}`;[...t].forEach((ch,m)=>g.fillText(ch,cx,y0-h+(m+.5)*fs*1.07))})}}
const hitStep=(x,y)=>{const r=ST.find(r=>x>=r[0]&&x<=r[2]&&y>=r[1]&&y<=r[3]);return r?r[4]:-1};
// ——— 右栏 ———
function body(t){tab=t;const B=$('.body'),l=L[cur],v=l.v;
  if(t==='jia'){if(view!=='jia'){const r=SJ.Q[q];B.innerHTML=`<h2>打的是${/奴婢打平民/.test(r[1])?'平民，自己是奴婢':r[1]}</h2><p class="big">${r[0]?`<b>${SJ.D[r[0]-1]}。</b>`:'<b>不罚。</b>'}${r[2]}</p><h3>同一拳</h3><p>空手打一拳，没有出血。唐律先不问你为什么打、打得多重，先问你打的是谁。</p><p>台阶是唐律的二十等刑。打路人在第四级；打父母在最顶上。打儿子不上台阶。</p><p>这套办法叫“准五服以制罪”：替谁穿多重的孝，就照多重的关系判刑。越往上打，罚得越重；越往下打，罚得越轻。用到1911年才停。</p><h3>各种关系</h3><ul class="list">${SJ.Q.map((r,i)=>`<li class="${i===q?'now':''}"><button data-q="${i}"><b>${r[1]}</b><s>${r[0]?SJ.D[r[0]-1]:'不罚'}</s></button></li>`).join('')}</ul>`;$$('[data-q]').forEach(b=>b.onclick=()=>{q=+b.dataset.q;S.draw();body('jia')});return}
    if(part){const R=L.filter(l=>l.v[part]),fr=l=>l.life?l.v[part]/l.life:null,F=R.filter(l=>l.life);B.innerHTML=`<p><button class="btn" id="bk">← 整个人</button></p><h2>${P[part]}</h2>${F.length?`<h3>值几条命</h3><div class="bars">${F.map(l=>`<span>${l.n}</span><i style="width:${Math.min(100,fr(l)/Math.max(1,...F.map(fr))*100)}%;background:${COLP[part]==='#f3efd9'?'#c8ab7c':COLP[part]}"></i><s>${fr(l)>=.995?+(fr(l).toFixed(1))+' 条':(fr(l)*100).toFixed(fr(l)<.1?1:0)+'%'}</s>`).join('')}</div><p class="q">拿同一部法律里杀死一个普通自由人的价钱来比。没有人命价的不列。</p>`:''}<h3>标的价</h3><ul class="list">${R.map(l=>`<li class="${l===L[cur]?'now':''}"><button data-l="${L.indexOf(l)}"><b>${l.n}</b><em>${yr(l.y)}</em><s>${fmt(l.v[part])} ${l.u}</s></button></li>`).join('')}</ul>`;$('#bk').onclick=()=>{part=null;hash();S.draw();body('jia')}}
    else{const K=KEY.filter(k=>v[k]).sort((a,b)=>v[b]-v[a]),m=v[K[0]];B.innerHTML=`<div class="q">${yr(l.y)}${l.y>2000?'，现行':''}，${l.w}</div><h2>${l.n}</h2><p class="big">${l.x}</p><p>${l.k}</p><h3>价目，单位：${l.u}</h3><div class="bars">${K.map(k=>`<button data-p="${k}" style="text-decoration:underline;text-decoration-color:#b6beb5;text-underline-offset:3px">${P[k]}</button><i style="width:${v[k]/m*100}%;background:${k==='ya'?'#c8ab7c':COLP[k]}"></i><s>${fmt(v[k])}</s>`).join('')}</div>${l.life?`<p>一条人命：${l.life} ${l.u}</p>`:''}<p class="q">${l.s}</p>`}
    $$('[data-p]').forEach(b=>b.onclick=()=>{part=b.dataset.p;hash();S.draw();body('jia');$('.body').scrollTop=0});$$('[data-l]').forEach(b=>b.onclick=()=>setLaw(+b.dataset.l))}
  else B.innerHTML=$('#about').innerHTML}
const tabGo=Tabs(body);
function setLaw(i){if(view!=='jia')setView('jia');if(i===cur&&!from){body(tab);return}from={...now};to=L[i].v;t0=performance.now();cur=i;if(calm){now={...to};from=null}paint();hash();S.draw();body(tab)}
function paint(){$$('#laws button').forEach((b,i)=>b.setAttribute('aria-pressed',view==='jia'&&i===cur));$('.when b').innerHTML=view==='jia'?L[cur].n:'同一拳';$('.when p').textContent=view==='jia'?'哪里画得大，哪里就赔得多':'唐律：打谁，罚多少'}
function setView(v){view=v;setSeg($('#view'),v);paint();hash();S.draw();tabGo('jia')}
$('#laws').innerHTML=L.map((l,i)=>`<button data-i="${i}"><s>${l.y>2000?'今天':yr(l.y)}</s>${l.b}</button>`).join('');$$('#laws button').forEach(b=>b.onclick=()=>setLaw(+b.dataset.i));seg($('#view'),setView);
function hash(){setHash({v:view==='jia'?null:view,l:view==='jia'?L[cur].id:null,p:part})}
{const h=getHash(),i=L.findIndex(l=>l.id===h.l);if(i>=0){cur=i;now={...L[i].v}}if(P[h.p])part=h.p;if(h.v==='quan'){view='quan';setSeg($('#view'),'quan')}paint();tabGo('jia')}
Promise.all([`400 20px ${HUI}`,`400 14px ${SANS}`,`500 14px ${SANS}`].map(f=>document.fonts.load(f,'法律'))).then(()=>S.draw());
addEventListener('keydown',e=>{const d={ArrowRight:1,ArrowLeft:-1}[e.key];if(d&&view==='jia'&&!/INPUT/.test(e.target.tagName))setLaw((cur+d+L.length)%L.length)});
