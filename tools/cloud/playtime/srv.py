#!/usr/bin/env python3
"""量通关时间第一步：开一个会记台词时间的服务。用法：srv.py 端口 构建目录 记录文件
再用普通的整章通关测试去跑 http://localhost:端口/…，跑完用 calc.py 算。只在页面里插一小段记录脚本，不改游戏文件。"""
import http.server,sys,os
P,D,O=int(sys.argv[1]),sys.argv[2],sys.argv[3]; os.chdir(D)
J="""<script>(()=>{let o=null,last='',B=[];const w=(...a)=>{const r=o(...a);w.T=(w.T||0)+(window.__qhdFixedDt||1/30);try{const g=window.__qhd&&window.__qhd.game;if(!g)return r;const e=document.getElementById('say');const t=e&&!e.hidden?e.textContent.replace(/\\s+/g,' ').trim():'';if(t!==last){last=t;B.push([+w.T.toFixed(2),g.chapter||'ch1',t])}w.n=(w.n||0)+1;if(w.n%600===0)B.push([+w.T.toFixed(2),g.chapter||'ch1','#'+(window.__qhdFixedDt||0)])}catch{}return r};
Object.defineProperty(window,'__qhdStep',{configurable:true,get(){return o&&w},set(f){o=f}});setInterval(()=>{if(B.length){const b=B;B=[];fetch('/__rec',{method:'POST',body:JSON.stringify(b)})}},500)})()</script>"""
class H(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a): pass
  def end_headers(s): s.send_header('Cache-Control','no-store'); super().end_headers()
  def do_POST(s):
    b=s.rfile.read(int(s.headers['Content-Length'])); open(O,'ab').write(b+b'\n'); s.send_response(204); s.end_headers()
  def do_GET(s):
    if s.path.split('?')[0] in('/','/index.html'):
      b=open('index.html',encoding='utf-8').read().replace('<head>','<head>'+J,1).encode(); s.send_response(200); s.send_header('Content-Type','text/html; charset=utf-8'); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b); return
    super().do_GET()
http.server.ThreadingHTTPServer(('',P),H).serve_forever()
