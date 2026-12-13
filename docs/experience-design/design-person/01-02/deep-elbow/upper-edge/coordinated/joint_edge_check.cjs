// Input: full JSON from deep_check.cjs, not the review summary.
function coordinated(data){
 const D=Math.PI/180,E=1e-8,dot=(a,b)=>a[0]*b[0]+a[1]*b[1];
 const sat=(A,B)=>Math.min(...[A,B].flatMap(P=>P.map(([x,y],i)=>{const [u,v]=P[(i+1)%P.length],n=Math.hypot(v-y,u-x),axis=[(v-y)/n,(x-u)/n],a=A.map(q=>dot(q,axis)),b=B.map(q=>dot(q,axis));return Math.min(Math.max(...a),Math.max(...b))-Math.max(Math.min(...a),Math.min(...b));})));
 return data.map(r=>{
  const k=r.inspect[0], H=k.upper[3][1], x0=k.upper[0][0],h=k.fixed[3][1],L=r.lowerLength;
  const atAngle=(deg)=>{
   const a=deg*D,c=Math.cos(a),s=Math.sin(a),ac=Math.max(0,-c),base=deg>r.threshold?(-2*h*c-(H-h))/s:0;
   const step=deg>r.threshold?(H+h)*ac/s:0,small=.75*base*ac;
   const blend=Math.max(0,Math.min(1,(deg-r.threshold)/(110-r.threshold))),w=blend*blend*(3-2*blend);
   // Blend from the earlier mild correction to 50% of the uncorrected step by 110°.
   const pull=small+(step*.5-small)*w;
   const margin=Math.min(.05,.25*base*ac);
   const trim=base>0?Math.max(base,(pull+margin)/ac):0;
   const T=([x,y])=>[x*c+y*s,h-x*s+y*c];
   const shape=(t)=>[[t,-2*h],[L,-2*h],[L,0],[t,0]].map(T);
   const proximal=(p)=>[[x0,-H],[-p,-H],[-p,H],[x0,H]];
   const lower=shape(trim),upper=proximal(pull), seam=[lower[0],lower[3]], baseline={upper:proximal(0),lower:shape(base)}, mild={upper:proximal(small),lower:baseline.lower};
   const end=lower.slice(1,3),origEnd=baseline.lower.slice(1,3);
   const seamMargin=seam.map(([x,y])=>Math.min(x-x0,-pull-x,H-y,y+H));
   const sourceRelation=r.lowerWidth<=r.upperWidth+E;
   const overlap=sat(upper,lower);
   if(!sourceRelation||trim>=L||overlap< -E||end.some((q,i)=>q.some((v,j)=>v!==origEnd[i][j]))||(base>0&&(seamMargin.some(x=>x< -E)||Math.max(...lower.map(p=>p[0]))> -pull+E)))throw Error(JSON.stringify({sex:r.sex,deg,pull,trim,seamMargin,overlap}));
   return {deg,base,small,pull,trim,step,mildStep:step-small,remaining:step-pull,wrist:T([L,-h]),seamMargin,overlap,upper,lower,baseline,mild};
  };
  const sweep=Array.from({length:481},(_,j)=>atAngle(j/4));
  return {sex:r.sex,side:r.side,threshold:r.threshold,sampleCount:sweep.length,figures:[90,95,96.48599781458603,100.16689010959715,105,110,120].map(atAngle),sweep:sweep.map(({deg,trim,pull,remaining,overlap,seamMargin})=>[deg,trim,pull,remaining,overlap,Math.min(...seamMargin)])};
 });
}
if(typeof require!=="undefined" && require.main===module){const fs=require("node:fs");console.log(JSON.stringify(coordinated(JSON.parse(fs.readFileSync(process.argv[2],"utf8"))),null,2));}
