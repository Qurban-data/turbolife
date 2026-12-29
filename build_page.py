"""Writes the three dashboard pages. The numbers live in data.js (see src/export.py)."""
import sys; sys.path.insert(0, 'site'); from head import page
MARK = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><circle cx="16" cy="16" r="15" fill="#1d2b33"/><g fill="#e6edf0">' + ''.join(f'<path transform="rotate({k*45} 16 16)" d="M16 13.5C14 9 14.5 5.500 17.500 3.500c1.500 3.500 1 7-.5 10z"/>' for k in range(8)) + '</g><circle cx="16" cy="16" r="3.400" fill="#c2622d"/></svg>'
P = dict(name='TurboLife', url='https://qurban-data.github.io/turbolife/', mark=MARK,
    desc='Deep learning forecast of jet engine life with a tested range, on NASA simulated data.',
    tokens='--bg:#e4ecef;--rail:#d5e0e4;--card:#fbfcfb;--ink:#1d2b33;--mid:#566770;--line:#dde5e8;--a:#0b76a0;--b:#c2622d',
    foot='Data: C-MAPSS turbofan simulation, NASA Ames (Saxena and Goebel, 2008). Simulated engines, not airline records. Life above 125 cycles counts as 125. Gurban Rajabov, 2026.',
    tabs=[('index.html', 'Live engine', 'Live engine forecast', 'og-1.png'), ('accuracy.html', 'Accuracy', 'Accuracy on 707 engines', 'og-2.png'), ('repair.html', 'Repair planner', 'Repair planner', 'og-3.png')])

# ---------------------------------------------------------------- page 1
def stage(x, top, w, part, n=1, gap=5, kind='r'):
    """Blade rows above and below the shaft. The stripes move, so the rotor looks like it turns."""
    o = ''
    for i in range(n):
        h = top[0] + (top[1] - top[0]) * (i / max(1, n - 1)); X = x + i * (w + gap)
        o += f'<g class="{kind}" data-p="{part}"><rect x="{X}" y="{150-h}" width="{w}" height="{2*h}" rx="2"/><rect class="s" x="{X}" y="{150-h}" width="{w}" height="{2*h}" rx="2" fill="url(#bl)"/></g>'
    return o
