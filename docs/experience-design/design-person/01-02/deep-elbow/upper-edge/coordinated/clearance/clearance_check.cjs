// Input: full JSON from deep_check.cjs.
function sweepLimits(data){
 const D=Math.PI/180,E=1e-8,dot=(a,b)=>a[0]*b[0]+a[1]*b[1];
 const sat=(A,B)=>Math.min(...[A,B].flatMap(P=>P.map(([x,y],i)=>{const [u,v]=P[(i+1)%P.length],M=Math.hypot(v-y,u-x),n=[(v-y)/M,(x-u)/M],a=A.map(q=>dot(q,n)),b=B.map(q=>dot(q,n));return Math.min(Math.max(...a),Math.max(...b))-Math.max(Math.min(...a),Math.min(...b));})));
 return data.map(r=>{
  const rest=r.inspect[0], H=rest.upper[3][1],h=rest.fixed[3][1],L=r.lowerLength,x0=rest.upper[0][0];
  const atAngle=(deg,ratio)=>{
   const b=deg*D,c=Math.cos(b),s=Math.sin(b),ac=Math.max(0,-c),on=deg>r.threshold;
   const base=on?(-2*h*c-(H-h))/s:0, step=on?(h+H)*ac/s:0;
   const z=Math.max(0,Math.min(1,(deg-r.threshold)/(110-r.threshold))),w=z*z*(3-2*z);
   const small=.75*base*ac, wanted=small+(step*ratio-small)*w;
   // The reserve ramps in continuously; the terminal limit has 0.05u in both axes.
   const mx=ratio===1?0:Math.min(.05,.25*base*ac), my=ratio===1?0:.05*w;
   const trimLimit=on?(h+H-my)/s:0, pullLimit=on?Math.max(0,ac*trimLimit-mx):0;
   const pull=Math.min(wanted,pullLimit), trim=on?Math.max(base,(pull+mx)/ac):0;
   const T=([x,y])=>[x*c+y*s,h-x*s+y*c], poly=t=>[[t,-2*h],[L,-2*h],[L,0],[t,0]].map(T);
   const lower=poly(trim),upper=[[x0,-H],[-pull,-H],[-pull,H],[x0,H]], ref=poly(base),near=[lower[0],lower[3]];
   const marginX=-pull-Math.max(...near.map(v=>v[0])), marginY=Math.min(...near.map(v=>v[1]))+H;
   const overlap=sat(upper,lower);
   if(r.lowerWidth>r.upperWidth+E||trim>=L||overlap< -E||[1,2].some(i=>lower[i].some((v,j)=>v!==ref[i][j]))||(on&&(marginX+E<mx||marginY+E<my||near.some(([x,y])=>x<x0-E||y>H+E))))throw Error(JSON.stringify({deg,ratio,trim,pull,marginX,marginY,overlap,sex:r.sex}));
   return {deg,ratio,step,trim,pull,mx,my,marginX,marginY,overlap,remaining:step-pull,upper,lower,wrist:T([L,-h])};
  };
  const arms=[.5,.85,.90,1].map(ratio=>{
   const sweep=Array.from({length:481},(_,i)=>atAngle(i/4,ratio));
   return {ratio,points:sweep.length,at:[90,96.48599781458603,100.16689010959715,105,110,115,120].map(t=>atAngle(t,ratio)),minOverlap:Math.min(...sweep.map(v=>v.overlap)),sweep:sweep.map(({deg,trim,pull,remaining,marginX,marginY,overlap})=>[deg,trim,pull,remaining,marginX,marginY,overlap])};
  });
  return {sex:r.sex,side:r.side,foreLength:L,arms};
 });
}
if(typeof require!=="undefined" && require.main===module){const fs=require("node:fs");console.log(JSON.stringify(sweepLimits(JSON.parse(fs.readFileSync(process.argv[2],"utf8"))),null,2));}
