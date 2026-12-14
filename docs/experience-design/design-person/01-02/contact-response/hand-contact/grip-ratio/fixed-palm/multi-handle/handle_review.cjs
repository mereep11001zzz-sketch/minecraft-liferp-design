
const D=Math.PI/180, add=(a,b)=>a.map((x,i)=>x+b[i]), sub=(a,b)=>a.map((x,i)=>x-b[i]), scale=(a,s)=>a.map(x=>x*s),length=a=>Math.hypot(...a), dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),unit=a=>scale(a,1/length(a)), cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a];
const turn=(p,o,n,a)=>{const q=sub(p,o),c=Math.cos(a),s=Math.sin(a);return add(o,add(add(scale(q,c),scale(cross(n,q),s)),scale(n,dot(q,n)*(1-c))));};
const box=(x,y,z,X,Y,Z)=>[z,Z].flatMap(v=>[[x,y,v],[X,y,v],[X,Y,v],[x,Y,v]]);
const clamp=(x,l,h)=>Math.max(l,Math.min(h,x));
const avg=V=>V[0].map((_,i)=>V.reduce((s,v)=>s+v[i]/V.length,0));
const dims=V=>[sub(V[1],V[0]),sub(V[3],V[0]),sub(V[4],V[0])];
function obbPoint(V,p){
 const vs=dims(V),a=sub(p,V[0]);let q=V[0],coeff=[];
 for(const u of vs){const t=clamp(dot(a,u)/dot(u,u),0,1);coeff.push(t);q=add(q,scale(u,t));}
 return {d:length(sub(q,p)),q,coeff};
}
function sat(A,B){
 const u=dims(A).map(unit),v=dims(B).map(unit);let m=Infinity;
 for(const n of [...u,...v,...u.flatMap(a=>v.map(b=>cross(a,b)))]){const sz=length(n);if(sz<1e-8)continue;const a=A.map(x=>dot(x,n)/sz),b=B.map(x=>dot(x,n)/sz);m=Math.min(m,Math.min(Math.max(...a),Math.max(...b))-Math.max(Math.min(...a),Math.min(...b)));if(m< -1e-8)return m;}
 return m;
}
const cross2=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
function hull(A){const p=A.toSorted((a,b)=>a[0]-b[0]||a[1]-b[1]);const half=Q=>{const q=[];for(const v of Q){while(q.length>=2&&cross2(q.at(-2),q.at(-1),v)<1e-10)q.pop();q.push(v)}return q.slice(0,-1)};return [...half(p),...half(p.toReversed())];}
function lineCylinder(V,[x,z],rad,yMin,yMax){
 // All digit boxes stay within the handle span for this reduced fixture.
 if(V.some(v=>v[1]<yMin-1e-7||v[1]>yMax+1e-7))throw Error('outside handle span');
 const H=hull(V.map(v=>[v[0],v[2]])), p=[x,z]; let best=Infinity, near;
 for(let i=0;i<H.length;i++){const a=H[i],b=H[(i+1)%H.length],d=sub(b,a);const t=clamp(dot(sub(p,a),d)/dot(d,d),0,1), q=add(a,scale(d,t)), dd=length(sub(p,q));if(dd<best){best=dd;near=q;}}
 const inside=H.every((a,i)=>cross2(a,H[(i+1)%H.length],p)>=-1e-9);
 const query=[near[0],avg(V)[1],near[1]], Q=obbPoint(V,query);
 const polar=Math.atan2(near[1]-z,near[0]-x)/D;
 return {gap:(inside?-best:best)-rad,q:[near[0],Q.q[1],near[1]],along:Q.coeff[0],polar};
}
const poseFrom=(raw,xc,d)=>{
 const o=raw.origin.map((x,i)=>i?x:x-xc+d), n=[0,0,1], a=(raw.rotation?.[2]??0)*D, F=raw.from.map((x,i)=>i?x:x-xc+d),T=raw.to.map((x,i)=>i?x:x-xc+d-d/Math.cos(a));
 const V=box(...F,...T).map(x=>turn(x,o,n,a)), u=[Math.cos(a),Math.sin(a),0];
 return {o,V,u, length:T[0]-F[0]};
};
function turnAim(u,goal){const v=unit(goal), w=cross(u,v);return {ax:unit(w),angle:Math.atan2(length(w),dot(u,v))};}
function stop(motion,probe){
 const Q=probe(motion(0));if(Q.gap<-1e-8)return {t:0,...Q,hit:true,invalid:"start collision"};
 let j=1; while(j<=800&&probe(motion(j/800)).gap>0)j++;
 if(j>800)return {t:1,...probe(motion(1)),hit:false};
 let lo=(j-1)/800,hi=j/800;
 for(let i=0;i<36;i++){const m=(lo+hi)/2;if(probe(motion(m)).gap>0)lo=m;else hi=m;}
 return {t:lo,...probe(motion(lo)),hit:true};
}
function trial(models){
 return models.map((m,i)=>{
  const sex=i?"F":"M", E=Object.fromEntries(m.elements.map(e=>[e.name,e])), palm=E.hand_R_palm, xc=palm.origin[0],h=-palm.from[2];
  const Z=-h-.64,cyl={x:.78,z:Z,rad:.64,lo:-2.5,hi:2.5};
  const bead={p:[1.43,.63,-1.16],r:.19};
  const tests=[0,.25,.50].map(d=>{
   const labels=["thumb","index","middle","ring","little"], digits=labels.map((label,i)=>({label,...poseFrom(E["hand_R_"+label],xc,i===0?0:d)}));
   const P=box(0,palm.from[1]-palm.origin[1],palm.from[2],palm.to[0]-xc+d,palm.to[1]-palm.origin[1],palm.to[2]);
   // Hand Y is referenced to the palm center for all digit tests.
   for(const f of digits){f.o[1]-=palm.origin[1];f.V=f.V.map(v=>[v[0],v[1]-palm.origin[1],v[2]]);}
   const modes={};
   for(const mode of ["grip","pinch","support"]){
    const p=mode==="grip"?(V)=>lineCylinder(V,[cyl.x,cyl.z],cyl.rad,cyl.lo,cyl.hi)
     :mode==="pinch"?(V)=>{const q=obbPoint(V,bead.p);return {gap:q.d-bead.r,q:q.q,along:q.coeff[0],normal:q.d>1e-8?unit(sub(q.q,bead.p)):[0,0,0]};}
     :(V)=>{const q=V.reduce((a,b)=>a[2]<b[2]?a:b);return {gap:q[2]+h,q,along:obbPoint(V,q).coeff[0]};};
    const initial=digits.map((f,j)=>{
     if(mode==="pinch"&&j>1||mode==="support"&&j===0)return {f,motion:t=>f.V,stop:{t:0,hit:false,gap:p(f.V).gap}};
     const aim=mode==="pinch"?turnAim(f.u,sub(add(bead.p,[0,j===0?.13:-.13,0]),f.o))
      :j===0?turnAim(f.u,sub([cyl.x-.56,.6,cyl.z-.28],f.o))
      :{ax:[-f.u[1],f.u[0],0],angle:(mode==="grip"?108:60)*D};
     const motion=t=>f.V.map(v=>turn(v,f.o,aim.ax,aim.angle*t));
     return {f,motion,stop:{...stop(motion,p),aimDegrees:aim.angle/D}};
    });
    let bad=0,rootLoss=0,blocked=0;const units=Array.from({length:101},(_,j)=>{
      const t=j/100, transform=initial.map(x=>x.motion(x.stop.t*t));
      const issues=[];for(let i=0;i<5;i++){if(sat(transform[i],P)<-1e-7)rootLoss++;
       for(let j=i+1;j<5;j++)if(sat(transform[i],transform[j])>1e-7)issues.push([i,j]);}
      if(issues.length)bad++;if(transform.some(v=>p(v).gap< -1e-7))blocked++;
      return {t,transform,issues};
    });
    const con=initial.map(x=>({digit:x.f.label,...x.stop})), opposing=mode==="pinch"&&con[0].hit&&con[1].hit?dot(con[0].normal,con[1].normal):null;
    modes[mode]={con,opposing,bad,blocked,rootLoss,units:units.filter((_,j)=>j%5===0)};
   }
   return {d,palm:P,palmLength:palm.to[0]-xc+d,span:Math.max(...digits[2].V.map(v=>v[0])),digits,modes};
  });
  return {sex,h,cyl,bead,tests};
 });
}