BLADE = 'M112 126C106 104 100 74 108 44H146C150 74 144 104 138 126z'
FAN = ''.join(f'<g data-p="fan"{t}><path d="{BLADE}"/><path d="{BLADE}" fill="url(#bl)" stroke="none"/><path d="M127 122C122 98 121 72 126 46" fill="none" stroke="#1d2b33" stroke-opacity=".35"/></g>' for t in ('', ' transform="matrix(1 0 0 -1 0 300)"')) + '<rect x="110" y="124" width="32" height="52" rx="3" fill="#1d2b33"/>'
ENGINE = f'''<svg id="eng" viewBox="0 8 756 284" role="img" aria-label="Cutaway of a turbofan engine. Each part is coloured by how far its sensors have drifted.">
<defs><pattern id="bl" width="40" height="11" patternUnits="userSpaceOnUse" patternTransform="skewY(-14)"><rect width="40" height="4" fill="#1d2b33" opacity=".2"/><animateTransform id="spin" attributeName="patternTransform" type="translate" additive="sum" from="0 0" to="0 11" dur=".35s" repeatCount="indefinite"/></pattern></defs>
<g fill="none" stroke="#b9cbd3" stroke-width="2" stroke-linecap="round" stroke-dasharray="26 16"><g class="air"><path d="M4 62H84M4 104H84M4 196H84M4 238H84"/><path d="M178 50H560C620 52 660 62 752 66M178 250H560C620 248 660 238 752 234"/></g></g>
<path d="M92 14C74 14 66 22 66 30s10 11 26 11h330c70 0 120 8 172 22-40-26-100-49-172-49z" fill="#f1f5f6" stroke="#9fb3bc" stroke-width="1.500"/>
<path d="M92 286c-18 0-26-8-26-16s10-11 26-11h330c70 0 120-8 172-22-40 26-100 49-172 49z" fill="#f1f5f6" stroke="#9fb3bc" stroke-width="1.500"/>
<path d="M188 92C230 84 250 90 300 100s70 4 96-6 60-6 90 0 70 8 104 34c-30 8-60 14-90 14H188z M188 208c42 8 62 2 112-8s70-4 96 6 60 6 90 0 70-8 104-34c-30-8-60-14-90-14H188z" fill="#dfe8eb"/>
<rect x="120" y="144" width="470" height="12" rx="6" fill="#9fb3bc"/>
{FAN}
<path d="M112 124C90 126 78 140 76 150c2 10 14 24 36 26z" fill="#1d2b33"/>
<g stroke="#9fb3bc" stroke-width="5" stroke-linecap="round"><path d="M172 44l8 46M172 256l8-46"/></g>
{stage(200, (52, 46), 11, 'lpc', 3)}
{stage(262, (42, 27), 9, 'hpc', 7, 4)}
<g data-p="comb"><path d="M364 96c10-12 52-12 60 0 4 10 4 22 0 30-10 10-50 10-60 0-4-10-4-22 0-30zM364 204c10 12 52 12 60 0 4-10 4-22 0-30-10-10-50-10-60 0-4 10-4 22 0 30z"/></g>
<g fill="#fff4e6"><path class="fl" d="M374 111c10-9 26-9 42 0-16 9-32 9-42 0z"/><path class="fl" d="M374 189c10-9 26-9 42 0-16 9-32 9-42 0z"/></g>
{stage(440, (36, 40), 10, 'hpt', 2)}
{stage(482, (46, 62), 10, 'lpt', 4)}
<path d="M548 126c40 4 76 14 100 24-24 10-60 20-100 24z" fill="#9fb3bc"/>
<g id="lab"></g></svg>'''
CSS1 = '''.live{grid-template-columns:minmax(0,1fr) 316px;grid-template-rows:290px 184px}#eng{width:100%;height:100%;display:block}[data-p]{fill:#a9ccd9;transition:fill .25s;stroke:#1d2b33;stroke-opacity:.25}.air{animation:air 1s linear infinite}@keyframes air{to{stroke-dashoffset:-42}}.fl{animation:fl .5s ease-in-out infinite alternate;transform-origin:400px 150px}@keyframes fl{to{opacity:.55}}.still *{animation-play-state:paused!important}.hero{padding:12px 18px}.hero{flex-direction:row;gap:14px}.side{display:flex;flex-direction:column;justify-content:space-between;padding:4px 0}#pick{display:grid;gap:8px}.side .cap b{float:right;font-weight:500}#play{background:var(--b);color:#fff;min-width:82px}#fc{cursor:ew-resize;touch-action:pan-y}.st{display:inline-block;font-weight:700;border-radius:8px;padding:8px 14px;text-align:center;font-size:16px}.gauge{align-items:center}.ramp{display:block;width:96px;height:10px;border-radius:5px;background:linear-gradient(90deg,#a9ccd9,#ecd6ae,#c2622d);margin:5px 0 3px}@media(max-width:820px){.hero{flex-direction:column}.side{gap:12px}#pick{grid-template-columns:repeat(4,1fr);gap:6px}.hero .fill{min-height:0;aspect-ratio:756/284;flex:none}#pick .pill{padding:9px 4px;font-size:13px}#ga{min-height:230px}.side .cap{width:96px}}'''
B1 = f'''<h1>How many flights does this engine have left?</h1>
<div class="grid live">
<section class="card hero"><div class="side"><div id="pick"></div><span class="cap">Sensor drift<i class="ramp"></i>low<b>high</b></span></div><div class="fill">{ENGINE}</div></section>
<section class="card gauge"><h2>Forecast now</h2><div class="fill" id="ga" style="width:100%"></div><span class="st" id="st" aria-live="polite"></span></section>
<section class="card"><div class="row" style="justify-content:space-between;margin-bottom:4px"><div class="key"><span><i style="background:var(--a)"></i>Forecast and 90% range</span><span><i style="background:#8b989e"></i>What really happened</span></div><button class="pill" id="play" type="button">Play</button></div><div class="fill" id="fc" tabindex="0" role="slider" aria-label="Cycle" aria-valuemin="1"></div></section>
<section class="card"><h2>Sensor drift by part</h2><div class="fill" id="dr"></div></section>
</div>'''
S1 = r'''const PART={fan:['Fan',['Nf','NRf','BPR']],lpc:['Low compressor',['T24']],hpc:['High compressor',['T30','P30','Ps30','Nc','NRc']],comb:['Combustor',['phi']],hpt:['High turbine',['W31','htBleed']],lpt:['Low turbine',['T50','W32']]};
let e=0,c=1,timer=0;
const drift=(p,i)=>{const k=PART[p][1],d=D.tracks[e].drift;return k.reduce((s,n)=>s+Math.abs(d[n][i]),0)/k.length};
const mix=(a,b,t)=>'#'+[1,3,5].map(i=>Math.round(parseInt(a.substr(i,2),16)*(1-t)+parseInt(b.substr(i,2),16)*t).toString(16).padStart(2,'0')).join('');
const heat=v=>{const t=Math.min(v/2.3,1);return t<.5?mix('#a9ccd9','#ecd6ae',t*2):mix('#ecd6ae','#c2622d',t*2-1)};
const arc=(x,y,r,a,b)=>{const p=t=>{const q=(t*270-225)*Math.PI/180;return[x+r*Math.cos(q),y+r*Math.sin(q)].map(r1)};return`M${p(a)}A${r} ${r} 0 ${(b-a)*270>180?1:0} 1 ${p(b)}`};
chart('#ga',(w,h)=>{const t=D.tracks[e],i=c-1,r=Math.min(w/2-20,h/1.8-6),x=w/2,y=r+10,f=v=>Math.min(v/125,1),m=t.mid[i],late=t.lo[i]<=10;
 const q=(f(m)*270-225)*Math.PI/180;
 return`<g fill="none" stroke-linecap="round" stroke-width="17"><path d="${arc(x,y,r,0,1)}" stroke="#e4ecef"/><path d="${arc(x,y,r,f(t.lo[i]),Math.max(f(t.hi[i]),f(t.lo[i])+.004))}" stroke="${late?'#e7b795':'#9cc7d8'}"/></g><circle cx="${x+r*Math.cos(q)}" cy="${y+r*Math.sin(q)}" r="11" fill="${late?B:A}" stroke="#fff" stroke-width="4"/>`
 +`<text x="${x}" y="${y+12}" text-anchor="middle" style="font-size:58px;font-weight:800;letter-spacing:-2px" fill="${INK}" class="v">${Math.round(m)}${m>=122?'+':''}</text>`+T(x,y+36,'cycles left','text-anchor="middle" style="font-size:15px"')+T(x,y+60,`range ${Math.round(t.lo[i])} to ${Math.round(t.hi[i])}`,'text-anchor="middle" class="v" style="font-size:15px"')},'Remaining life gauge');
let X;
chart('#fc',(w,h)=>{const t=D.tracks[e],n=t.mid.length,H=h-22;X=scale(1,n,30,w-8);const Y=scale(0,125,H,8),pt=(a,k)=>a.slice(0,k).map((v,i)=>r1(X(i+1))+','+r1(Y(v)));
 let s='';for(const v of[0,50,100])s+=`<line x1="30" x2="${w-8}" y1="${Y(v)}" y2="${Y(v)}" stroke="${LINE}"/>`+T(24,Y(v)+4,v,'text-anchor="end"');
 s+=`<rect x="30" y="${Y(10)}" width="${w-38}" height="${Y(0)-Y(10)}" fill="${B}" opacity=".12"/>`;
 for(let k=100;k<n-40;k+=100)s+=T(X(k),h-3,'cycle '+k,'text-anchor="middle"');s+=T(w-8,h-3,'failure at '+n,'text-anchor="end" class="v"');
 return s+`<polygon points="${pt(t.hi,c).concat(pt(t.lo,c).reverse()).join(' ')}" fill="${A}" opacity=".2"/><polyline points="${pt(t.true,n).join(' ')}" fill="none" stroke="#8b989e" stroke-width="2" stroke-dasharray="2 5" stroke-linecap="round"/><polyline points="${pt(t.mid,c).join(' ')}" fill="none" stroke="${A}" stroke-width="3" stroke-linejoin="round"/><line x1="${X(c)}" x2="${X(c)}" y1="4" y2="${H}" stroke="${INK}" stroke-width="1.500"/><circle cx="${X(c)}" cy="${Y(t.mid[c-1])}" r="7" fill="${A}" stroke="#fff" stroke-width="3"/>`},'Forecast over the life of the engine');
chart('#dr',(w,h)=>Object.keys(PART).map((p,i)=>{const v=drift(p,c-1),y=i*h/6,b=112,W=w-b;return T(0,y+h/12+5,PART[p][0])+`<rect x="${b}" y="${y+h/12-5}" width="${W}" height="11" rx="5.500" fill="#e4ecef"/><rect x="${b}" y="${y+h/12-5}" width="${Math.max(11,W*Math.min(v/3.6,1))}" height="11" rx="5.500" fill="${heat(v)}" data-t="${PART[p][0]}: ${v.toFixed(1)} standard deviations\nSensors: ${PART[p][1].join(', ')}"/>`}).join(''),'Sensor drift by engine part');
function show(){const t=D.tracks[e],late=t.lo[c-1]<=10,s=$('#st');s.textContent=late?'Repair now':t.lo[c-1]<=30?'Plan the repair':'Keep flying';s.style.cssText=late?'background:#c2622d;color:#fff':t.lo[c-1]<=30?'background:#f3e0c0;color:#5b3d12':'background:#d3e6ed;color:#0a4c66';
 document.querySelectorAll('[data-p]').forEach(g=>{const p=g.dataset.p,v=drift(p,c-1);g.style.fill=heat(v);g.dataset.t=PART[p][0]+'\nSensors: '+PART[p][1].join(', ')});const f=$('#fc');f.setAttribute('aria-valuemax',t.mid.length);f.setAttribute('aria-valuenow',c);redraw()}
const go=v=>{c=Math.max(1,Math.min(D.tracks[e].mid.length,Math.round(v)));show()},stop=()=>{clearInterval(timer);timer=0;$('#play').textContent='Play'};
const at=ev=>{const b=$('#fc').getBoundingClientRect(),n=D.tracks[e].mid.length;stop();go(1+(ev.clientX-b.left-30)/(b.width-38)*(n-1))};
$('#fc').onpointerdown=ev=>{$('#fc').setPointerCapture(ev.pointerId);at(ev)};$('#fc').onpointermove=ev=>{if(ev.buttons)at(ev)};
$('#fc').onkeydown=ev=>{const k={ArrowRight:5,ArrowLeft:-5}[ev.key];if(k){ev.preventDefault();stop();go(c+k)}};
$('#play').onclick=()=>{if(timer)return stop();if(c>=D.tracks[e].mid.length)c=1;$('#play').textContent='Pause';timer=setInterval(()=>{const n=D.tracks[e].mid.length;if(c>=n)return stop();go(c+Math.max(1,n/200))},45)};
const pickE=i=>{stop();e=i;go(D.tracks[i].mid.length*.86)};pills('#pick',D.tracks.map((t,i)=>'Engine '+'ABCD'[i]),pickE);pickE(0);
if(matchMedia('(prefers-reduced-motion:reduce)').matches)$('#eng').pauseAnimations();'''

