#!/usr/bin/env python3
"""Digital GreenWall (Scenario 1) - gamified eco-companion prototype.
Run:  python app.py   ->  http://localhost:8000   (stdlib only; browser needs internet for Three.js/fonts CDN)
"""
import json, random
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

CHALLENGES = [
 dict(id=1, t="Water a plant", d="Give one plant a drink and snap it.", lvl="easy", pts=10, icon="💧"),
 dict(id=2, t="Spot a bird", d="Find any bird. Photo or sketch counts.", lvl="easy", pts=10, icon="🐦"),
 dict(id=3, t="No plastic for a day", d="Skip single-use plastic until bedtime.", lvl="medium", pts=25, icon="🚯"),
 dict(id=4, t="Recycled bottle planter", d="Turn a bottle into a planter.", lvl="medium", pts=30, icon="♻️"),
 dict(id=5, t="Walk or cycle to class", d="Leave the ride at home today.", lvl="hard", pts=45, icon="🚲"),
 dict(id=6, t="Compost a week of scraps", d="Start a bin and log it for 7 days.", lvl="hard", pts=60, icon="🪱"),
]
FACTS = ["A single tree can absorb about 22 kg of CO2 a year.",
 "Looking at green spaces for 5 minutes can lower stress.",
 "Composting keeps food waste out of landfill methane.",
 "Urban birds sing higher to be heard over traffic noise."]
TEAMS = [dict(name="Moss Ninjas", pts=840), dict(name="Canopy Crew", pts=790),
         dict(name="Your team: Root Squad", pts=720, you=True), dict(name="Pond Pioneers", pts=655)]
STATE = dict(points=0, done=[], streak=1)

class H(BaseHTTPRequestHandler):
    def _send(self, body, ctype="application/json"):
        b = body.encode(); self.send_response(200)
        self.send_header("Content-Type", ctype + "; charset=utf-8"); self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path == "/api/data":
            self._send(json.dumps(dict(challenges=CHALLENGES, teams=TEAMS, state=STATE, fact=random.choice(FACTS))))
        elif self.path == "/": self._send(PAGE, "text/html")
        else: self.send_error(404)
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0) or 0)
        try: cid = json.loads(self.rfile.read(n) or b"{}").get("id")
        except ValueError: cid = None
        c = next((c for c in CHALLENGES if c["id"] == cid), None)
        if self.path == "/api/complete" and c and cid not in STATE["done"]:
            STATE["done"].append(cid); STATE["points"] += c["pts"]
        self._send(json.dumps(STATE))
    def log_message(self, *a): pass

PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Digital GreenWall</title>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400;600;800&family=Fraunces:ital,wght@1,600&display=swap" rel="stylesheet">
<style>
:root{--bg:#06130c;--pane:rgba(14,38,26,.55);--line:rgba(183,224,122,.22);--lichen:#b7e07a;--sky:#7fd1e0;--clay:#c58b5a;--bloom:#ff8fb1;--ink:#eaf6e4;--mute:#9fbfa8}
@media(prefers-color-scheme:light){:root{--bg:#06130c}}
*{box-sizing:border-box;margin:0}html{scroll-behavior:smooth}
body{background:var(--bg);color:var(--ink);font:16px/1.55 'Bricolage Grotesque',system-ui,sans-serif;overflow-x:hidden}
#gl{position:fixed;inset:0;z-index:0}
main{position:relative;z-index:1}
nav{position:fixed;top:0;left:0;right:0;z-index:5;display:flex;gap:6px;align-items:center;padding:12px 4vw;backdrop-filter:blur(14px);background:rgba(6,19,12,.55);border-bottom:1px solid var(--line);overflow-x:auto}
nav b{font-family:Fraunces,serif;font-style:italic;font-size:20px;margin-right:auto;color:var(--lichen);white-space:nowrap}
nav a{color:var(--ink);text-decoration:none;padding:6px 12px;border-radius:99px;font-size:14px;white-space:nowrap;transition:.3s}
nav a:hover,nav a:focus-visible{background:var(--lichen);color:#06130c;outline:none}
section{min-height:100vh;padding:110px 6vw 60px;display:flex;flex-direction:column;justify-content:center}
h1{font-size:clamp(44px,9vw,128px);line-height:.92;font-weight:800;letter-spacing:-.04em;max-width:11ch}
h1 span{display:inline-block;background:linear-gradient(100deg,var(--lichen),var(--sky),var(--bloom),var(--lichen));background-size:300%;-webkit-background-clip:text;color:transparent;animation:flow 6s linear infinite}
@keyframes flow{to{background-position:300%}}
h2{font-size:clamp(30px,5vw,60px);letter-spacing:-.03em;margin-bottom:22px}
.lead{max-width:46ch;color:var(--mute);margin:20px 0 28px;font-size:18px}
.btn{cursor:pointer;border:0;border-radius:99px;padding:13px 26px;font:600 16px inherit;font-family:inherit;background:var(--lichen);color:#06130c;box-shadow:0 0 0 0 rgba(183,224,122,.6);animation:pulse 2.4s infinite;transition:transform .25s}
.btn:hover{transform:translateY(-3px) scale(1.04)}.btn.ghost{background:transparent;color:var(--ink);border:1px solid var(--line);animation:none}
@keyframes pulse{70%{box-shadow:0 0 0 18px rgba(183,224,122,0)}}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:18px}
.card{background:var(--pane);border:1px solid var(--line);border-radius:22px;padding:22px;backdrop-filter:blur(16px);transform-style:preserve-3d;transition:transform .15s,border-color .3s;position:relative;overflow:hidden}
.card:hover{border-color:var(--lichen)}
.card.done{opacity:.55}
.lvl{font-size:12px;padding:2px 10px;border-radius:99px;border:1px solid currentColor}
.easy{color:var(--lichen)}.medium{color:var(--sky)}.hard{color:var(--bloom)}
.ico{font-size:38px;display:block;animation:bob 3s ease-in-out infinite}
@keyframes bob{50%{transform:translateY(-8px) rotate(6deg)}}
.row{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-top:14px}
.stat{font-size:clamp(36px,6vw,72px);font-weight:800;color:var(--lichen);line-height:1}
.bar{height:14px;border-radius:9px;background:rgba(255,255,255,.08);overflow:hidden;margin-top:10px}
.bar i{display:block;height:100%;width:0;border-radius:9px;background:linear-gradient(90deg,var(--sky),var(--lichen),var(--bloom));transition:width 1.4s cubic-bezier(.2,.9,.2,1)}
.badges{display:flex;gap:12px;flex-wrap:wrap}
.badge{width:78px;height:78px;border-radius:50%;display:grid;place-items:center;font-size:32px;border:2px dashed var(--line);filter:grayscale(1);opacity:.5;transition:.6s}
.badge.on{filter:none;opacity:1;border:2px solid var(--lichen);box-shadow:0 0 28px rgba(183,224,122,.5);animation:bob 3s infinite}
.lb li{list-style:none;display:grid;grid-template-columns:34px 1fr 60px;gap:10px;align-items:center;padding:12px 0;border-bottom:1px solid var(--line)}
.lb .you{color:var(--lichen);font-weight:600}
#arbox{border:1px solid var(--line);border-radius:26px;min-height:340px;background:linear-gradient(180deg,rgba(127,209,224,.08),rgba(197,139,90,.25));display:flex;align-items:flex-end;justify-content:center;position:relative;overflow:hidden;padding:20px}
#arbox p{position:absolute;top:16px;left:20px;color:var(--mute);font-size:14px}
.desk{position:absolute;bottom:0;left:0;right:0;height:60px;background:linear-gradient(var(--clay),#6b4528)}
.sprout{position:relative;bottom:40px;font-size:20px;transition:font-size 1.2s cubic-bezier(.3,1.6,.5,1);filter:drop-shadow(0 0 14px #b7e07a)}
#toast{position:fixed;right:20px;bottom:20px;z-index:9;display:grid;gap:10px}
.t{background:var(--lichen);color:#06130c;padding:12px 18px;border-radius:16px;font-weight:600;animation:in .5s cubic-bezier(.2,1.5,.4,1),out .5s 3.5s forwards}
@keyframes in{from{transform:translateX(120%) scale(.7)}}@keyframes out{to{opacity:0;transform:translateY(20px)}}
.reveal{opacity:0;transform:translateY(40px);transition:1s}.reveal.v{opacity:1;transform:none}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style></head><body>
<canvas id="gl" aria-hidden="true"></canvas><div id="toast" role="status" aria-live="polite"></div>
<nav><b>Digital GreenWall</b><a href="#home">Home</a><a href="#challenges">Challenges</a><a href="#dash">Dashboard</a><a href="#ar">AR Garden</a><a href="#teams">Teams</a><a href="#rewards">Rewards</a></nav>
<main>
<section id="home"><h1>Grow a <span>living wall</span> by going outside.</h1>
<p class="lead">Every real-world eco action makes your 3D avatar grow, from seedling to sapling to full canopy. Drag the scene to look around.</p>
<div><button class="btn" onclick="go('challenges')">Start today's challenge</button> <button class="btn ghost" onclick="go('ar')">Open AR garden</button></div>
<p class="lead" id="fact"></p></section>

<section id="challenges"><h2 class="reveal">Daily eco-challenges</h2>
<p class="lead reveal">Pick one. Submit a photo or note as proof, then collect points. Streak: <b id="streak">1</b> days.</p>
<div class="grid" id="chal"></div></section>

<section id="dash"><h2 class="reveal">Your progress</h2>
<div class="grid"><div class="card reveal"><span>Eco-points</span><div class="stat" id="pts">0</div><div class="bar"><i id="pbar"></i></div><small id="stage" style="color:var(--mute)"></small></div>
<div class="card reveal"><span>Avatar health</span><div class="stat" id="hp" style="color:var(--sky)">40%</div><div class="bar"><i id="hbar"></i></div><small style="color:var(--mute)">Rises with every task. Rests gently, never punishes.</small></div>
<div class="card reveal"><span>Impact</span><div class="stat" id="co2" style="color:var(--bloom)">0 kg</div><small style="color:var(--mute)">Estimated CO2 avoided, shown as a simple guide.</small></div></div></section>

<section id="ar"><h2 class="reveal">AR garden (simulated)</h2>
<div id="arbox" class="reveal"><p>Point at your desk. Tap to plant, then water.</p><div class="desk"></div><div class="sprout" id="sprout">🌱</div></div>
<div class="row"><button class="btn" onclick="water()">Water the plant 💧</button><span id="arl" style="color:var(--mute)">Stage 1 of 4</span></div></section>

<section id="teams"><h2 class="reveal">Team mission: Root Squad</h2>
<div class="grid"><div class="card reveal"><h3>Weekly mission</h3><p style="color:var(--mute)">Plant 20 things together.</p><div class="bar"><i id="mbar"></i></div><small id="mmsg"></small></div>
<div class="card reveal"><h3>Leaderboard</h3><ul class="lb" id="lb"></ul></div></div></section>

<section id="rewards"><h2 class="reveal">Rewards and recognition</h2>
<div class="card reveal"><div class="badges" id="badges"></div>
<div class="row"><span>Avatar accessory</span><button class="btn ghost" onclick="acc()">Try next ✨</button></div>
<p style="color:var(--mute);margin-top:10px">Eco-discount: 10% off at Sprout Cafe unlocks at 100 points.</p></div></section>
</main>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
const $=id=>document.getElementById(id);let D,S,tilt=[0,0];
const BADGES=[["🌱","Seedling",10],["🐦","Bird spotter",20],["🌿","Sapling",50],["♻️","Recycler",80],["🌳","Canopy",150],["🏆","Legend",250]];
const STG=["Seedling","Sprout","Sapling","Young tree","Full canopy"];
const stageOf=p=>p<20?0:p<50?1:p<100?2:p<150?3:4;
function go(id){$(id).scrollIntoView({behavior:'smooth'})}
function toast(m){const t=document.createElement('div');t.className='t';t.textContent=m;$('toast').append(t);setTimeout(()=>t.remove(),4200)}
async function load(){D=await (await fetch('/api/data')).json();S=D.state;$('fact').textContent='Did you know? '+D.fact;
$('chal').innerHTML=D.challenges.map(c=>`<div class="card ${S.done.includes(c.id)?'done':''}" data-t><span class="ico">${c.icon}</span><h3>${c.t}</h3><p style="color:var(--mute)">${c.d}</p>
<div class="row"><span class="lvl ${c.lvl}">${c.lvl} · ${c.pts} pts</span>${S.done.includes(c.id)?'<b>Done ✓</b>':`<label class="btn" style="font-size:14px;animation:none;padding:9px 16px">Add proof<input type="file" accept="image/*" hidden onchange="done(${c.id})"></label>`}</div></div>`).join('');
tiltInit();render(true)}
async function done(id){const r=await fetch('/api/complete',{method:'POST',body:JSON.stringify({id})});const before=stageOf(S.points);S=await r.json();D.state=S;toast('Proof received. Points added! 🌿');
if(stageOf(S.points)>before){toast('Your avatar grew: '+STG[stageOf(S.points)]+' 🎉');burst()}load()}
function render(){const p=S.points,st=stageOf(p);$('pts').textContent=p;$('pbar').style.width=Math.min(100,p/150*100)+'%';
const hp=Math.min(100,40+p/3);$('hp').textContent=Math.round(hp)+'%';$('hbar').style.width=hp+'%';$('co2').textContent=(p*.12).toFixed(1)+' kg';
$('stage').textContent='Avatar stage: '+STG[st];$('streak').textContent=S.streak;target=st/4;
$('badges').innerHTML=BADGES.map(b=>`<div class="badge ${p>=b[2]?'on':''}" title="${b[1]} (${b[2]} pts)">${b[0]}</div>`).join('');
const teams=D.teams.map(t=>t.you?{...t,pts:t.pts+p}:t).sort((a,b)=>b.pts-a.pts);
$('lb').innerHTML=teams.map((t,i)=>`<li class="${t.you?'you':''}"><span>${i+1}</span><span>${t.name}</span><span>${t.pts}</span></li>`).join('');
const m=Math.min(100,(8+p/5));$('mbar').style.width=m+'%';$('mmsg').textContent=m<100?'Every action counts. Your team is '+Math.round(m)+'% there, keep growing together.':'Mission complete! 🎉';
setAR(st)}
function setAR(st){$('sprout').style.fontSize=[40,70,110,150,190][st]+'px';$('sprout').textContent=['🌱','🌱','🌿','🌳','🌳'][st];$('arl').textContent='Stage '+(st+1)+' of 5'}
function water(){S.points+=0;toast('Splash! Your virtual plant drinks it up 💧');burst()}
let accI=0;const ACC=[0xff8fb1,0x7fd1e0,0xffd166,0xb7e07a];function acc(){accI=(accI+1)%4;if(flower)flower.material.color.setHex(ACC[accI]);burst()}
/* ---------- scroll reveal + 3D tilt ---------- */
new IntersectionObserver(es=>es.forEach(e=>e.isIntersecting&&e.target.classList.add('v')),{threshold:.2}).observe;
const io=new IntersectionObserver(es=>es.forEach(e=>e.isIntersecting&&e.target.classList.add('v')),{threshold:.2});
document.querySelectorAll('.reveal').forEach(e=>io.observe(e));
function tiltInit(){document.querySelectorAll('.card').forEach(c=>{c.onmousemove=e=>{const r=c.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;c.style.transform=`perspective(700px) rotateY(${x*14}deg) rotateX(${-y*14}deg) translateZ(6px)`};c.onmouseleave=()=>c.style.transform=''})}
/* ---------- Three.js scene ---------- */
const R=new THREE.WebGLRenderer({canvas:$('gl'),antialias:true,alpha:true});R.setPixelRatio(Math.min(devicePixelRatio,2));
const sc=new THREE.Scene();sc.fog=new THREE.FogExp2(0x06130c,.045);
const cam=new THREE.PerspectiveCamera(50,1,.1,100);cam.position.set(0,2.2,9);
sc.add(new THREE.HemisphereLight(0xcffff0,0x1a3a22,1.1));const sun=new THREE.PointLight(0xfff2b0,2,30);sun.position.set(4,6,5);sc.add(sun);
const tree=new THREE.Group();sc.add(tree);tree.position.x=2.6;
const trunk=new THREE.Mesh(new THREE.CylinderGeometry(.12,.3,3,12),new THREE.MeshStandardMaterial({color:0x7a5230,roughness:.9}));trunk.position.y=1.5;tree.add(trunk);
const leaves=[];const lm=new THREE.MeshStandardMaterial({color:0x7bd35a,roughness:.5,flatShading:true,emissive:0x0d3a10});
for(let i=0;i<26;i++){const m=new THREE.Mesh(new THREE.IcosahedronGeometry(.45+Math.random()*.4,0),lm);const a=i*2.4,r=.3+i*.045;
m.userData={base:new THREE.Vector3(Math.cos(a)*r,1.4+i*.12,Math.sin(a)*r)};m.position.copy(m.userData.base);tree.add(m);leaves.push(m)}
const flower=new THREE.Mesh(new THREE.OctahedronGeometry(.25),new THREE.MeshStandardMaterial({color:0xff8fb1,emissive:0x552233}));flower.position.set(0,3.9,0);tree.add(flower);
const ground=new THREE.Mesh(new THREE.CircleGeometry(4,48),new THREE.MeshStandardMaterial({color:0x143522}));ground.rotation.x=-Math.PI/2;ground.position.set(2.6,0,0);sc.add(ground);
/* fireflies */
const N=700,pg=new THREE.BufferGeometry(),pa=new Float32Array(N*3);for(let i=0;i<N*3;i++)pa[i]=(Math.random()-.5)*(i%3==1?12:26);
pg.setAttribute('position',new THREE.BufferAttribute(pa,3));
const pts=new THREE.Points(pg,new THREE.PointsMaterial({color:0xd8ff8a,size:.06,transparent:true,opacity:.85,blending:THREE.AdditiveBlending,depthWrite:false}));sc.add(pts);
/* burst particles */
const bursts=[];function burst(){for(let i=0;i<40;i++){const m=new THREE.Mesh(new THREE.TetrahedronGeometry(.07),new THREE.MeshBasicMaterial({color:ACC[i%4]}));m.position.set(2.6,3.6,0);m.userData.v=new THREE.Vector3((Math.random()-.5)*.2,Math.random()*.2,(Math.random()-.5)*.2);m.userData.l=1;sc.add(m);bursts.push(m)}}
let target=0,grow=0,drag=false,rot=0,px=0;
addEventListener('pointerdown',e=>{drag=true;px=e.clientX});addEventListener('pointerup',()=>drag=false);
addEventListener('pointermove',e=>{if(drag){rot+=(e.clientX-px)*.01;px=e.clientX}tilt=[e.clientX/innerWidth-.5,e.clientY/innerHeight-.5]});
function size(){R.setSize(innerWidth,innerHeight);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();tree.position.x=innerWidth<800?0:2.6;ground.position.x=tree.position.x}
addEventListener('resize',size);size();
const clk=new THREE.Clock();
(function loop(){requestAnimationFrame(loop);const t=clk.getElapsedTime();grow+=(target-grow)*.03;
const s=.35+grow*.9;tree.scale.setScalar(s);tree.rotation.y=rot+t*.15;trunk.scale.y=.6+grow*.6;
leaves.forEach((m,i)=>{const show=Math.min(1,Math.max(0,(grow*26-i)/3));m.scale.setScalar(show*(1+.06*Math.sin(t*2+i)));m.position.y=m.userData.base.y+Math.sin(t+i)*.03});
flower.visible=grow>.7;flower.rotation.y=t*2;flower.position.y=3.9+Math.sin(t*3)*.08;
const a=pts.geometry.attributes.position;for(let i=0;i<N;i++){a.array[i*3+1]+=Math.sin(t+i)*.002+.002;if(a.array[i*3+1]>6)a.array[i*3+1]=-3}a.needsUpdate=true;
for(let i=bursts.length-1;i>=0;i--){const m=bursts[i];m.position.add(m.userData.v);m.userData.v.y-=.004;m.userData.l-=.015;m.scale.setScalar(Math.max(.01,m.userData.l));if(m.userData.l<=0){sc.remove(m);bursts.splice(i,1)}}
cam.position.x+=(tilt[0]*2-cam.position.x)*.04;cam.position.y+=(2.2-tilt[1]*1.5-cam.position.y)*.04;
cam.position.z=9+Math.min(scrollY/innerHeight,3)*-.6;cam.lookAt(tree.position.x*.6,2,0);
R.setClearColor(0x000000,0);R.render(sc,cam)})();
load();
</script></body></html>"""

if __name__ == "__main__":
    print("Digital GreenWall running at http://localhost:8000")
    ThreadingHTTPServer(("0.0.0.0", 8000), H).serve_forever()
