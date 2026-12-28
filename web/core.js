'use strict';
/* Mashiin – the page. Every picture is a function of the second t: seek(t) draws that moment, nothing runs by itself.
   A scene is a function (sc, r) => update(t). sc = the entry of the plan (its times and texts), r = its layer (W x H). */
const D=window.FILM,PLAN=window.PLAN,W=D.W,H=D.H,T=H>W,DUR=D.dur,WD=D.words,S={},EV=[],M=Math,PI=M.PI;
/* ---------------------------------------------------------------- numbers */
const cl=(x,a=0,b=1)=>x<a?a:x>b?b:x,mix=(a,b,k)=>a+(b-a)*k,sm=x=>(x=cl(x),x*x*(3-2*x)),so=x=>1-(1-cl(x))**3,sq=x=>1-(1-cl(x))**5,sio=x=>(x=cl(x),x<.5?4*x*x*x:1-(-2*x+2)**3/2),bk=x=>{x=cl(x);const c=1.1;return 1+(c+1)*(x-1)**3+c*(x-1)**2};
const P=(t,a,d,e=so)=>e((t-a)/d);                                           // how far a move that begins at a and lasts d has come
const rng=s=>{s=(s*2654435761)>>>0||7;return()=>{s=(s+0x6D2B79F5)|0;let t=M.imul(s^s>>>15,1|s);t=t+M.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
const wob=(t,s=0,f=.1)=>M.sin(t*f*2*PI+s*2.4)*.6+M.sin(t*f*1.73*2*PI+s*5.1)*.4;  // slow breathing, -1..1
const px=v=>(M.round(v*100)/100)+'px';
/* ---------------------------------------------------------------- colour (oklch, so that every hue keeps its brightness) */
const hex=(L,C,h)=>{for(;;){const r=h*PI/180,a=C*M.cos(r),b=C*M.sin(r),l=(L+.3963377774*a+.2158037573*b)**3,m=(L-.1055613458*a-.0638541728*b)**3,s=(L-.0894841775*a-1.291485548*b)**3,q=[4.0767416621*l-3.3077115913*m+.2309699292*s,-1.2684380046*l+2.6097574011*m-.3413193965*s,-.0041960863*l-.7034186147*m+1.707614701*s];
 if(C<.002||q.every(v=>v>-.002&&v<1.002))return '#'+q.map(v=>{v=cl(v);v=v<=.0031308?12.92*v:1.055*v**(1/2.4)-.055;return M.round(v*255).toString(16).padStart(2,'0')}).join('');C*=.96}};
/* the lightness between a and b at which a hue is strongest */
const chromaAt=(L,h)=>{const q=lch(hex(L,.37,h));return q.c},vividL=(h,a=.6,b=.86)=>{let m=-1,L=a;for(let l=a;l<=b+1e-6;l+=.02){const c=chromaAt(l,h);if(c>m+.002){m=c;L=l}}return L};
const lch=c=>{const q=[1,3,5].map(i=>{const v=parseInt(c.slice(i,i+2),16)/255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4}),l=M.cbrt(.4122214708*q[0]+.5363325363*q[1]+.0514459929*q[2]),m=M.cbrt(.2119034982*q[0]+.6806995451*q[1]+.1073969566*q[2]),s=M.cbrt(.0883024619*q[0]+.2817188376*q[1]+.6299787005*q[2]);
 const L=.2104542553*l+.793617785*m-.0040720468*s,a=1.9779984951*l-2.428592205*m+.4505937099*s,b=.0259040371*l+.7827717662*m-.808675766*s;return{L,c:M.hypot(a,b),h:(M.atan2(b,a)*180/PI+360)%360}};
const rgba=(c,a)=>`rgba(${parseInt(c.slice(1,3),16)},${parseInt(c.slice(3,5),16)},${parseInt(c.slice(5,7),16)},${a})`;
const hd=(a,b)=>M.abs((a-b+540)%360-180);
/* the colours of a world: h0,c0 = its own; from the footage it takes the hue that lies nearest to it; colours that were sent win */
function palette(h0,c0,L0=.62,pull=0){let q={h:h0,c:c0,L:L0,h2:(h0+180)%360,c2:c0,own:true};const U=(D.user||[]).map(lch),F=(D.col&&D.col.hues)||[];
 if(U.length){const v=U.map((u,i)=>({...u,i})).filter(u=>u.c>.04).sort((a,b)=>b.c-a.c),a=v[0];if(a){q={h:a.h,c:cl(a.c,.05,.24),L:cl(a.L,.42,.82),h2:(v[1]||a).h,c2:cl((v[1]||a).c,.04,.24),sent:U,a:D.user[a.i]}}else q={...q,c:.012,c2:.012,sent:U}}
 else if(F.length){const s=[...F].sort((a,b)=>hd(a.h,h0)-hd(b.h,h0)),a=s[0],b=s[1]||a;q={h:hd(a.h,h0)<45?(a.h+((h0-a.h+540)%360-180)*pull+360)%360:a.h,c:cl(a.c*1.05,.085,.2),L:L0,h2:b.h,c2:cl(b.c*1.05,.08,.2),film:true}}
 q.at=(L,k=1)=>hex(L,q.c*k,q.h);q.at2=(L,k=1)=>hex(L,q.c2*k,q.h2);const ph=q.h>15&&q.h<80?82:q.h;q.n=(L,c=.012)=>hex(L,M.min(c,q.c),L>.8?ph:q.h);return q}
/* ---------------------------------------------------------------- pieces of the page */
const mk=(tag,p,css='',html='',c='')=>{const e=document.createElement(tag);if(css)e.style.cssText=css;if(c)e.className=c;if(html)e.innerHTML=html;if(p)p.appendChild(e);return e};
const box=(p,x,y,w,h,css='',html='',c='')=>mk('div',p,`left:${px(x)};top:${px(y)};width:${px(w)};height:${px(h)};${css}`,html,c);
const full=(p,css='',html='',c='')=>mk('div',p,'inset:0;'+css,html,c);
const svg=(p,x,y,w,h,vb,html,css='')=>{const e=mk('div',p,`left:${px(x)};top:${px(y)};width:${px(w)};height:${px(h)};${css}`,`<svg viewBox="${vb}" width="100%" height="100%" style="display:block;overflow:visible">${html}</svg>`);return e};
const set=(e,x,y,s=1,o=null,r=0,extra='')=>{e.style.transform=`translate(${px(x)},${px(y)})`+(r?` rotate(${r.toFixed(3)}deg)`:'')+(s!==1?` scale(${s.toFixed(4)})`:'')+extra;if(o!==null){e.style.opacity=o.toFixed(3);e.style.visibility=o<.004?'hidden':'visible'}};
const blur=(e,b,more='')=>{e.style.filter=(b>.25?`blur(${b.toFixed(1)}px)`:'')+more||'none'};
const esc=s=>String(s??'').replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
/* a drawing: "name" of the library (run.py art WORD), "icon:name" (thin line), or an own <svg>…</svg> / <g>…</g> in 100 x 100 */
function art(spec,css=''){spec=String(spec||'');if(!spec)return'';if(spec[0]==='<')return spec.startsWith('<svg')?spec.replace('<svg',`<svg style="display:block;width:100%;height:100%;overflow:visible;${css}"`):`<svg viewBox="0 0 100 100" style="display:block;width:100%;height:100%;overflow:visible;${css}">${spec}</svg>`;
 if(spec.startsWith('icon:'))return icon(spec.slice(5),css);const a=(D.art||{})[spec];if(!a)return icon(spec,css);const id='a'+(art.n=(art.n||0)+1);return `<svg viewBox="0 0 32 32" style="display:block;width:100%;height:100%;overflow:visible;${css}">${a.replace(/id="([^"]+)"/g,`id="${id}$1"`).replace(/url\(#([^)]+)\)/g,`url(#${id}$1)`)}</svg>`}
function icon(n,css='',sw=1.9){const a=(D.icons||{})[n]||(D.icons||{})['point'];return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" style="display:block;width:100%;height:100%;overflow:visible;${css}">${(a||['M12 12h.01']).map(d=>`<path d="${d}"/>`).join('')}</svg>`}
const isIcon=s=>{s=String(s||'');return s.startsWith('icon:')||(s&&s[0]!=='<'&&!(D.art||{})[s])};
/* ---------------------------------------------------------------- when a word is said */
const nz=w=>String(w).toLowerCase().normalize('NFKD').replace(/[^\p{L}\p{N}]/gu,'').replace(/(.)\1+/g,'$1');
const same=(a,b)=>{a=nz(a);b=nz(b);if(!a||!b)return false;if(a===b)return true;if(/^\d+$/.test(a)||/^\d+$/.test(b))return false;const n=M.min(a.length,b.length);let k=0;while(k<n&&a[k]===b[k])k++;return n>=4&&k>=M.max(4,M.max(a.length,b.length)*.64)};
/* a move that must be over before the scene is: at most d seconds from a on */
const fit=(sc,a,d,rest=.45)=>cl(sc.t1-a-rest,.3,d);
const wa=i=>WD.length?WD[cl(i|0,0,WD.length-1)][1]:0,wb=i=>WD.length?WD[cl(i|0,0,WD.length-1)][2]:0;
/* seconds for the words of a text on the picture: each comes when it is said; words that are not said follow their neighbour */
function when(sc,words,from=null,o={}){const n=words.length,a=Array(n).fill(null),t0=from??sc.t0+.15;let j=sc.w0;if(o.free!==true)for(let i=0;i<n;i++){for(let k=j;k<=M.min(sc.w1,j+(o.reach||14));k++)if(same(words[i],WD[k][0])){a[i]=WD[k][1]-.10;j=k+1;break}}
 const step=o.step||.085,hit=a.filter(x=>x!==null).length,quick=()=>a.map((_,i)=>t0+i*step);if(!hit||(n>2&&hit/n<.6))return quick();
 /* the headline over a row of things stands before the things come, also when its words are said at the end */
 if(sc.items&&sc.items.length>1&&sc.title&&words.length===plain(sc.title).split(/\s+/).filter(Boolean).length&&nz(words.join(''))===nz(plain(sc.title).split(/\s+/).join(''))&&M.max(...a.filter(x=>x!==null))>sc.t0+M.max(1.6,sc.d*.45))return quick();let f=a.findIndex(x=>x!==null);for(let i=f-1;i>=0;i--)a[i]=M.max(sc.t0+.05,a[i+1]-step);for(let i=f+1;i<n;i++)if(a[i]===null)a[i]=a[i-1]+step;for(let i=1;i<n;i++)a[i]=M.max(a[i],a[i-1]+.03);
 const last=M.max(sc.t0+.5,sc.t1-(o.rest||.8));if(a[n-1]>last){const f0=a[0],s=M.max(sc.t0+.05,M.min(f0,last-(n-1)*.07)),k=cl((last-s)/M.max(.01,a[n-1]-f0));for(let i=0;i<n;i++)a[i]=s+(a[i]-f0)*k}return a}
/* seconds for a row of things (cards, steps, names) */
function whenItems(sc,L,o={}){const n=L.length;if(!n)return[];const a=L.map(it=>it.w!=null?wa(it.w)-.12:null);let j=sc.w0;L.forEach((it,i)=>{if(a[i]===null&&it.t){const w=String(it.t).replace(/\*/g,'').split(/\s+/).filter(x=>nz(x).length>2);find:for(const x of w)for(let k=j;k<=sc.w1;k++)if(same(x,WD[k][0])){a[i]=WD[k][1]-.12;j=k+1;break find}}else if(a[i]!==null)j=M.max(j,it.w+1)});
 const s=sc.t0+(o.lead??.35),e=M.max(s+.3,sc.t1-(o.rest??1.1));if(a.every(x=>x===null))return a.map((_,i)=>s+(n>1?i*M.min(o.step||.45,(e-s)/n):0));for(let i=0;i<n;i++)if(a[i]===null){let p=i-1,q=i+1;while(q<n&&a[q]===null)q++;const A=p>=0?a[p]:s,B=q<n?a[q]:M.min(e,A+(q-p)*.45);a[i]=p>=0?A+(B-A)/(q-p):s}
 const g=o.gap??.16;a[0]=M.max(a[0],s-.1);for(let i=1;i<n;i++)a[i]=M.max(a[i],a[i-1]+g);if(a[n-1]>e){const k=(e-s)/M.max(.01,a[n-1]-s);for(let i=0;i<n;i++)a[i]=s+(a[i]-s)*cl(k,.05,1)}return a}
/* ---------------------------------------------------------------- lettering. *word* = the second letter (italic), **word** = heavy, | = new line */
const tokens=s=>{let it=0,b=0;return String(s??'').replace(/\s*[|\n]\s*/g,' \n ').split(/ +/).filter(Boolean).map(w=>{if(w==='\n')return{br:1};if(w.startsWith('**')){b=1;w=w.slice(2)}else if(w[0]==='*'){it=1;w=w.slice(1)}const a={w,it,b},m=w.match(/^(.*?)(\*\*?)([.,!?;:…"”)]*)$/);if(m){a.w=m[1]+m[3];if(m[2]==='**')b=0;else it=0}return a}).filter(a=>a.br||a.w)};
const plain=s=>String(s??'').replace(/\*/g,'').replace(/\s*\|\s*/g,' ');
/* a long line becomes two, cut near its middle */
const cutTwo=(s,n)=>{s=String(s);if(s.includes('|')||plain(s).length<=n)return s;const w=s.split(/\s+/);let b=1,e=1e9;for(let i=1;i<w.length;i++){const d=M.abs(w.slice(0,i).join(' ').length-s.length*.46);if(d<e){e=d;b=i}}return w.slice(0,b).join(' ')+'|'+w.slice(b).join(' ')};
/* tx(sc, layer, x, y, width, size, text, {al,nw,css,mh,at,mode,d,out}) -> {el, u(t), w, h, end}. at: 'say' = when it is said, a second, or a list */
function tx(sc,p,x,y,w,size,s,o={}){const e=box(p,x,y,w,0,`height:auto;font-size:${px(size)};line-height:${o.lh||1.07};text-align:${o.al||'left'};${o.nw?'white-space:nowrap;':''}${o.css||''}`,'','tx '+(o.c||'')),K=tokens(s),Q=[];
 for(const k of K){if(k.br){e.appendChild(document.createElement('br'));continue}const q=mk('span',e,'','','w'+(k.it?' it':'')+(k.b?' bo':''));q.textContent=k.w;Q.push(q);e.appendChild(document.createTextNode(' '))}
 let z=size;const over=()=>{let m=0;if(o.nw){const r=document.createRange();r.selectNodeContents(e);m=r.getBoundingClientRect().width/scaleNow()/w}else for(const q of Q)m=M.max(m,q.offsetWidth/w);const h=o.mh?e.offsetHeight/o.mh:0;return M.max(m,h>1?M.sqrt(h):0)};
 for(let i=0;i<9;i++){const k=over();if(k<=1.001)break;z*=M.max(.5,M.min(.985,1/k));e.style.fontSize=px(z)}
 const A=Array.isArray(o.at)?o.at:typeof o.at==='number'?Q.map((_,i)=>o.at+i*(o.step??.07)):when(sc,Q.map(q=>q.textContent),o.from,o),d=o.d||.55,mode=o.mode||'soft',st=Q.map(()=>-1);
 const u=t=>{const oo=o.out?1-P(t,o.out,.4,sm):1;for(let i=0;i<Q.length;i++){const k=cl((t-A[i])/d),v=k*10+oo;if(v===st[i])continue;st[i]=v;const q=Q[i].style;if(k>=1&&oo>=1){q.opacity=1;q.transform='none';q.filter='none';continue}const g=mode==='slow'?sm(k):so(k);
   if(mode==='up'){q.opacity=(cl(k*3)*oo).toFixed(3);q.transform=`translateY(${((1-sq(k))*.95).toFixed(3)}em)`;q.clipPath=k<1?`inset(-30% -20% ${((1-sq(k))*95).toFixed(1)}% -20%)`:'none'}
   else if(mode==='pop'){q.opacity=(cl(k*2.5)*oo).toFixed(3);q.transform=`scale(${mix(.72,1,bk(k)).toFixed(3)})`}
   else if(mode==='on'){q.opacity=((k>0?1:0)*oo).toFixed(3)}
   else{q.opacity=(g*oo).toFixed(3);q.transform=`translateY(${((1-g)*.34).toFixed(3)}em)`;const b=(1-g)*z*.13+(1-oo)*8;q.filter=b>.3?`blur(${b.toFixed(1)}px)`:'none'}}};
 return{el:e,u,q:Q,at:A,size:z,x,y,w,get h(){return e.offsetHeight},end:A.length?A[A.length-1]+d:0}}
const scaleNow=()=>1;
/* a number that counts up to what is said: "40", "2,5", "37×", "1 000", "$250" */
/* a land alone: its main piece with everything that lies close to it. Pieces far away (Alaska, islands overseas) would make it tiny */
function mainland(f){if(!f||f.geometry.type==='Polygon')return f;const P=f.geometry.coordinates.map(q=>{let a=0;const r=q[0],b=[1e9,1e9,-1e9,-1e9];for(let i=0,j=r.length-1;i<r.length;j=i++){a+=(r[j][0]-r[i][0])*(r[j][1]+r[i][1]);b[0]=M.min(b[0],r[i][0]);b[1]=M.min(b[1],r[i][1]);b[2]=M.max(b[2],r[i][0]);b[3]=M.max(b[3],r[i][1])}return{q,a:M.abs(a),b}}).sort((x,y)=>y.a-x.a),C=[...P[0].b],out=[P[0]];let left=P.slice(1),go=1;while(go){go=0;const lim=M.hypot(C[2]-C[0],C[3]-C[1])*.10;left=left.filter(p=>{const b=p.b;if(M.hypot(M.max(0,b[0]-C[2],C[0]-b[2]),M.max(0,b[1]-C[3],C[1]-b[3]))>lim)return true;out.push(p);C[0]=M.min(C[0],b[0]);C[1]=M.min(C[1],b[1]);C[2]=M.max(C[2],b[2]);C[3]=M.max(C[3],b[3]);go=1;return false})}return{type:'Feature',properties:f.properties,geometry:{type:'MultiPolygon',coordinates:out.map(p=>p.q)}}}
/* the land a point lies in. Harbour towns lie on the edge of a simplified map or just outside of it: then the nearest shore counts */
function countryOf(p){let c=GEO.countryAt(p);for(const r of[.1,.25,.5])for(let i=0;i<12&&!c;i++){const a=i/12*2*PI;c=GEO.countryAt([p[0]+r*M.cos(a)/M.cos(p[1]*PI/180),p[1]+r*M.sin(a)])}return c||null}
/* names beside their points: every one takes the nearest place in which it covers no other name, no point, nothing in "no", and does not leave the picture. B = [{x,y,w,h,r}] -> [[x,y],…] of the left upper corners */
function besides(B,o={}){const m=o.in||[30,60,W-30,H-60],put=(o.no||[]).map(q=>[...q]),hit=(a,b)=>M.max(0,M.min(a[2],b[2])-M.max(a[0],b[0]))*M.max(0,M.min(a[3],b[3])-M.max(a[1],b[1]));return B.map((b,i)=>{const g=b.r+8,v=b.h+10,C=[];for(let n=0;n<4;n++){const u=n*v*.82,c=n*4.2;C.push([g,-b.h-g*.35-u,c],[g,g*.35+u,c+.6],[-b.w-g,-b.h-g*.35-u,c+.9],[-b.w-g,g*.35+u,c+1.2],[-b.w/2,-b.h-g-4-u,c+1.4],[-b.w/2,g+4+u,c+1.5]);if(!n)C.push([g+6,-b.h/2,.7],[-b.w-g-6,-b.h/2,1.3])}if(b.over)C.forEach((q,j)=>{q[2]+=q[0]===-b.w/2?-3:1.5});let best=null;for(const[dx,dy,p]of C){const x=cl(b.x+dx,m[0],m[2]-b.w),y=cl(b.y+dy,m[1],m[3]-b.h),q=[x-7,y-5,x+b.w+7,y+b.h+5];let s=p+M.hypot(x-b.x-dx,y-b.y-dy)*.06+(o.cost?o.cost(i,q):0);put.forEach(z=>s+=hit(q,z)*.02);B.forEach((z,j)=>s+=hit(q,[z.x-z.r*.8,z.y-z.r*.8,z.x+z.r*.8,z.y+z.r*.8])*(j===i?.004:.012));B.forEach((z,j)=>{if(z.box&&j!==i)s+=hit(q,z.box)*.004});if(!best||s<best[0])best=[s,x,y,q]}put.push(best[3]);return[best[1],best[2]]})}
/* where the ink of one line begins and ends inside its box: letters have air above them, every typeface another one */
let INK=null;function inkOf(q,s){INK=INK||document.createElement('canvas').getContext('2d');const c=getComputedStyle(q.el);INK.font=`${c.fontStyle} ${c.fontWeight} ${q.size}px ${c.fontFamily}`;const m=INK.measureText(plain(String(s))),b=(q.h+m.fontBoundingBoxAscent-m.fontBoundingBoxDescent)/2;return{top:b-m.actualBoundingBoxAscent,bottom:b+m.actualBoundingBoxDescent,w:m.width}}
function num(sc,p,x,y,w,size,s,o={}){const m=String(s).match(/^(\D*?)(\d[\d\s.,]*\d|\d)(.*)$/);if(!m){const q=tx(sc,p,x,y,w,size,s,{nw:true,...o}),r=document.createRange();r.selectNodeContents(q.el);q.wd=r.getBoundingClientRect().width;return q}const raw=m[2],dec=(raw.match(/[.,](\d{1,2})$/)||[])[1],v=parseFloat(raw.replace(/[\s]/g,'').replace(/[.,](?=\d{3}(\D|$))/g,'').replace(',','.')),sep=(raw.match(/\d([\s.,])\d{3}/)||[])[1]||'';
 const f=n=>{let q=dec?n.toFixed(dec.length):String(M.round(n));if(sep){let[a,b]=q.split('.');a=a.replace(/\B(?=(\d{3})+$)/g,sep);q=b?a+(raw.includes(',')&&sep!==','?',':'.')+b:a}else if(dec&&raw.includes(','))q=q.replace('.',',');return m[1]+q+m[3]};
 const e=box(p,x,y,w,0,`height:auto;font-size:${px(size)};line-height:${o.lh||1};text-align:${o.al||'left'};white-space:nowrap;font-variant-numeric:tabular-nums;${o.css||''}`,'','tx nu '+(o.c||'')),i=mk('span',e,'display:inline-block');i.textContent=f(v);let z=size;for(let k=0;k<6&&i.offsetWidth>w;k++){z*=w/i.offsetWidth*.985;e.style.fontSize=px(z)}
 const a=typeof o.at==='number'?o.at:when(sc,[plain(s)],o.from)[0],d=cl(M.min(o.d||1.1,fit(sc,a,9,.35)),.3,2),v0=o.v0??(v>=1900&&v<=2100&&!dec&&!m[1]&&!m[3]?v-12:0);let last='';
 return{el:e,at:[a],size:z,x,y,w,get h(){return e.offsetHeight},end:a+d,wd:i.offsetWidth,u(t){const k=cl((t-a+.12)/d),q=f(mix(v0,v,1-(1-k)**3.2));if(q!==last){i.textContent=q;last=q}const g=so((t-a+.12)/.5);i.style.opacity=g.toFixed(3);i.style.transform=g<1?`translateY(${((1-g)*.25).toFixed(3)}em)`:'none';const b=(1-g)*size*.08;i.style.filter=b>.3?`blur(${b.toFixed(1)}px)`:'none'}}}
/* ---------------------------------------------------------------- the speaker */
const fps=30,FN=t=>cl(M.round(t*fps)+1,1,D.nf||1),IM=new Map(),PIN=new Set(),pad=n=>String(n).padStart(5,'0');
const src=(n,cut)=>`${D.dir}/${cut?'c':'f'}/${pad(n)}.${cut?'webp':'jpg'}`;
function load(u,pin){if(pin)PIN.add(u);let q=IM.get(u);if(q)return q.ready;const im=new Image();q={im,ok:false};q.ready=new Promise(r=>{im.onload=()=>im.decode().then(()=>{q.ok=true;r()},()=>{q.ok=true;r()});im.onerror=()=>r()});im.src=u;IM.set(u,q);if(IM.size>60)for(const[k]of IM){if(IM.size<=40)break;if(!PIN.has(k)&&k!==u)IM.delete(k)}return q.ready}
const have=u=>{const q=IM.get(u);return q&&q.ok?q.im:null};
const face=t=>{const f=D.face;if(!f)return{x:.5,y:.4,h:.25};const u=cl(t/f.dt,0,f.x.length-1),i=M.min(f.x.length-2,M.floor(u)),k=u-i;return i<0?{x:f.x[0],y:f.y[0],h:f.h}:{x:mix(f.x[i],f.x[i+1],k),y:mix(f.y[i],f.y[i+1],k),h:f.h}};
const OC=document.createElement('canvas'),oc=OC.getContext('2d'),TC=document.createElement('canvas'),tc=TC.getContext('2d',{willReadFrequently:true});OC.width=W;OC.height=H;
/* where the whole film picture lies for a place g = {x,y,w,h,k,ax,ay}: k = height of the face as a share of h, ax, ay = where the face stands in it */
function lay(t,g,mode){const f=face(t),fh=f.h*D.sh;let s=g.k*g.h/fh;if(mode==='fill')s=M.max(s,g.w/D.sw,g.h/D.sh);else if(mode==='ext')s=M.max(s,M.min(g.w/D.sw,g.h/D.sh));const dw=D.sw*s,dh=D.sh*s;let x=g.x+g.ax*g.w-f.x*dw,y=g.y+g.ay*g.h-f.y*dh;
 if(mode==='fill'||(mode==='ext'&&!g.free)){if(dw>=g.w)x=cl(x,g.x+g.w-dw,g.x);if(dh>=g.h)y=cl(y,g.y+g.h-dh,g.y)}else if(mode==='ext'&&dh>=g.h)y=cl(y,g.y+g.h-dh,g.y);if(mode==='cut'&&!g.air){if(y+dh<g.y+g.h)y=g.y+g.h-dh}
 return{x,y,w:dw,h:dh,fx:x+f.x*dw,fy:y+f.y*dh,fh:fh*s,s}}
/* the head on the picture: top of the hair, chin, half width. Things keep away from it */
const head=(t,g,mode)=>{const q=lay(t,g,mode);return{x:q.fx,y:q.fy,h:q.fh,top:q.fy-q.fh*.98,chin:q.fy+q.fh*.58,l:q.fx-q.fh*.62,r:q.fx+q.fh*.62,sh:q.fy+q.fh*1.15}};
/* a film with only a voice: soft light in the colours of the film where the speaker would be */
function dusk(p){if(p.dusk)return;p.dusk=1;const q=P0.n?P0:palette(40,.1);full(p,`background:radial-gradient(${T?'95% 52%':'62% 92%'} at 50% 38%,${q.at(.40,.62)},${q.at(.20,.42)} 46%,${q.at(.085,.22)} 100%)`)}
function me(sc,p,o={}){if(!D.face&&!o.box&&!o.cut&&o.mode!=='cut')dusk(p);const bx=o.box||[W,H],c=mk('canvas',p,(o.box?'':'inset:0;')+(o.css||''),'','me');c.width=bx[0];c.height=bx[1];const q=c.getContext('2d'),mode=o.mode||(o.cut?'cut':'fill'),m={el:c,o,mode,cut:!!o.cut,at:t=>o.fz!=null?o.fz:o.step?M.floor(t*o.step)/o.step:t};let key='';
 const LM=o.as||mode;m.url=t=>src(FN(m.at(t)),m.cut);m.head=(t,g)=>head(m.at(t),g,LM);
 m.u=(t,g)=>{t=m.at(t);const u=src(FN(t),m.cut),im=have(u),k=u+[g.x,g.y,g.w,g.h,g.r,g.k,g.ax,g.ay].map(v=>v&&v.toFixed?v.toFixed(2):v).join();if(k===key||!im)return m;key=k;const L=lay(t,g,LM);q.clearRect(0,0,bx[0],bx[1]);q.save();if(mode!=='cut'||g.clip){q.beginPath();q.roundRect(g.x,g.y,g.w,g.h,g.r||0);q.clip()}q.imageSmoothingQuality='high';
  if(o.pre)o.pre(q,L,g,t);
  const gap=mode==='ext'&&(L.x>g.x+1||L.y>g.y+1||L.x+L.w<g.x+g.w-1||L.y+L.h<g.y+g.h-1);
  if(gap){const tw=96,th=M.max(24,M.round(96*g.h/g.w)),kx=tw/g.w,ky=th/g.h,X0=(L.x-g.x)*kx,Y0=(L.y-g.y)*ky,X1=X0+L.w*kx,Y1=Y0+L.h*ky,sw=D.sw,sh=D.sh;TC.width=tw;TC.height=th;tc.filter='blur(3.5px)';tc.drawImage(im,X0,Y0,X1-X0,Y1-Y0);const ex=sw*.05,ey=sh*.07;
   if(X0>0)tc.drawImage(im,0,0,ex,sh,-9,Y0,X0+14,Y1-Y0);if(X1<tw)tc.drawImage(im,sw-ex,0,ex,sh,X1-5,Y0,tw-X1+14,Y1-Y0);if(Y0>0)tc.drawImage(im,0,0,sw,ey,X0,-9,X1-X0,Y0+14);if(Y1<th)tc.drawImage(im,0,sh-ey*.4,sw*.16,ey*.4,X0-6,Y1-5,X1-X0+12,th-Y1+14);tc.filter='none';q.drawImage(TC,g.x,g.y,g.w,g.h);q.fillStyle=o.dim||'rgba(4,4,6,.30)';q.fillRect(g.x,g.y,g.w,g.h);
   oc.globalCompositeOperation='source-over';oc.clearRect(0,0,W,H);oc.drawImage(im,L.x,L.y,L.w,L.h);oc.globalCompositeOperation='destination-out';const ed=(x0,y0,x1,y1)=>{const G=oc.createLinearGradient(x0,y0,x1,y1);for(let i=0;i<=8;i++)G.addColorStop(i/8,`rgba(0,0,0,${1-sm(i/8)})`);oc.fillStyle=G;oc.fillRect(g.x,g.y,g.w,g.h)};
   const e=M.min(g.w,g.h)*.24;if(L.x>g.x+1)ed(L.x,0,L.x+M.min(e,L.fx-L.fh-L.x),0);if(L.x+L.w<g.x+g.w-1)ed(L.x+L.w,0,L.x+L.w-M.min(e,L.x+L.w-L.fx-L.fh),0);if(L.y>g.y+1)ed(0,L.y,0,L.y+M.min(e*.7,M.max(20,L.fy-L.fh*1.05-L.y)));if(L.y+L.h<g.y+g.h-1)ed(0,L.y+L.h,0,L.y+L.h-M.min(e*1.3,L.y+L.h-L.fy-L.fh*.7));oc.globalCompositeOperation='source-over';q.drawImage(OC,0,0)}
  else if(o.ht)halftone(q,im,L,g,o.ht,u);else q.drawImage(im,L.x,L.y,L.w,L.h);
  if(mode==='cut'&&L.y+L.h<g.y+g.h-2){const b=L.y+L.h,e=M.min(L.h*.2,(b-L.fy-L.fh*.6)*.8);if(e>4){q.globalCompositeOperation='destination-out';const G=q.createLinearGradient(0,b-e,0,b);for(let i=0;i<=6;i++)G.addColorStop(i/6,`rgba(0,0,0,${sm(i/6)})`);q.fillStyle=G;q.fillRect(g.x,b-e,g.w,e+4);q.globalCompositeOperation='source-over'}}
  if(o.post)o.post(q,L,g,t);q.restore();return m};sc.mes.push(m);return m}
/* newspaper dots: ht = {d: size of a dot, ink, paper (or null), k: contrast} */
let HT=null;function dots(d){if(HT&&HT.d===d)return HT.p;const n=24,c=document.createElement('canvas'),s=M.round(d*M.SQRT2*4)/4;c.width=c.height=M.round(s*2);const x=c.getContext('2d'),I=x.createImageData(c.width,c.height),w=c.width;for(let j=0;j<w;j++)for(let i=0;i<w;i++){const v=(M.cos(i/w*2*PI)*M.cos(j/w*2*PI)*.5+.5)*255;I.data.set([v,v,v,255],(j*w+i)*4)}x.putImageData(I,0,0);HT={d,p:c};return c}
function halftone(q,im,L,g,o,u){oc.globalCompositeOperation='source-over';oc.clearRect(0,0,W,H);oc.filter=`grayscale(1) contrast(${o.k||1.25}) brightness(${o.b||1.12})`;oc.drawImage(im,L.x,L.y,L.w,L.h);oc.filter='none';oc.globalCompositeOperation='source-atop';oc.globalAlpha=.46;oc.fillStyle=oc.createPattern(dots(o.d||9),'repeat');oc.fillRect(0,0,W,H);oc.globalAlpha=1;
 q.save();q.filter='contrast(9)';q.drawImage(OC,0,0);q.restore();q.save();q.globalCompositeOperation='source-atop';if(o.ink){q.globalCompositeOperation='lighten';q.fillStyle=o.ink;const t=q.globalCompositeOperation;oc.globalCompositeOperation='source-in';oc.fillStyle=o.ink;oc.fillRect(0,0,W,H);q.drawImage(OC,0,0)}if(o.paper){oc.globalCompositeOperation='source-in';oc.fillStyle=o.paper;oc.fillRect(0,0,W,H);q.globalCompositeOperation='multiply';q.drawImage(OC,0,0)}q.restore();oc.globalCompositeOperation='source-over'}
/* a good quiet moment of the footage for a still */
const still=i=>{const s=D.stills||[];return s.length?s[((i%s.length)+s.length)%s.length]:cl((i*2.7+1)%M.max(1,DUR-1),0,DUR)};
/* ---------------------------------------------------------------- sound: a light touch that belongs to something seen */
const snd=(t,n,o={})=>{if(t>=0&&t<DUR)EV.push([+t.toFixed(3),n,o.db||0,o.x??null,o.rate||1])};
/* ---------------------------------------------------------------- from one scene into the next */
const TR={cut:[0],morph:[0],
 blur:[.62,(k,a,b)=>{const e=sm(k);b.opacity=sm((k-.18)/.6);b.filter=k<.98?`blur(${((1-sm((k-.1)/.8))*22).toFixed(1)}px)`:'none';b.transform=`scale(${mix(1.05,1,so(k)).toFixed(4)})`;if(a){a.filter=`blur(${(e*20).toFixed(1)}px)`;a.transform=`scale(${mix(1,1.045,e).toFixed(4)})`}}],
 fade:[.55,(k,a,b)=>{b.opacity=sm(k);b.transform=`scale(${mix(1.025,1,so(k)).toFixed(4)})`}],
 rise:[.85,(k,a,b)=>{const e=sio(k);b.transform=`translateY(${((1-e)*100).toFixed(3)}%)`;b.borderRadius=px((1-sm((k-.55)/.45))*64)+' '+px((1-sm((k-.55)/.45))*64)+' 0 0';b.boxShadow='0 -30px 80px rgba(0,0,0,.35)';if(a){a.transform=`translateY(${(-e*9).toFixed(3)}%) scale(${mix(1,.95,e).toFixed(4)})`;a.filter=`brightness(${mix(1,.55,e).toFixed(3)})`}}],
 fall:[.85,(k,a,b)=>{const e=sio(k);b.transform=`translateY(${(-(1-e)*100).toFixed(3)}%)`;if(a){a.transform=`translateY(${(e*14).toFixed(3)}%)`;a.filter=`brightness(${mix(1,.55,e).toFixed(3)})`}}],
 push:[.8,(k,a,b)=>{const e=sio(k);b.transform=`translateX(${((1-e)*100).toFixed(3)}%)`;if(a)a.transform=`translateX(${(-e*100).toFixed(3)}%)`}],
 pull:[.8,(k,a,b)=>{const e=sio(k);b.transform=`translateX(${(-(1-e)*100).toFixed(3)}%)`;if(a)a.transform=`translateX(${(e*100).toFixed(3)}%)`}],
 lift:[.8,(k,a,b)=>{const e=sio(k);b.transform=`translateY(${((1-e)*100).toFixed(3)}%)`;if(a)a.transform=`translateY(${(-e*100).toFixed(3)}%)`}],
 into:[.75,(k,a,b)=>{const e=sio(k);if(a){a.transform=`scale(${mix(1,1.9,e*e).toFixed(4)})`;a.opacity=1-sm((k-.35)/.5);a.zIndex=999}b.transform=`scale(${mix(.84,1,so(k)).toFixed(4)})`;b.opacity=1}],
 iris:[.8,(k,a,b)=>{b.clipPath=`circle(${(sio(k)*76).toFixed(2)}% at 50% 46%)`}],
 slit:[.85,(k,a,b)=>{const e=sio(k),v=sm((k-.45)/.55);b.clipPath=T?`inset(${((1-e)*50).toFixed(2)}% ${((1-v)*9).toFixed(2)}% round ${px((1-v)*60)})`:`inset(${((1-v)*9).toFixed(2)}% ${((1-e)*50).toFixed(2)}% round ${px((1-v)*60)})`;if(a)a.filter=`blur(${(e*14).toFixed(1)}px) brightness(${mix(1,.6,e).toFixed(2)})`}]};
/* ---------------------------------------------------------------- the film */
let SC=[],STAGE;
const world=()=>`${D.machine}${D.wide?'w':''}${PLAN.world||'A'}`;
async function build(){STAGE=document.getElementById('stage');STAGE.style.width=px(W);STAGE.style.height=px(H);document.body.style.width=px(W);document.body.style.height=px(H);await Promise.all([...document.fonts].map(f=>f.load().catch(()=>0)));
 const wd=S[world()];if(!wd)throw Error('there is no world '+world());window.P0=wd.skin?wd.skin():{};if(!D.face&&typeof bare==='function'){wd.talk=bare;wd.talk.in='blur'}
 const L=(PLAN.scenes||[]).map((s,i)=>({...s,i}));if(!L.length)throw Error('the plan has no scenes');
 L.forEach((s,i)=>{s.w0=i===0?0:s.w??0;s.t0=i===0?0:s.at??M.max(0,wa(s.w0)-.12)});L.sort((a,b)=>a.t0-b.t0);
 L.forEach((s,i)=>{s.i=i;s.N=L.length;s.t1=i+1<L.length?L[i+1].t0:DUR;s.w1=i+1<L.length?M.max(s.w0,L[i+1].w0-1):WD.length-1;s.prev=L[i-1];s.next=L[i+1];s.r=rng(D.seed+i*977+(PLAN.again||0)*31);s.v=M.floor(s.r()*1000);s.mes=[];s.d=s.t1-s.t0;
  const f=wd[s.do];if(!f)throw Error(`scene ${i+1}: there is no "${s.do}" in this look. There are: ${Object.keys(wd).filter(k=>k!=='skin'&&k!=='tr').join(', ')}`);
  let k=s.in||(i===0?'cut':(f.in&&(typeof f.in==='function'?f.in(s):f.in))||(wd.tr?wd.tr[(D.seed+i*3)%wd.tr.length]:'blur'));if(!TR[k])k='blur';s.tr=k;s.td=TR[k][0]?M.min(TR[k][0],(s.prev?s.prev.d*.45:9),s.d*.5):0;
  if(wd.base){s.tr='morph';s.td=0;if(['side','screen','row','list','count','pair'].includes(s.do)){const v=s.side||(build.n===undefined?(D.seed+(PLAN.again||0))%2?'right':'left':build.n==='left'?'right':'left');if(s.prev&&s.prev.pose&&!s.side&&s.prev.sd&&(D.seed+i)%3)window.SIDE[i]=s.prev.sd;else window.SIDE[i]=v;build.n=s.sd=window.SIDE[i]}}
  s.root=mk('div',STAGE,`z-index:${i+1}`,'','sc');try{s.u=f(s,s.root)||(()=>{})}catch(e){throw Error(`scene ${i+1} (${s.do}): ${e.message}\n${(e.stack||'').split('\n').slice(1,3).join('\n')}`)}});
 SC=L;if(wd.base)window.BASE=wd.base(mk('div',STAGE,'z-index:0;inset:0'),L);if(wd.over)window.OVER=wd.over(mk('div',STAGE,'z-index:5000;inset:0;pointer-events:none'));
 L.forEach(s=>{if(s.i&&TR[s.tr][0]&&!['blur','fade'].includes(s.tr))snd(s.t0-s.td*.1,'air',{db:-4,rate:s.td})});return{scenes:L.map(s=>[s.do,+s.t0.toFixed(2),+s.t1.toFixed(2),s.tr]),sounds:EV}}
/* which scenes stand on the picture at t: [scene, how far its entrance is (1 = there)] */
function on(t){const o=[];for(const s of SC){const a=s.t0-s.td*.6-(s.lead||0);if(t<a||(s.next&&t>=s.next.t0+(s.next.tr==='morph'&&(s.geo||s.hold)?s.hold||1.05:s.next.td*.4)))continue;o.push([s,s.td?cl((t-a)/s.td):1])}return o.length?o:[[SC[SC.length-1],1]]}
async function draw(t){const L=on(t),w=[];for(const[s]of L)for(const m of s.mes)if(!m.off||!m.off(t))w.push(load(m.url(t),m.o.fz!=null));await Promise.all(w);
 for(const s of SC){const v=L.some(q=>q[0]===s);if((s.root.style.display!=='none')!==v)s.root.style.display=v?'block':'none'}
 for(const[s,k]of L){const y=s.root.style;y.transform='none';y.opacity=1;y.filter='none';y.clipPath='none';y.borderRadius='0';y.boxShadow='none';y.zIndex=s.i+1}
 for(const[s,k]of L){if(k<1){const p=L.find(q=>q[0]===s.prev);TR[s.tr][1](k,p?p[0].root.style:null,s.root.style)}s.u(t)}
 if(window.BASE)window.BASE(t);if(window.OVER)window.OVER(t);return L.length}
/* the frames of the footage this film needs, so that only those are taken out and cut */
function needs(){const f=[],c=[],z=[],y=[];for(const s of SC)for(const m of s.mes){if(m.clip)continue;const a=M.max(0,s.t0-s.td-.1-(s.lead||0)),b=M.min(DUR,(s.next?s.next.t0+M.max(s.next.td*.5,s.hold||0):DUR)+.1);if(m.o.fz!=null)(m.cut?y:z).push(m.o.fz);else(m.cut?c:f).push([a,b])}return{f,c,z,y}}
/* what does not fit: letters outside the picture, letters on letters, letters on the face */
function audit(){const o=[],m=T?[40,70,40,150]:[56,40,56,40];for(const[s]of on(NOW)){const L=[...s.root.querySelectorAll('.tx')].filter(e=>{let q=e,op=1;while(q&&q!==s.root){const c=getComputedStyle(q);if(c.visibility==='hidden'||c.display==='none')return false;op*=+c.opacity;q=q.parentElement}const ch=[...e.querySelectorAll('span')].filter(q=>q.style.opacity!=='');if(ch.length&&ch.every(q=>+q.style.opacity<.5))return false;return op>.5&&e.textContent.trim()&&!e.closest('[data-free]')}).map(e=>{const r=document.createRange();r.selectNodeContents(e);let b=r.getBoundingClientRect();const er=e.getBoundingClientRect();if(er.height>8&&b.height>er.height*1.08&&b.width>=b.height*.5&&er.width>er.height*.5){const t_=M.max(b.top,er.top),u_=M.min(b.bottom,er.bottom);if(u_-t_>8)b={left:b.left,right:b.right,top:t_,bottom:u_,width:b.width,height:u_-t_}}const c=b.height*(e.classList.contains('nu')?.16:.11);if(b.height>b.width*1.2&&e.offsetWidth>e.offsetHeight*1.2){const v=b.width*.2;return[e,{left:b.left+v,right:b.right-v,top:b.top,bottom:b.bottom,width:b.width-2*v,height:b.height}]}return[e,{left:b.left,right:b.right,top:b.top+c,bottom:b.bottom-c,width:b.width,height:b.height-2*c}]}).filter(q=>q[1].width>4);
  for(const[e,b]of L){if(b.left<m[0]-10||b.right>W-m[2]+10||b.top<m[1]-30||b.bottom>H-m[3]*.4)o.push([s.i+1,s.do,'OUT',e.textContent.trim().slice(0,40),[b.left,b.top,b.right,b.bottom].map(M.round)])}
  for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const a=L[i][1],b=L[j][1];if(L[i][0].contains(L[j][0])||L[j][0].contains(L[i][0])||(L[i][0].parentElement===L[j][0].parentElement&&s.do==='talk'))continue;const w=M.min(a.right,b.right)-M.max(a.left,b.left),h=M.min(a.bottom,b.bottom)-M.max(a.top,b.top);if(w>8&&h>M.min(a.height*.6,b.height*.6)*.75)o.push([s.i+1,s.do,'ON EACH OTHER',L[i][0].textContent.trim().slice(0,28)+' | '+L[j][0].textContent.trim().slice(0,28)])}
  if(s.face){const f=s.face(NOW);if(f)for(const[e,b]of L){if(e.closest('[data-back]'))continue;const w=M.min(b.right,f.x+f.h*.42)-M.max(b.left,f.x-f.h*.42),h=M.min(b.bottom,f.y+f.h*.5)-M.max(b.top,f.y-f.h*.5);if(w>10&&h>10)o.push([s.i+1,s.do,'ON THE FACE',e.textContent.trim().slice(0,40)])}}}return o}
let NOW=0;window.seek=async t=>{NOW=t;return draw(t)};