# ---------------------------------------------------------------- page 2
CSS2 = '''.acc{grid-template-columns:minmax(0,1.150fr) minmax(0,1fr);grid-template-rows:112px 176px 172px}.acc>:first-child{grid-row:1/4}.k3{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.k3 .card{justify-content:flex-start;gap:7px;padding:18px 16px 10px}@media(max-width:820px){.acc>*{min-height:180px}.acc>:first-child{min-height:380px}.k3{min-height:0!important;gap:8px}.k3 .big{font-size:32px}.k3 .card{padding:12px}}'''
B2 = '''<h1>Tested on 707 engines the model had never seen</h1>
<div class="grid acc">
<section class="card"><h2>Forecast against truth <small>each dot is one engine</small></h2><div class="fill" id="sc"></div><div class="key" style="margin-top:8px"><span><i style="background:var(--a)"></i>Truth inside the range</span><span><i style="background:var(--b)"></i>Outside</span></div></section>
<div class="k3"><div class="card"><p class="big">11.1</p><span class="cap">cycles, typical error</span></div><div class="card"><p class="big">93%</p><span class="cap">inside the 90% range</span></div><div class="card"><p class="big a">2.9</p><span class="cap">error in the last 30 cycles</span></div></div>
<section class="card"><h2>Typical error by test set</h2><div class="fill" id="db"></div><div class="key"><span><i style="background:var(--a)"></i>TurboLife</span><span><i style="background:#8b989e"></i>Gradient boosting</span></div></section>
<section class="card"><h2>The range tightens near failure</h2><div class="fill" id="bd"></div></section>
</div>'''
S2 = r'''chart('#sc',(w,h)=>{const X=scale(0,125,34,w-10),Y=scale(0,125,h-36,8);let s='';for(const v of[0,25,50,75,100,125])s+=`<line x1="34" x2="${w-10}" y1="${Y(v)}" y2="${Y(v)}" stroke="${LINE}"/>`+T(27,Y(v)+4,v,'text-anchor="end"')+T(X(v),h-18,v,'text-anchor="middle"');
 s+=`<path d="M${X(0)} ${Y(0)}L${X(125)} ${Y(125)}" stroke="${INK}" stroke-width="1.500" stroke-dasharray="2 5" stroke-linecap="round"/>`+T(w-10,h-1,'true cycles left','text-anchor="end"')+T(40,16,'forecast');
 return s+D.scatter.map(([t,m,l,u,k])=>`<circle cx="${r1(X(t))}" cy="${r1(Y(m))}" r="4.500" fill="${l<=t&&t<=u?A:B}" fill-opacity="${l<=t&&t<=u?.42:.85}" data-t="Truth ${t}, forecast ${Math.round(m)}\nRange ${Math.round(l)} to ${Math.round(u)}"/>`).join('')},'Forecast against true cycles left for 707 engines');
chart('#db',(w,h)=>{const X=scale(9,16,62,w-34),g=h/4;return D.test.map((r,i)=>{const y=g*(i+.5);return T(0,y+5,r.subset,'class="v"')+`<line x1="62" x2="${w-10}" y1="${y}" y2="${y}" stroke="${LINE}"/><line x1="${X(r.rmse)}" x2="${X(r.gb_rmse)}" y1="${y}" y2="${y}" stroke="#c9d6db" stroke-width="7"/><circle cx="${X(r.gb_rmse)}" cy="${y}" r="7" fill="#8b989e" data-t="Gradient boosting: ${r.gb_rmse.toFixed(1)}"/><circle cx="${X(r.rmse)}" cy="${y}" r="7" fill="${A}" data-t="TurboLife: ${r.rmse.toFixed(1)}"/>`+T(X(r.rmse)-12,y+5,r.rmse.toFixed(1),'text-anchor="end" class="v"')+T(X(r.gb_rmse)+12,y+5,r.gb_rmse.toFixed(1))}).join('')},'Typical error by test set');
chart('#bd',(w,h)=>{const N=['0 to 30 cycles left','31 to 80','81 to 125'],m=Math.max(...D.bands.map(b=>b.width)),W=w-140-84,g=h/3;return [2,1,0].map((k,i)=>{const b=D.bands[k],y=g*(i+.5),L=b.width/m*W,x=140+(W-L)/2;return T(0,y+5,N[k],'class="v"')+`<rect x="${x}" y="${y-12}" width="${L}" height="24" rx="12" fill="${k?'#9cc7d8':A}" data-t="Average range ${Math.round(b.width)} cycles\nTypical error ${b.rmse.toFixed(1)}\n${Math.round(b.coverage*100)}% of truths inside"/>`+T(w,y+5,Math.round(b.width)+' cycles','text-anchor="end"')}).join('')},'Average width of the range');'''

