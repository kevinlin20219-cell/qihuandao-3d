const cam=(p,t)=>{ g.ui.clearLines(); Q.camOverride={pos:p,look:t}; step(3); };
//# 1_2实验桌 noui
put('paipai',1,-41,0); step(60); put('paipai',5.9,-37.5,Math.PI); put('tangtuan',4.6,-37.7,Math.PI*.7); put('hanhan',7.0,-37.3,-Math.PI*.8); step(1); cam([3.4,3.1,-35.6],[6.3,2.0,-38.9]);
//# 1_7鸟窝 noui
put('hanhan',18,-9,0); step(60); cam([19.5,2.75,-1.5],[20.7,2.2,-2.62]);
//# 1_9桌后 noui
put('hanhan',4.5,-37,0); step(60); for(const i of g.squad) put(i,0,-44,0); cam([3.6,3.2,-39.5],[8.6,1.8,-34.5]);
//# 1_10鹿林石头 noui
for(const i of g.squad) put(i,0,-74,0); step(30); cam([4.5,3.6,-76.0],[9.6,2.2,-79.6]);
//# 1_11坡右石头 noui
for(const i of g.squad) put(i,0,-24,0); step(30); cam([3.5,3.2,-24.3],[7.8,1.3,-28.2]);
//# 1_7鸟窝近看 noui
put('hanhan',18,-9,0); step(60); g.ui.clearLines(); Q.camOverride={pos:[20.0,2.75,-2.0],look:[20.75,2.2,-2.65]}; step(3);
