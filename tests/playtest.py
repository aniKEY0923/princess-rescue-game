"""자동 플레이 점검.
준비: pip install playwright && playwright install chromium
실행: python tests/playtest.py
- 길찾기(BOT): 몬스터와 보스 없이 각 스테이지 끝까지 갈 수 있는지, 숨은 아이템에 닿는지
- 보스(AI): 간단한 규칙으로 보스를 이길 수 있는지 [이김, 잃은 체력, 걸린 초]
길찾기는 무작위라 숨은 아이템 하나를 놓칠 때가 있다. BOT(n, ms, 구간)으로 정수기 구간만 돌려 본다.
"""
import asyncio, pathlib
from playwright.async_api import async_playwright

PAGE = (pathlib.Path(__file__).resolve().parent.parent / "index.html").as_uri()

BOT = r'''(n,ms=60000,seg=null)=>{const D=__dev;window.__hold=1;D.play(n);const A=[[1,0],[1,1],[0,0],[0,1],[-1,1],[-1,0]];
const s0=D.s,L=s0.L;L.en.length=0;L.zap.length=0;if(L.wall){for(let y=2;y<11;y++)L.m[y][L.wall]='.';L.wall=0}if(L.gate){L.arena=null;L.gate.lock=0}
let goalX=L.gate?L.gate.x+6:L.arena[0]+40;let best=0;const suns={};
const snap=()=>{const s=D.s;return{p:{...s.p,on:s.p.on?L.mv.indexOf(s.p.on):-1},t:s.t,cr:{...s.crumb}}};
const rest=q=>{const p={...q.p};p.on=q.p.on>=0?L.mv[q.p.on]:null;D.set({p,t:q.t,cr:{...q.cr},hearts:3,mode:'play'});
 for(const m of L.mv)[m.x,m.y]=D.mvAt(m,q.t)};
for(let y=0;y<14;y++)for(let x=0;x<L.W;x++)if(L.m[y][x]==='S')suns[x+','+y]=0;
if(seg!==null){const C=[{x:64,y:352},...L.cp],a=C[seg],b=C[seg+1];s0.p.x=a.x;s0.p.y=a.y-28;if(b)goalX=b.x;for(const k in suns){const x=+k.split(',')[0]*32;if(x<a.x||x>goalX)delete suns[k]}} // 정수기 구간 하나만
let Q=[snap()];const seen=new Set();let win=0,it=0,held0=new Map();const T0=performance.now();
while(Q.length&&performance.now()-T0<ms){
 // pick random-ish among the furthest
 const i=Math.random()<.5?Q.length-1-Math.floor(Math.random()*Math.min(40,Q.length)):Math.floor(Math.random()*Q.length);const q=Q[i];Q[i]=Q[Q.length-1];Q.pop();it++;
 for(const[a,j]of A){rest(q);D.key.l=a<0?1:0;D.key.r=a>0?1:0;if(j&&!q.j)D.press(1);else if(!j)D.press(0);else D.key.j=1;
  let ok=1;for(let f=0;f<10;f++){D.tick();const s=D.s;if(s.hearts<3||s.mode!=='play'&&!s.clearT){ok=0;break}
   const cx=Math.floor((s.p.x+9)/32),cy=Math.floor((s.p.y+14)/32);for(const k in suns){if(L.m[k.split(',')[1]][k.split(',')[0]]==='.'&&!suns[k]){suns[k]=1}}
   if(s.clearT||s.p.x>goalX&&(seg===null||s.p.g)){win=it;ok=0;break}}
  if(win&&Object.values(suns).every(v=>v))return{win,it,suns,ms:performance.now()-T0};
  if(win&&!ok){ }
  if(!ok)continue;const s=D.s,k=[Math.round(s.p.x/14),Math.round(s.p.y/14),Math.round(s.p.vy/3),Math.round(s.p.vx/2.5),j,s.p.sw||0,s.p.tb||0,L.lz.length?Math.floor(s.t/30)%5:0,Math.floor(s.p.gl/22),Math.floor((s.p.fv||0)/60),s.p.mb||0,L.mv.length?Math.floor(s.t/70)%4:0,L.spot.length||L.dr.length?Math.floor(s.t/56)%8:0,L.gust?Math.floor(s.t/96)%10:0].join();
  if(seen.has(k))continue;seen.add(k);best=Math.max(best,s.p.x);const z=snap();z.j=j;Q.push(z)}
 if(it%50===0)Q.sort((a,b)=>a.p.x-b.p.x)}
return{win,it,suns,best:best/32,left:Q.length}}'''