# ---------------------------------------------------------------- page 3
CSS3 = '''.rep{grid-template-columns:minmax(0,1fr) 392px;grid-template-rows:auto 1fr;height:488px}.rep>:first-child{grid-row:1/3}.nums{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:12px 0 4px}.nums .big{font-size:40px}.lim{display:flex;justify-content:space-between;margin-top:14px;font-weight:600}@media(max-width:820px){.rep>:first-child{min-height:420px}.rep>:last-child{min-height:220px}}'''
B3 = '''<h1>When should each engine be repaired?</h1>
<div class="grid rep">
<section class="card"><h2>71 engines, flown until the rule says stop <small>a repair needs 10 cycles of notice</small></h2><div class="fill" id="fl"></div><div class="key" style="margin-top:10px"><span><i style="background:var(--a)"></i>Repaired in time, height is life used</span><span><i style="background:var(--b)"></i>Too late</span></div></section>
<section class="card"><h2>Repair when</h2><div class="row" id="sig"></div><label class="lim" for="lim"><span>falls to</span><span id="lv"></span></label><input type="range" id="lim" min="4" max="40"><div class="nums" aria-live="polite"><div><p class="big b" id="n1"></p><span class="cap">too late</span></div><div><p class="big a" id="n2"></p><span class="cap">life used</span></div><div><p class="big" id="n3"></p><span class="cap">cycles unused</span></div></div></section>
<section class="card"><h2>Late repairs at every limit</h2><div class="key"><span><i style="background:var(--b)"></i>Forecast</span><span><i style="background:var(--a)"></i>Lower bound</span></div><div class="fill" id="cv"></div></section>
</div>'''
S3 = r'''let sig='median',L=10;const at=l=>D.limits.indexOf(l),late=(s,l)=>D.fleet.filter(f=>f[s][at(l)]<10).length;
D.fleet.sort((a,b)=>a.median[at(10)]-b.median[at(10)]);
chart('#fl',(w,h)=>{const n=D.fleet.length,k=w>560?12:9,R=Math.ceil(n/k),g=7,cw=(w-g*(k-1))/k,ch=(h-g*(R-1))/R;
 return D.fleet.map((f,i)=>{const x=(i%k)*(cw+g),y=Math.floor(i/k)*(ch+g),left=f[sig][at(L)],bad=left<10,u=1-Math.max(left,0)/f.life,t=`Engine ${f.id}, life ${f.life}\n${bad?(left<1?'Failed before the repair':'Only '+left+' cycles of notice'):'Repaired '+left+' cycles before failure'}`;
 const cx=x+cw/2,cy=y+ch/2;return`<g data-t="${t}"><rect x="${x}" y="${y}" width="${cw}" height="${ch}" rx="7" fill="${bad?B:'#d9e6eb'}"/>`+(bad?`<path d="M${cx-7} ${cy-7}l14 14m0-14l-14 14" stroke="#fff" stroke-width="3.500" stroke-linecap="round"/>`:`<clipPath id="k${i}"><rect x="${x}" y="${y}" width="${cw}" height="${ch}" rx="7"/></clipPath><rect clip-path="url(#k${i})" x="${x}" y="${y+ch*(1-u)}" width="${cw}" height="${ch*u}" fill="${A}"/><path d="M${cx-7} ${cy}l5 6 9-11" stroke="#fff" stroke-width="3.500" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`)+'</g>'}).join('')},'71 engines coloured by whether the repair was in time');
chart('#cv',(w,h)=>{const X=scale(4,40,26,w-8),Y=scale(0,71,h-22,8);let s='';for(const v of[0,35,70])s+=`<line x1="26" x2="${w-8}" y1="${Y(v)}" y2="${Y(v)}" stroke="${LINE}"/>`+T(20,Y(v)+4,v,'text-anchor="end"');for(const v of[10,20,30,40])s+=T(X(v),h-3,v,'text-anchor="middle"');
 for(const[k,c]of[['median',B],['lower',A]])s+=`<polyline fill="none" stroke="${c}" stroke-width="${k===sig?3.500:2}" opacity="${k===sig?1:.45}" stroke-linejoin="round" points="${D.limits.map(l=>r1(X(l))+','+r1(Y(late(k,l)))).join(' ')}"/>`;
 return s+`<line x1="${X(L)}" x2="${X(L)}" y1="4" y2="${h-22}" stroke="${INK}"/><circle cx="${X(L)}" cy="${Y(late(sig,L))}" r="7" fill="${sig==='median'?B:A}" stroke="#fff" stroke-width="3"/>`},'Late repairs for every limit and both signals');
function show(){const ok=D.fleet.filter(f=>f[sig][at(L)]>=10),av=f=>ok.length?ok.reduce((s,x)=>s+f(x),0)/ok.length:0;$('#lv').textContent=L+' cycles';$('#n1').textContent=71-ok.length;$('#n2').textContent=Math.round(av(f=>1-f[sig][at(L)]/f.life)*100)+'%';$('#n3').textContent=Math.round(av(f=>f[sig][at(L)]));redraw()}
$('#lim').value=L;$('#lim').oninput=ev=>{L=+ev.target.value;show()};pills('#sig',['The forecast','Its lower bound'],i=>{sig=i?'lower':'median';show()});show();'''
for i, (c, b, s) in enumerate(((CSS1, B1, S1), (CSS2, B2, S2), (CSS3, B3, S3))):
    open(P['tabs'][i][0], 'w').write(page({**P, 'css': c}, i, b, s))
# Same first page under its own address, so link previews are not served from an old cache.
open('live.html', 'w').write(open('index.html').read().replace(f'content="{P["url"]}"', f'content="{P["url"]}live.html"', 1))
