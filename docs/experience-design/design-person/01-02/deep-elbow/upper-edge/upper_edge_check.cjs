// Accepts the full JSON output of ../deep_check.cjs (not the summarized audit).
function compare(data){
 const D=Math.PI/180, E=1e-8;
 const dot=(a,b)=>a[0]*b[0]+a[1]*b[1], sat=(A,B)=>Math.min(...[A,B].flatMap(P=>P.map(([x,y],i)=>{const [u,v]=P[(i+1)%P.length],n=Math.hypot(v-y,u-x),axis=[(v-y)/n,(x-u)/n],a=A.map(q=>dot(q,axis)),b=B.map(q=>dot(q,axis)); return Math.min(Math.max(...a),Math.max(...b))-Math.max(Math.min(...a),Math.min(...b));})));
 return data.map(r=>{
  const k=r.inspect[0], top=k.upper[3][1], x0=k.upper[0][0],h=k.fixed[3][1], L=r.lowerLength;
  const sweep=r.samples.map(({deg,trim})=>{
   const b=deg*D,c=Math.cos(b),s=Math.sin(b);
   const at=([x,y])=>[x*c+y*s,h-x*s+y*c];
   const lower=[[trim,-2*h],[L,-2*h],[L,0],[trim,0]].map(at);
   const endLimit=trim>0?-trim*c:0;
   const remainingAt=(f)=>{
    const d=endLimit*f, upper=[[x0,-top],[-d,-top],[-d,top],[x0,top]];
    const seam=[lower[0],lower[3]];
    const planeClearance=-d-Math.max(...seam.map(v=>v[0]));
    if(trim>0 && (planeClearance< -E || seam.some(([x,y])=>x<x0-E||Math.abs(y)>top+E)))throw Error('new seam exposure');
    const overlap=sat(upper,lower);
    if(overlap< -E)throw Error("separated");
    return {d,planeClearance,overlap,upper};
   };
   const candidate=remainingAt(.75), limit=remainingAt(1), current=remainingAt(0);
   const exitX=trim>0?(h+top)*c/s:null, oldStep=exitX===null?null:-exitX, newStep=exitX===null?null:-exitX-candidate.d;
   return {deg,trim,candidate,limit,current,lower,oldStep,newStep,wrist:at([L,-h]),bound:endLimit};
  });
  const views=sweep.filter(s=>[0,90,95,100,105,110,115,120].includes(s.deg));
  return {sex:r.sex,side:r.side,threshold:r.threshold,samples:sweep.length,views,sweep:sweep.map(({deg,candidate,limit,bound})=>[deg,candidate.d,candidate.overlap,candidate.planeClearance,limit.overlap,bound])};
 });
}
if(typeof require!=="undefined" && require.main===module){const fs=require("node:fs");console.log(JSON.stringify(compare(JSON.parse(fs.readFileSync(process.argv[2],"utf8"))),null,2));}
