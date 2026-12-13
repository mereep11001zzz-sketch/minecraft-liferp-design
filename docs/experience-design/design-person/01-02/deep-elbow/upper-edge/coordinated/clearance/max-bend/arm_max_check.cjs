// Full-arm rigid hand collision and two-cuboid elbow, isolated arm only.
function armLimits(models){
 const D=Math.PI/180, add=(a,b)=>a.map((v,i)=>v+b[i]), sub=(a,b)=>a.map((v,i)=>v-b[i]), dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0), cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a];
 const rot=([x,y],t)=>[x*Math.cos(t)-y*Math.sin(t),x*Math.sin(t)+y*Math.cos(t)];
 const box=(x,y,X,Y,w)=>[-w/2,w/2].flatMap(z=>[[x,y,z],[X,y,z],[X,Y,z],[x,Y,z]]);
 const axes=V=>[sub(V[1],V[0]),sub(V[3],V[0]),sub(V[4],V[0])].map(a=>{const n=Math.hypot(...a);return a.map(x=>x/n);});
 const SAT=(m,n)=>{
  const u=axes(m),v=axes(n);
  return Math.min(...[...u,...v,...u.flatMap(a=>v.map(b=>cross(a,b)))].map(a=>{
   const l=Math.hypot(...a);if(l<1e-8)return Infinity;
   const p=m.map(x=>dot(a,x)/l),q=n.map(x=>dot(a,x)/l);return Math.min(Math.max(...p),Math.max(...q))-Math.max(Math.min(...p),Math.min(...q));
  }));
 };
 return models.map((model,i)=>{
  const sex=i?"F":"M", e=Object.fromEntries(model.elements.map(v=>[v.name,v])), A=e.arm_R_upper,B=e.arm_R_lower,p=e.hand_R_palm,
   U=B.origin[0]-A.origin[0],L=p.origin[0]-B.origin[0],H=(A.to[2]-A.from[2])/2,h=(B.to[2]-B.from[2])/2, ua=A.to[0]-A.from[0],fa=B.to[0]-B.from[0],x0=A.origin[1]-A.to[1]-U;
  const hand=Object.values(e).filter(v=>v.name.startsWith("hand_R_"));
  const pose=(deg,which)=>{
   const a=deg*D,s=Math.sin(a),c=Math.cos(a),ac=Math.max(0,-c),T=([x,y,z])=>[x*c+y*s,h-x*s+y*c,z],on=-2*h*c>H-h&&deg>90,
    base=on?(-2*h*c-(H-h))/s:0,step=on?(h+H)*ac/s:0;
   const t=(deg-90)/30,b=Math.max(0,Math.min(1,t)), w=b*b*(3-2*b);
   const mx=Math.min(.05,.25*base*ac),my=.05*w;
   const trimLimit=on?(h+H-my)/s:0, cap=on?Math.max(0,trimLimit*ac-mx):0;
   const mild=.75*base*ac,v0=Math.max(0,Math.min(1,(deg-(Math.acos(-(H-h)/(2*h))/D))/(110-(Math.acos(-(H-h)/(2*h))/D)))),v=v0*v0*(3-2*v0);
   const nominal=mild+(step*.85-mild)*v;
   const pull=which==="max"?Math.min(cap,nominal+(cap-nominal)*w):Math.min(cap,nominal);
   const trim=on?Math.max(base,(pull+mx)/ac):0;
   if(trim>=L || (on&&trim>trimLimit+1e-8))return {invalid:true,deg,trim,pull};
   const upper=box(x0,-H,-pull,H,ua),lower=box(trim,-2*h,L,0,fa).map(T);
   const hands=hand.map(q=>[-1,1].flatMap(k=>[[0,0],[1,0],[1,1],[0,1]].map(([X,Y])=>{
    const a=rot([(X?q.to[0]:q.from[0])-q.origin[0],(Y?q.to[1]:q.from[1])-q.origin[1]],(q.rotation?.[2]??0)*D);
    return T([a[0]+q.origin[0]-B.origin[0],-(k<0?q.to[2]:q.from[2])-h,a[1]+q.origin[1]-A.origin[1]]);
   })));
   const seam=[lower[0],lower[3],lower[4],lower[7]];
   const marginX=-pull-Math.max(...seam.map(v=>v[0])), marginY=Math.min(...seam.map(v=>v[1]))+H;
   const validSeam= !on || seam.every(([x,y,z])=>x>=x0-1e-8&&x<=-pull+1e-8&&Math.abs(y)<=H+1e-8&&Math.abs(z)<=ua/2+1e-8);
   const contact=SAT(upper,lower), handSAT=hands.map(q=>SAT(upper,q)), pass=contact>=-1e-8&&validSeam&&Math.max(...handSAT)<=1e-8;
   return {deg,which,trim,pull,remaining:step-pull,marginX,marginY,contact,handSAT,pass,upper,lower,hands};
  };
  const audit={};
  for(const which of ["85","max"]){
   const sweep=Array.from({length:641},(_,j)=>pose(j/4,which));
   const fail=sweep.find(q=>!q.pass),last=fail?sweep[sweep.indexOf(fail)-1]:sweep.at(-1);
   audit[which]={last,fail,poses:[0,90,120,125,130,135,140].map(t=>pose(t,which)),sweep:sweep.map(q=>[q.deg,q.remaining,q.trim,q.marginX,q.marginY,q.contact,q.handSAT&&Math.max(...q.handSAT),q.pass])};
  }
  return {sex,audit};
 });
}
if(typeof require!=="undefined"&&require.main===module){const fs=require("node:fs");console.log(JSON.stringify(armLimits(process.argv.slice(2).map(x=>JSON.parse(fs.readFileSync(x,"utf8")))),null,2));}