const O=[0,0,0],Y=[0,1,0],Z=[0,0,1];
function rod(a,d,u,L,w,h,over=0){
 const v=unit(d),s=unit(cross(u,v)),n=unit(cross(v,s));
 return box(-over,-w/2,-h/2,L,w/2,h/2).map(p=>add(a,add(add(scale(v,p[0]),scale(s,p[1])),scale(n,p[2]))));
}
function layout(m,d,offset){
 const E=Object.fromEntries(m.elements.map(x=>[x.name,x])), p=E.hand_R_palm, W=p.origin;
 const P=box(0,p.from[1]-W[1],p.from[2],p.to[0]-W[0]+d,p.to[1]-W[1],p.to[2]);
 const rb=[0,-.04,0,-.08,-.19],sh=[0,.05,0,.08,.24];
 const F=["thumb","index","middle","ring","little"].map((n,i)=>{
  const v=E["hand_R_"+n],o=sub(v.origin,W),a=v.rotation[2]*D; if(i)o[0]+=d+(offset?rb[i]:0);
  const L=v.to[0]-v.from[0]-(i?d/Math.cos(a)+(offset?sh[i]:0):0), w=v.to[1]-v.from[1],h=v.to[2]-v.from[2],u=[Math.cos(a),Math.sin(a),0];
  return {n,o,u,L,w,h,A:L*.54,B:L*.46};
 });
 return {P,F,d};
}
function fixture(m,rad=.64,xc=.78){
 const solutions=[.25,.5].map(d=>{
 const L=layout(m,d,true),c={x:xc,z:-L.P[0][2]*-1-rad,r:rad,lo:-2.5,hi:2.5};
 const probe=V=>lineCylinder(V,[c.x,c.z],c.r,c.lo,c.hi);
 const result=L.F.slice(1).map(f=>{
  const build=(a,b)=>{
   const u=turn(f.u,O,Y,a*D),v=turn(f.u,O,Y,(a+b)*D),J=add(f.o,scale(u,f.A)),n=turn(Z,O,Y,a*D),nn=turn(Z,O,Y,(a+b)*D);
   return [rod(f.o,u,n,f.A,f.w,f.h),rod(J,v,nn,f.B,f.w*.94,f.h*.86,.055)];
  };
  let best=null;
  for(let a=15;a<=88;a+=.65){
   let clean=true;
   for(let i=0;i<=8;i++)if(build(a*i/8,0).map(probe).some(p=>p.gap<-1e-7)){clean=false;break;}
   if(!clean)continue;
   let b=0;while(b<=105&&probe(build(a,b)[1]).gap>0)b+=1;
   if(b<1||b>105)continue;
   let lo=b-1,hi=b;
   for(let i=0;i<30;i++){const x=(lo+hi)/2;if(probe(build(a,x)[1]).gap>0)lo=x;else hi=x;}
   const Q=build(a,lo), [prox,tip]=Q.map(probe);
   if(sat(Q[0],Q[1])<-1e-7||sat(Q[0],L.P)<-1e-7||sat(Q[1],L.P)>1e-7)continue;
   const value=-tip.polar+tip.along*3-.012*(a+lo);
   if(!best||value>best.value)best={a,b:lo,tip,prox,value};
  }
  return {f,best,build};
 });
 const T=L.F[0],thumbOpen=rod(T.o,T.u,Z,T.L,T.w,T.h), M=turnAim(T.u,sub([c.x-.56,.6,c.z-.28],T.o)), thumb=stop(t=>thumbOpen.map(v=>turn(v,T.o,M.ax,M.angle*t)),probe);
 const keys=Array.from({length:101},(_,j)=>{
  const t=j/100,a=Math.min(1,t/.63),b=Math.max(0,(t-.63)/.37),parts=result.map(q=>q.build((q.best?.a??0)*a,(q.best?.b??0)*b)),T=thumbOpen.map(v=>turn(v,L.F[0].o,M.ax,M.angle*thumb.t*Math.max(0,(t-.22)/.78))),all=[T,...parts.flat()];
  const ix=[0,1,1,2,2,3,3,4,4],against=all.map(v=>probe(v).gap),overlap=[];
  for(let i=0;i<all.length;i++)for(let j=i+1;j<all.length;j++)if(ix[i]!==ix[j]&&sat(all[i],all[j])>1e-7)overlap.push([ix[i],ix[j]]);
  const det=parts.map(v=>Math.min(sat(v[0],L.P),sat(v[0],v[1])));
  return {t,T,parts,against,overlap,det};
 });
 return {L,c,thumb,result:result.map(({build,...v})=>v),keys,summary:{penetrate:keys.filter(q=>q.against.some(x=>x< -1e-7)).length,overlap:keys.filter(q=>q.overlap.length).length,detach:keys.filter(q=>q.det.some(x=>x< -1e-7)).length}};
 });return solutions;
}

const fs=require("node:fs");const m=JSON.parse(fs.readFileSync(process.argv[2],"utf8"));const radii=[.4,.53,.64,.8];console.log(JSON.stringify(radii.map(r=>({r,results:fixture(m,r)})),null,2));
