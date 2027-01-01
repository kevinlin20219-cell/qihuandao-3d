await step(60); const base=L().pos.clone(); const src=g.level.pickups[0].item;
const only=async id=>{const a=g.actors[id]; Object.values(g.actors).forEach((b,i)=>{ if(b!==a){b.holding=true;b.goal=null;b.teleport(base.clone().add(new V((i%4-1.5)*1.3,0,-9-(i>3?1.4:0))),0)}}); g.active=id; g.squad=[id]; a.teleport(base.clone(),0); await step(45); return a};
await log('提灯',Object.keys(C.lead||{}).slice(0,12));
await only('tangtuan'); await sh('06_lamp','tangtuan',-.6,1.3,.15,.55);
await only('paipai'); await sh('06b_lamp','paipai',-.6,1.3,.15,.55);
for(const [n,id,t] of [['07_pick','jiaxun',1.35],['03_crouch','jiashuo',.62]]){const a=await only(id),p=a.pos,it=src.clone(true); it.visible=true; it.position.set(p.x+.4,p.y+.1,p.z+.7); __qhd.scene.add(it); a.pickUp(it); it.visible=false; let k=0; while(a.pick.clock<t&&k++<150)await step(1); await log(n,a.pick.side); await sh(n,id,a.pick.side*.7,1.4,.15,t>1?.62:.35,.25); await sh('x'+n,id,a.pick.side*2.4,2.0,.25,.6,.25); await step(70);}
return 1
