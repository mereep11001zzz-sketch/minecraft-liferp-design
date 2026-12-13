function solve(models){
const D=Math.PI/180, add=([x,y],[u,v])=>[x+u,y+v], R=([x,y],t)=>[x*Math.cos(t)-y*Math.sin(t),x*Math.sin(t)+y*Math.cos(t)], B=(x,y,u,v)=>[[x,y],[u,y],[u,v],[x,v]], X=(B,t,p)=>B.map(v=>add(p,R(v,t)));
const sat=(A,B)=>Math.min(...[A,B].flatMap(P=>P.map(([x,y],i)=>{const [u,v]=P[(i+1)%P.length],n=Math.hypot(u-x,v-y), proj=Q=>Q.map(([a,b])=>(a*(v-y)+b*(x-u))/n),a=proj(A),b=proj(B);return Math.min(Math.max(...a),Math.max(...b))-Math.max(Math.min(...a),Math.min(...b));})));
const cap=(p,h,t)=>Math.max(0,-2*h*Math.cos(t)-(p-h));
const seat=B(-3,4,3.5,4.7), target=[2.1,-3.2];
return models.map((m,i)=>{
 const E=Object.fromEntries(m.elements.map(v=>[v.name,v])), sex=i?"F":"M";
 const th=E.leg_R_thigh,sh=E.leg_R_shin,ft=E.leg_R_foot,up=E.arm_R_upper,lo=E.arm_R_lower,pa=E.hand_R_palm;
 const T=th.to[1]-th.from[1],S=sh.to[1]-sh.from[1],h=-sh.from[2],ht=-th.from[2],F=ft.to[1]-ft.from[1];
 const H=[0,4.7+ht],K=add(H,[T,0]),Q=add(K,[0,h]),t=Math.asin((F-Q[1])/Math.hypot(S,h));
 const chair=[t,-Math.PI-t].map((v,j)=>{
  const b=Math.atan2(-h,S)-v,ankle=add(Q,R([S,-h],-b)),thigh=X(B(0,-ht,T,ht),0,H),shin=X(B(0,-2*h,S,0),-b,Q),foot=X(B(-ft.to[2],-F,-ft.from[2],0),0,ankle);
  return {name:j?"tucked":"forward",angle:b/D,ankle,corner:cap(ht,h,b),seatSAT:[thigh,shin,foot].map(p=>sat(seat,p)),floorError:Math.min(...foot.map(v=>v[1])),shapes:{seat,thigh,shin,foot},lip:Q};
 });
 const U=lo.origin[0]-up.origin[0],L=pa.origin[0]-lo.origin[0],ha=-up.from[2],hb=-lo.from[2],w=(pa.to[0]-pa.from[0])/2;
 const C=[U,hb],V=[L+w,-2*hb],norm=p=>Math.hypot(...p),arg=p=>Math.atan2(p[1],p[0]);
 const b=Math.acos((norm(target)**2-norm(C)**2-norm(V)**2)/(2*norm(C)*norm(V)))-(arg(C)-arg(V)),a=arg(target)-arg(add(C,R(V,-b))),J=R(C,a),wrist=add(J,R([L,-hb],a-b)),palm=add(J,R(V,a-b));
 const upper=X(B(up.origin[1]-up.to[1],-ha,U,ha),a,[0,0]),fore=X(B(0,-2*hb,L,0),a-b,J),hand=X(B(0,-hb,w*2,hb),a-b,wrist),object=X(B(-.3,-.65,.3,0),a-b,target);
 const arm={angle:b/D,upperAngle:a/D,corner:cap(ha,hb,b),palm,palmError:norm(add(palm,target.map(v=>-v))),objectSAT:[upper,fore,hand].map(p=>sat(object,p)),shapes:{upper,fore,hand,object},lip:J};
 const sweep=[];
 for(const [joint,prox,dist] of [["elbow",ha,hb],["knee",ht,h]]){
   const last=joint==="elbow"?120:125;
   sweep.push({joint,onset:Math.acos(-(prox-dist)/(2*dist))/D,samples:Array.from({length:last*4+1},(_,j)=>[j/4,cap(prox,dist,j*D/4)])});
 }
 return {sex,chair,arm,sweep};
});
}
if(typeof require!=="undefined" && require.main===module) {
 const fs=require("node:fs"); console.log(JSON.stringify(solve(process.argv.slice(2).map(f=>JSON.parse(fs.readFileSync(f,"utf8")))),null,2));
}
