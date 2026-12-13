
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
  return {arm:shaped,palm:G(touch),thumb:G(thumb),joint:sat(shaped[0],shaped[1]),hits:shaped.slice(1).flatMap((V,i)=>body.filter(q=>!q.name.startsWith("arm_L")&&!q.name.startsWith("hand_L")).map(q=>({part:i+1,body:q.name,s:sat(V,q.v)})).filter(q=>q.s>1e-7))};
 };
 return {arm,body,pose,order};
}

function deskTrial(m){
 const r=setup(m),supportKeys=[[0,0,0,0,0],[.23,18,3,0,-45],[.48,38,18,65,-45],[.71,54,50,100,-45],[.83,51,51,100,-22],[1,38,52,100,-22]];
 const errKeys=yaw=>[[0,0,0,0,0],[.23,18,3,0,-45],[.48,38,18,65,yaw],[.73,54,50,100,yaw],[1,54,50,100,yaw]];
 const dest=r.pose(seq(supportKeys,1)),Y=dest.palm[1];
 const tabletop=box([.5,Y-.7,-9.6],[7,Y,-5.55]);
 const check=q=>q.arm.map(v=>sat(v,tabletop));
 const peak=q=>Math.max(...check(q));
 const exact=(keys,t)=>r.pose(seq(keys,t));
 const impactKeys=errKeys(-35),missKeys=errKeys(-39);
 const scans=Object.fromEntries([["support",supportKeys],["strike",impactKeys],["miss",missKeys]].map(([name,k])=>[name,Array.from({length:1201},(_,j)=>{
  const q=exact(k,j/1200);return {t:j/1200,table:check(q),elbow:q.joint,body:q.hits};
 })]));
 const first=scans.strike.find(q=>Math.max(...q.table)>1e-8);if(!first)throw Error("expected a real contact");
 let low=first.t-1/1200,high=first.t;
 for(let j=0;j<32;j++){const m=(low+high)/2;if(peak(exact(impactKeys,m))>0)high=m;else low=m;}
 const hitT=low, touch=exact(impactKeys,hitT), hitBox=check(touch).findIndex(d=>d> -1e-7);
 const tip0=setup(m).arm; const neutral=Math.max(...r.pose([0,0,0,0]).arm.flatMap((v,i)=>v.map((p,j)=>len(sub(p,tip0[i][j])))));
 const drawTable=[{name:"tabletop",v:tabletop},{name:"leg",v:box([.65,0,-9.3],[1.05,Y-.7,-8.9])},{name:"leg",v:box([6.55,0,-9.3],[6.95,Y-.7,-8.9])}];
 function frame(name,t) {
  let k=supportKeys,q=t,angle=0,flash=false,hold=false;
  if(name==="support"){
   q=t<.50?sm(t/.50):t<.69?1:1-sm((t-.69)/.31);
   hold=t>=.5&&t<.69;
  }
  if(name==="miss"){
   k=missKeys;q=t<.56?sm(t/.56):1-sm((t-.56)/.44);
  }
  if(name==="strike") {
   k=impactKeys;
   if(t<.39)q=hitT*sm(t/.39);
   else {const f=(t-.39)/.61;
    q=hitT*(1-sm(Math.min(1,f*1.35)));
    angle=4*Math.sin(Math.PI*sm(Math.min(1,f*1.3)));
    flash=t<.48;
   }
  }
  const pose=exact(k,q), lean=(p)=>rot(p,[1,0,0],angle,[0,15.2,0]);
  const arm=pose.arm.map(v=>v.map(lean)),body=r.body.map(v=>({...v,v:v.v.map(p=>/^leg|^pelvis/.test(v.name)?p:lean(p))}));
  const table=arm.map(v=>sat(v,tabletop)), bodyHits=arm.slice(1).flatMap((v,j)=>body.filter(p=>!/arm_L|hand_L/.test(p.name)).map(p=>[j,p.name,sat(v,p.v)]).filter(p=>p[2]>1e-7));
  return {arm,body,flash,hold,t,table,bodyHits,thumb:lean(pose.thumb),joint:pose.joint};
 }
 const frames=Object.fromEntries(["support","strike","miss"].map(name=>[name,Array.from({length:241},(_,j)=>frame(name,j/240))]));
 const summary=Object.fromEntries(Object.entries(frames).map(([name,a])=>[name,{maxTable:Math.max(...a.flatMap(q=>q.table)),bodyHits:a.filter(x=>x.bodyHits.length).length,elbowMin:Math.min(...a.map(q=>q.joint))}]));
 return {desk:drawTable,scans,frames,summary,neutral,touch:hitT,hitBox:r.order[hitBox],touchPalm:touch.palm,dest:dest.palm};
}
if(typeof require!=="undefined"&&require.main===module){const fs=require("node:fs");console.log(JSON.stringify(deskTrial(JSON.parse(fs.readFileSync(process.argv[2],"utf8")))));}
