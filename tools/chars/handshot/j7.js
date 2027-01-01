await step(60); const base=L().pos.clone(); const src=g.level.pickups[0].item;
const only=async id=>{const a=g.actors[id]; Object.values(g.actors).forEach((b,i)=>{ if(b!==a){b.holding=true;b.goal=null;b.teleport(base.clone().add(new V([-4.6,-3.2,-1.9,-.7,.6,1.9,3.1,4.4][i],0,-8.5-(i%2)*1.1)),0)}}); g.active=id; g.squad=[id]; a.teleport(base.clone(),0); await step(45); return a};
await log('提灯',Object.keys(C.lead||{}).slice(0,12));
await only('tangtuan'); await sh('06_lamp','tangtuan',-.6,1.3,.15,.55);
await only('paipai'); await sh('06b_lamp','paipai',-.6,1.3,.15,.55);
return 1