AI = r'''(n,ret=1)=>{const D=__dev,T=32,out=[];window.__hold=1;
for(let k=0;k<6;k++){D.play(n);let a=D.s.L.arena[0],b=D.s.L.arena[1];D.s.p.x=a+52+k*9;D.s.p.y=200;D.s.L.en.length=0;let lost=0,h=3,f=0,held=0;
 for(;f<12000&&!D.s.beat;f++){const s=D.s,p=s.p,B=s.boss;if(s.hearts<h)lost+=h-s.hearts;D.set({hearts:3,mode:'play'});h=3;let dir=0,j=0;if(B){const bx=B.x+56,px=p.x+9;
  const thr=s.bolts.find(q=>Math.abs(q.x-px)<34&&q.t<q.warn+16),W=s.waves.find(w=>Math.abs(w.x-px)<62&&(w.v>0)===(px>w.x)),S=s.shots.find(q=>Math.hypot(q.x-px,q.y-p.y-14)<60);
  const K=s.tasks.find(q=>q.st===0&&Math.abs(q.tx-px)<40),F=s.tasks.find(q=>q.st===1);
  // 북대리: 날아오는 일감은 피하고, 질주는 뛰어넘고, 바닥의 일감은 밟아 돌려준다(ret=0이면 안 돌려줌)
  if(D.BOSS[D.FL[n].b].ai==='senior'&&B.st!=='stun'){
   if(B.st==='aim'){dir=px<a+70?1:px>b-70?-1:0}
   else if(B.st==='slam'){const g=(px-bx)*B.d;if(g>0&&g<150)j=1;if(!p.g)dir=-B.d}
   else if(K){dir=px<K.tx?-1:1;if(px<a+40)dir=1;if(px>b-40)dir=-1}
   else if(ret&&F&&B.st==='fly'){dir=Math.abs(F.x-px)>6?Math.sign(F.x-px):0;if(Math.abs(F.x-px)<60)j=1}
   else{const X=(a+b)/2+B.d*40;dir=Math.abs(X-px)>20?Math.sign(X-px):0}}
  else if(D.BOSS[D.FL[n].b].ai==='org'&&B.st!=='stun'){ // 북본부장: 없어질 부서에서 나가 가장 가까운 멀쩡한 부서로
   let X=px,c=1e9;D.ORG.forEach((o,i)=>{const m=a+(o[0]+o[1]+1)*T/2,k=Math.abs(m-px)+(s.orgs.some(q=>q.i===i)?5000:0)+(B.st==='aim'&&Math.abs(m-bx)<120?3000:0);if(k<c){c=k;X=m}});dir=Math.abs(X-px)>8?Math.sign(X-px):0}
  else if(K&&!thr){dir=px<K.tx?-1:1;if(px<a+40)dir=1;if(px>b-40)dir=-1} // 북대표(대리 시절)의 일감
  else if(F&&B.st==='fly'&&!thr){dir=Math.abs(F.x-px)>6?Math.sign(F.x-px):0;if(Math.abs(F.x-px)<60)j=1}
  else if(s.orgs.length&&(B.st==='aim'||B.st==='slam')){dir=bx>(a+b)/2?-1:1;if(Math.abs(bx-px)>150)dir=0;if(W)j=1}
  else if(B.st!=='stun'&&s.orgs.some(q=>px>q.x0*T-70&&px<(q.x1+1)*T+70)){ // 북본부장: 없어질 바닥에서 나가고, 구멍은 건너지 않는다
   const q=s.orgs.find(q=>px>q.x0*T-70&&px<(q.x1+1)*T+70),c=(q.x0+q.x1+1)*T/2;dir=px<c?-1:1;if(q.x0*T-a<40)dir=1;if(b-(q.x1+1)*T<40)dir=-1;if(px<q.x0*T-34||px>(q.x1+1)*T+34)dir=thr?(px<c?-1:1):0;if(S||W||q.st===1&&px>q.x0*T-12&&px<(q.x1+1)*T+12)j=1}
  else if(B.st==='stun'){dir=Math.abs(bx-px)>10?Math.sign(bx-px):0;if(Math.abs(bx-px)<110)j=1;if(W)j=1}
  else if(B.st==='aim'||B.st==='slam'){dir=bx>(a+b)/2?-1:1;if(Math.abs(bx-px)>150)dir=0;if(W)j=1}
  else{if(thr)dir=px<thr.x?-1:1;
   const Q=s.piles.find(q=>q.st===0&&Math.abs(q.x-px)<48||q.st===1&&q.n>q.life-66&&(px-q.x)*q.d>-20&&Math.abs(px-q.x)<120);if(Q&&!thr)dir=Q.st?-Q.d:px<Q.x?-1:1; // 서류탑
   if(px<a+40)dir=1;if(px>b-40)dir=-1;if(S||W)j=1}}
  const X0=p.x+9;if(s.orgs.some(q=>q.st===1&&(dir>0?X0<q.x0*T+10&&X0>q.x0*T-30:dir<0&&X0>(q.x1+1)*T-10&&X0<(q.x1+1)*T+30)))j=1; // 구멍은 뛰어넘는다
  D.key.r=dir>0?1:0;D.key.l=dir<0?1:0;if(j&&p.g&&!held){D.press(1);held=26}else if(held){held--;if(!held)D.press(0)}D.tick()}
 out.push([D.s.beat,lost,(f/60)|0])}return JSON.stringify(out)}'''


async def main():
    ok = True
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": 390, "height": 760})
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        for q in ("",):
            await pg.goto(PAGE + q)
            await pg.wait_for_timeout(500)
            for n, f in enumerate(await pg.evaluate("__dev.FL")):
                r = await pg.evaluate(f"({BOT})({n})")
                ok &= bool(r["win"])
                print(f"{q} {f['n']}층 길:", "통과" if r["win"] else "막힘", r["suns"])
                if "b" in f:  # 보스가 있는 층
                    print(f"{q} {f['n']}층 보스:", await pg.evaluate(AI, n))
        await b.close()
    print("스크립트 오류:", errors or "없음")
    raise SystemExit(0 if ok and not errors else 1)


asyncio.run(main())
