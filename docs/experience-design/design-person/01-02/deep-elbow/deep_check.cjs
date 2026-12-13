// node deep_check.cjs M.bbmodel F.bbmodel > deep-audit.json
function run(models) {
 const rad=Math.PI/180,E=1e-8, angles=[0,45,90,95,96.48599781458603,100.16689010959715,105,110,120], box=(x0,y0,x1,y1)=>[[x0,y0],[x1,y0],[x1,y1],[x0,y1]];
 const sat=(A,B)=>Math.min(...[A,B].flatMap(P=>P.map(([x,y],i)=>{const [u,v]=P[(i+1)%4],mag=Math.hypot(u-x,v-y),p=Q=>Q.map(([a,b])=>(a*(v-y)+b*(x-u))/mag),a=p(A),b=p(B);return Math.min(Math.max(...a),Math.max(...b))-Math.max(Math.min(...a),Math.min(...b));})));
 const clip=(P,k,L,less)=>P.flatMap((a,i)=>{const b=P[(i+1)%P.length],inside=v=>less?v[k]<=L+E:v[k]>=L-E;const out=inside(a)?[a]:[];
 if(inside(a)!==inside(b)){const r=(L-a[k])/(b[k]-a[k]);out.push(a.map((v,j)=>v+(b[j]-v)*r));}return out;});
 return models.flatMap((m,i)=>['R','L'].map(side=>{
  const parts=Object.fromEntries(m.elements.map(x=>[x.name,x])),a=parts['arm_'+side+'_upper'],b=parts['arm_'+side+'_lower'],pa=parts['hand_'+side+'_palm'];
  const upperLength=Math.abs(b.origin[0]-a.origin[0]), upperStart=a.origin[1]-a.to[1], lowerLength=Math.abs(pa.origin[0]-b.origin[0]),H=(a.to[2]-a.from[2])/2,h=(b.to[2]-b.from[2])/2;
  const upperWidth=a.to[0]-a.from[0],lowerWidth=b.to[0]-b.from[0],upper=box(upperStart-upperLength,-H,0,H);
  const pose=(deg)=>{
   const t=deg*rad,c=Math.cos(t),s=Math.sin(t), at=([x,y])=>[x*c+y*s,h-x*s+y*c];
   const corner=Math.max(0,-2*h*c-(H-h)), trim=corner>0?corner/s:0, lower=box(trim,-2*h,lowerLength,0).map(at), fixed=box(0,-2*h,lowerLength,0).map(at), cut=box(0,-2*h,trim,0).map(at);
   const oldEnd=at([lowerLength,-h]),newEnd=at([lowerLength,-h]),joined=sat(upper,lower);
   const hiddenCut=clip(cut,1,H,true), proxCorners=clip(lower,0,0,true);
   const outerExcess=Math.max(0,...proxCorners.map(v=>v[1]-H));
   const unhidden=trim>0? Math.max(0,...hiddenCut.map(([x,y])=>Math.max(x,upperStart-upperLength-x,-H-y))):0;
   const basePoseTrim=deg===0?trim:0;
   if(upperWidth+E<lowerWidth||joined< -E||outerExcess>E||unhidden>E||basePoseTrim>E) throw Error(JSON.stringify({deg,joined,outerExcess,unhidden,side,trim}));
   return {deg,corner,trim,remainingLength:lowerLength-trim,joined,outerExcess,unhidden,oldEnd,newEnd,upper,lower,fixed,cut};
  };
  const samples=Array.from({length:481},(_,j)=>pose(j/4)).map(({deg,corner,trim,remainingLength,joined,outerExcess,unhidden})=>({deg,corner,trim,remainingLength,joined,outerExcess,unhidden}));
  const inspect=angles.map(pose);
  return {sex:i?"F":"M",side,upperWidth,lowerWidth,upperLength,lowerLength,threshold:Math.acos(-(H-h)/(2*h))/rad,inspect,samples};
 }));
}
if(typeof require!=="undefined" && require.main===module){const fs=require("node:fs");console.log(JSON.stringify(run(process.argv.slice(2).map(f=>JSON.parse(fs.readFileSync(f,"utf8")))),null,2));}
