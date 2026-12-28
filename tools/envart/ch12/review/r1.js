const cam=(p,t)=>{ g.ui.clearLines(); Q.camOverride={pos:p,look:t}; step(3); };
//# 1_1木料堆 noui
put('tangtuan',-3.6,-34.2,Math.PI*.8); put('hanhan',-2.4,-35.6,-Math.PI/2); put('paipai',-2.0,-34.4,-Math.PI/2); step(20); cam([-1.6,3.1,-31.8],[-4.9,1.9,-36.3]);
//# 1_2实验桌 noui
put('paipai',5.9,-37.5,Math.PI); put('tangtuan',4.6,-37.7,Math.PI*.7); put('hanhan',7.0,-37.3,-Math.PI*.8); step(20); cam([3.4,3.1,-35.6],[6.3,2.0,-38.9]);
//# 1_3桌面近看 noui
put('paipai',0,-41,Math.PI); put('tangtuan',1,-41,Math.PI); put('hanhan',-1,-41,0); step(5); cam([6.9,2.85,-37.4],[6.15,2.1,-38.5]);
//# 1_5松果 noui
cam([-3.2,2.9,-44.9],[-4.3,2.3,-46.5]);
//# 1_6望远镜 noui
put('hanhan',-24.9,-10.2,-1.9,.2); put('tangtuan',-23.8,-10.6,-1.9,.2); put('paipai',-24.2,-11.4,-1.9,.2); step(20); cam([-24.3,2.1,-7.0],[-26.2,.8,-10.0]);
//# 1_7鸟窝 noui
cam([19.5,2.75,-1.5],[20.7,2.2,-2.62]);
//# 1_8树洞 noui
x.side.hole.scale.setScalar(1); put('paipai',-8.9,-36.2,Math.PI*.7); put('hanhan',-8.6,-37.0,Math.PI*.7); put('tangtuan',-1,-41,0); step(20); cam([-7.2,2.45,-36.9],[-5.95,1.8,-38.42]);
//# 1_4滚木 noui
delete Q.camOverride; put('tangtuan',7.7,-41,Math.PI,1.6); put('hanhan',6.4,-40.6,Math.PI,1.6); put('paipai',5.4,-40.4,Math.PI,1.6); x.s.winch=2; x.s.weight=2; x.wood=2; step(3); tap('Digit2'); go(7.7,-40.6,.4); tap('KeyE'); step(150); g.ui.clearLines(); step(2); return [x.s.weight,x.s.seg,document.getElementById('objective').innerText];
