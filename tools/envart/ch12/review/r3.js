//# 2_5石钮 noui
g.ui.clearLines(); g.squad.forEach((id,i)=>put(id,-8.4-(i%3)*.9,-37.2+i*.7,Math.PI/2+.6)); step(30); cam(-9.6,2.2,-35.6,-6.4,.5,-39); step(3);
//# 2_6石头路 noui
x2.s.falls=true; x2.side.restore(); step(90); delete Q.camOverride; put(g.active,-.6,-47,Math.PI,.1); g.squad.filter(i=>i!==g.active).forEach((id,i)=>put(id,[-1.4,-2.3,-3.2,-4.2][i],[-45.4,-43.8,-42.2,-40.7][i],Math.PI,.1)); Q.cam.yaw=-.25; Q.cam.pitch=.2; step(25); g.ui.clearLines();
//# 2_7洞里没亮 noui
x2.cave.enter(); step(60); g.ui.clearLines(); step(10);
//# 2_8洞里亮了 noui
x2.cave.hand=true; put(g.active,-396.9,-.2,Math.PI/2); step(4); tap('KeyE'); step(400); g.ui.clearLines(); go(-400.2,.6,.4); step(20);
//# 2_9蘑菇圈 noui
x2.cave.exit(); step(60); g.ui.clearLines(); g.squad.forEach((id,i)=>put(id,-15.0+(i%2)*.8,-28.6+i*.5,Math.PI+.7)); step(20); cam(-13.6,2.4,-27.4,-17,.3,-31.3); step(3);
