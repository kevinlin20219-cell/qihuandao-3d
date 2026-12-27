const pl=(a,x1,z1,yaw,cy,pit)=>{ delete Q.camOverride; put(a,x1,z1,yaw); g.squad.filter(i=>i!==a).forEach((id,i)=>put(id,x1-1.0*Math.sin(yaw)+(i%2?.9:-.9)*Math.cos(yaw),z1-1.0*Math.cos(yaw)-(i%2?.9:-.9)*Math.sin(yaw)-(i>1?1:0),yaw)); tap('Digit'+(g.squad.indexOf(a)+1)); Q.cam.yaw=cy; if(pit!=null) Q.cam.pitch=pit; step(30); g.ui.clearLines(); };
//# 2_1漂木 noui
x2.s.got=0; pl('tangtuan',-9.0,-29.6,Math.PI/2,-Math.PI/2,.24);
//# 2_2漂木近看 noui
cam(-3.8,2.2,-24.6,-2.0,.3,-28.6); step(3);
//# 2_3对岸 noui
cam(9.8,2.6,-26.5,3,.3,-30); step(3);
//# 2_4古碑 noui
cam(11.9,1.8,-29.9,10.5,.85,-33); step(3);
