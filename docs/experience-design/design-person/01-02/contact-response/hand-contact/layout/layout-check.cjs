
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

function fingerDesk(m){
 const r=setup(m),e=Object.fromEntries(m.elements.map(p=>[p.name,p])),land=r.pose([38,52,100,-22]),Y=land.palm[1];
 const ids=["thumb","index","middle","ring","little"];
 const desk=box([.5,Y-.7,-9.6],[7,Y,-5.55]);
 const mean=P=>P[0].map((_,i)=>P.reduce((s,p)=>s+p[i],0)/P.length);
 const digits=ids.map((name,i)=>{
  const world=land.arm[i+3],root=land.map(e["hand_R_"+name].origin),end=mean([1,2,5,6].map(j=>world[j])), du=sub(end,root), axis=unit(cross([du[0],0,du[2]],[0,-1,0]));
  const reshape=a=>world.map(p=>rot(p,axis,a,root));
  const yGap=a=>Math.min(...reshape(a).map(p=>p[1]))-Y;
  let a=0,b=60;
  let contact=false;
  if(yGap(b)<=0){contact=true;for(let j=0;j<42;j++){const t=(a+b)/2;if(yGap(t)>0)a=t;else b=t;}}
  const V=reshape(contact?a:0), pad=V.reduce((p,q)=>p[1]<q[1]?p:q), candidates=V.filter(p=>Math.abs(p[1]-Y)<1e-7); const on=(p)=>p[0]>=.5-1e-8&&p[0]<=7+1e-8&&p[2]>=-9.6-1e-8&&p[2]<=-5.55+1e-8;const over=candidates.some(on)||Math.abs(sat(V,desk))<1e-7;const patch=candidates.filter(on);
  const steps=Array.from({length:101},(_,j)=>reshape(a*j/100));
  return {name,root,axis,open:world,closed:V,angle:a,pad,patch,openGap:yGap(0),touchOnDesk:contact&&over,rootOverlapMin:Math.min(...steps.map(v=>sat(v,land.arm[2])))};
 });
 const landed=digits.map(d=>d.touchOnDesk?d.closed:d.open);
 const overlaps=[];for(let i=0;i<digits.length;i++)for(let j=i+1;j<digits.length;j++){
 const s=sat(landed[i],landed[j]);if(s>1e-8)overlaps.push([digits[i].name,digits[j].name,s]);
 }
 
 const play=Array.from({length:401},(_,j)=>{
  const t=j/400, out=digits.map((d,i)=>{
   const delay=d.name==="ring"?.18:.12, bend=(d.touchOnDesk?d.angle:((d.name==="thumb")?5:8))*sm((t-delay)/.35)*sm((.86-t)/.2);
   return d.open.map(v=>rot(v,d.axis,bend,d.root));
  });
  const pair=[];for(let i=0;i<5;i++)for(let j=i+1;j<5;j++){const u=sat(out[i],out[j]);if(u>1e-8)pair.push([i,j,u]);}
  return {t,dir:out,table:out.map(V=>sat(V,desk)),root:out.map(V=>sat(V,land.arm[2])),pair};
 });
 return {desk,palm:land.arm[2],fore:land.arm[1],origin:land.palm,Y,digits,landed,overlaps,play};

}

function handLayout(m){
 const b=fingerDesk(m),Y=b.Y,down=[0,-1,0],avg=P=>P[0].map((_,i)=>P.reduce((s,p)=>s+p[i]/P.length,0)), front=avg([1,2,5,6].map(j=>b.palm[j])),back=avg([0,3,4,7].map(j=>b.palm[j]));
 const d=sub(front,back), axis=unit(cross([d[0],0,d[2]],down));
 return [[0,0,0],[0,-1.35,-.28],[10,-1.35,-.28],[14,-1.35,-.28],[18,-1.35,-.28],[22,-1.35,-.28]].map(([tilt,dx,dz])=>{
  const planar=p=>add(rot(p,axis,tilt,front),[dx,0,dz]), h=Y-Math.min(...b.palm.map(p=>planar(p)[1]));
  const move=p=>add(planar(p),[0,h,0]),palm=b.palm.map(move),heel=move(back);
  function digit(o){
   const root=move(o.root),V=o.open.map(move), p=avg([1,2,5,6].map(j=>V[j])),du=sub(p,root),axis2=unit(cross([du[0],0,du[2]],down));
   const at=a=>V.map(v=>rot(v,axis2,a,root)), gap=a=>Math.min(...at(a).map(p=>p[1]))-Y;
   let a=0,z=65;
   const init=gap(0),can=init>=-1e-7&&gap(z)<=1e-7;
   if (can)for(let j=0;j<42;j++){const t=(a+z)/2;if(gap(t)>0)a=t;else z=t;}
   const C=at(a),patch=C.filter(p=>Math.abs(p[1]-Y)<1e-7),inbox=p=>p[0]>=.5-1e-8&&p[0]<=7+1e-8&&p[2]>=-9.6-1e-8&&p[2]<=-5.55+1e-8;
   const inside=can&&(patch.some(inbox)||Math.abs(sat(C,b.desk))<1e-7);
   return {name:o.name,root,axis:axis2,open:V,close:C,angle:a,init,inside,patch:patch.filter(inbox),join:sat(C,palm)};
  }
  const fingers=b.digits.map(digit), known=fingers.map(q=>q.inside&&q.name!=="thumb"?q.close:q.open);
  const audit=Array.from({length:201},(_,j)=>{
   const C=fingers.map((q,i)=>q.inside&&q.name!=="thumb"?q.open.map(p=>rot(p,q.axis,q.angle*j/200,q.root)):q.open);
   const pairs=[];for(let i=0;i<5;i++)for(let k=i+1;k<5;k++)pairs.push(sat(C[i],C[k]));
   return {table:Math.max(...C.map(v=>sat(v,b.desk))),root:Math.min(...C.map(v=>sat(v,palm))),pair:Math.max(...pairs)};
  });
  return {tilt,dx,dz,palm,heel,desk:b.desk,Y,fingers,known,checks:audit.length, audit:{table:Math.max(...audit.map(x=>x.table)),root:Math.min(...audit.map(x=>x.root)),pair:Math.max(...audit.map(x=>x.pair))}};
 });
}
if(typeof require!=="undefined"&&require.main===module){const fs=require("node:fs");console.log(JSON.stringify(handLayout(JSON.parse(fs.readFileSync(process.argv[2],"utf8"))),null,2));}
