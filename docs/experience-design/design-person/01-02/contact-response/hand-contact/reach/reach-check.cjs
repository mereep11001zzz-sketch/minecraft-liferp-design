
const D=Math.PI/180, add=(a,b)=>a.map((v,i)=>v+b[i]), sub=(a,b)=>a.map((v,i)=>v-b[i]), mul=(a,s)=>a.map(v=>v*s), dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a], unit=a=>mul(a,1/Math.hypot(...a)),len=a=>Math.hypot(...a);
const rot=(p,n,a,o=[0,0,0])=>{const q=sub(p,o),c=Math.cos(a*D),s=Math.sin(a*D);return add(o,add(add(mul(q,c),mul(cross(n,q),s)),mul(n,dot(q,n)*(1-c))));};
const faces=m=>[sub(m[1],m[0]),sub(m[3],m[0]),sub(m[4],m[0])].map(unit);
const box=(a,b)=>[a[2],b[2]].flatMap(z=>[[a[0],a[1],z],[b[0],a[1],z],[b[0],b[1],z],[a[0],b[1],z]]);
const sat=(A,B)=>{
const u=faces(A),v=faces(B);let out=Infinity;
for(const q of [...u,...v,...u.flatMap(a=>v.map(b=>cross(a,b)))]){const n=len(q);if(n<1e-8)continue;let lo=Infinity,hi=-Infinity,lb=Infinity,hb=-Infinity;for(const a of A){const z=dot(a,q)/n;lo=Math.min(lo,z);hi=Math.max(hi,z)}for(const b of B){const z=dot(b,q)/n;lb=Math.min(lb,z);hb=Math.max(hb,z)}out=Math.min(out,Math.min(hi,hb)-Math.max(lo,lb));if(out < -1e-7)return out;}return out;
};
const verts=e=>box(e.from,e.to).map(p=>{let q=p;for(let j=0;j<3;j++){const A=[0,0,0];A[j]=1;q=rot(q,A,e.rotation?.[j]??0,e.origin)}return q;});
const sm=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)};
const seq=(s,t)=>{let i=0;while(i+1<s.length-1&&t>s[i+1][0])i++;let [a,...p]=s[i],[b,...q]=s[i+1];return p.map((v,j)=>v+(q[j]-v)*sm((t-a)/(b-a)))};
function setup(m){
 const E=Object.fromEntries(m.elements.map(e=>[e.name,e])), us=E.arm_R_upper.origin,J=E.arm_R_lower.origin, W=E.hand_R_palm.origin, u=unit(sub(J,us)),F=[0,0,-1],n=unit(cross(u,F));
 const h=(E.arm_R_lower.to[0]-E.arm_R_lower.from[0])/2, Q=add(J,mul(F,-h)), order=["arm_R_upper","arm_R_lower","hand_R_palm","hand_R_thumb","hand_R_index","hand_R_middle","hand_R_ring","hand_R_little"];
 const arm=order.map(k=>verts(E[k])), body=m.elements.filter(e=>!order.includes(e.name)).map(e=>({name:e.name,v:verts(e)}));
 const P=E.hand_R_palm, thumb=E.hand_R_thumb.origin;
 const touch=add(arm[2].reduce((s,p)=>add(s,mul(p,1/8)),[0,0,0]),mul(n,(P.to[2]-P.from[2])/2));
 const pose=([a,b,roll,yaw=0])=>{
  const B=rot(W,n,b,Q), k=unit(sub(B,rot(J,n,b,Q)));
  const S=p=>rot(rot(p,n,a,us),[0,1,0],yaw,us);
  const G=p=>S(rot(rot(p,n,b,Q),k,roll,B));
  const shaped=arm.map((V,i)=>V.map(i?G:S));
  return {map:G,arm:shaped,palm:G(touch),thumb:G(thumb),joint:sat(shaped[0],shaped[1]),hits:shaped.slice(1).flatMap((V,i)=>body.filter(q=>!q.name.startsWith("arm_L")&&!q.name.startsWith("hand_L")).map(q=>({part:i+1,body:q.name,s:sat(V,q.v)})).filter(q=>q.s>1e-7))};
 };
 return {arm,body,pose,order};
}

function evalKey(k,N,r,B){let prev, bad=0, peak=0,body=0,score=0,overshoot=0,det=0;let q0=null;const samples=[];for(let j=0;j<=N;j++){
 const p=r.pose(seq(k,j/N)), P=p.arm[2][0].map((_,i)=>p.arm[2].reduce((s,v)=>s+v[i]/8,0));
 let d=Math.max(...p.arm.map(a=>sat(a,B)));peak=Math.max(peak,d);body+=p.hits.length;bad+=+((d>1e-7)||p.hits.length||p.joint< -1e-7);overshoot=Math.max(overshoot,P[1]-18.556319);if(prev){const v=sub(P,prev),pn=unit(sub(p.palm,P));const len=Math.hypot(...v);if(len>1e-10){const df=dot(pn,unit(v));if(P[2]<-3.5&&v[2]<-.003&&df<0)score+=(-df)*(-v[2]);if(j/N>.55&&v[2]<0&&pn[2]>0)det+=v[2]*-pn[2];}}
 samples.push({i:j/N,table:d,body:p.hits.length,P,palm:p.palm});prev=P;
 }return {bad,overshoot,score,det,peak,body,samples};}

if(typeof require!=="undefined" && require.main===module){const fs=require("node:fs"),r=setup(JSON.parse(fs.readFileSync(process.argv[2],"utf8"))); const bounds={"lo":[0.5,16.95155746714078,-9.6],"hi":[7,17.65155746714078,-5.55]};const B=box(bounds.lo,bounds.hi);const k=[[[0,0,0,0,0],[0.23,18,3,0,-45],[0.48,38,18,65,-45],[0.71,54,50,100,-45],[0.83,51,51,100,-22],[1,38,52,100,-22]],[[0,0,0,0,0],[0.23,10.606169200898147,2.939775701612234,15.279030504170805,-41.762858275230975],[0.48,27.475534858973703,14.682802747958341,8.663148061907847,-39.33994013387711],[0.71,40.15452291746624,48.660185360675676,104,-54.6733984838007],[0.83,35.793288851273246,55.95292980866507,104,-19.338938622246495],[1,38,52,100,-22]]];console.log(JSON.stringify(k.map(v=>evalKey(v,1200,r,B)),null,2));}
