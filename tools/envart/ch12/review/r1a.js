const cam=(p,t)=>{ g.ui.clearLines(); Q.camOverride={pos:p,look:t}; step(3); };
//# 1_1木料堆 noui
put('tangtuan',-3.6,-34.2,Math.PI*.8); put('hanhan',-2.4,-35.6,-Math.PI/2); put('paipai',-2.0,-34.4,-Math.PI/2); step(20); cam([-1.6,3.1,-31.8],[-4.9,1.9,-36.3]);
//# 1_2实验桌 noui
put('paipai',5.9,-37.5,Math.PI); put('tangtuan',4.6,-37.7,Math.PI*.7); put('hanhan',7.0,-37.3,-Math.PI*.8); step(20); cam([3.4,3.1,-35.6],[6.3,2.0,-38.9]);
//# 1_3桌面近看 noui
put('paipai',0,-41,Math.PI); put('tangtuan',1,-41,Math.PI); put('hanhan',-1,-41,0); step(5); cam([6.9,2.85,-37.4],[6.15,2.1,-38.5]);
//# 1_6望远镜 noui
put('hanhan',-24.9,-10.2,-1.9,.2); put('tangtuan',-23.8,-10.6,-1.9,.2); put('paipai',-24.2,-11.4,-1.9,.2); step(20); cam([-24.3,2.1,-7.0],[-26.2,.8,-10.0]);
//# 1_7鸟窝 noui
cam([19.5,2.75,-1.5],[20.7,2.2,-2.62]);
//# 1_8树洞 noui
x.side.hole.scale.setScalar(1); put('paipai',-8.9,-36.2,Math.PI*.7); put('hanhan',-8.6,-37.0,Math.PI*.7); put('tangtuan',-1,-41,0); step(20); cam([-7.2,2.45,-36.9],[-5.95,1.8,-38.42]);
//# z窝 noui
cam([20.0,2.75,-2.0],[20.75,2.2,-2.65]);
//# z镜 noui
cam([-24.9,1.5,-7.9],[-26.1,.3,-9.6]);
//# y1 noui
delete Q.camOverride; put('hanhan',0,8,Math.PI); step(30); cam([1.5,2.6,12.5],[0,1.2,2]);
//# y2 noui
put('hanhan',0,-24,Math.PI); step(30); cam([1.6,3.4,-19.5],[0,2.2,-29]);
//# y3 noui
put('hanhan',0,-47,Math.PI); step(30); cam([.8,3.6,-43],[0,.8,-54]);
//# y4 noui
cam([7.5,3.0,-56],[-10,-3,-66]);
//# y5 noui
put('hanhan',0,-80,Math.PI); step(30); cam([1.5,3.4,-75.5],[0,2.4,-86]);
//# y6 noui
put('hanhan',0,-12,Math.PI); step(30); cam([1.6,2.4,-7.5],[-1.5,1.4,-16]);
