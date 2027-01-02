"""Local web interface: task box, URL, provider, Run, result and snapshot."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse

PAGE = """<!doctype html><html><head><meta charset=utf-8>
<title>CLI By Meta Levity</title>
<style>
*{box-sizing:border-box}body{font-family:sans-serif;margin:0;line-height:1.6;background:#f6f6f6}
header{padding:14px 20px;background:#fff;border-bottom:1px solid #ddd}
header h1{margin:0;font-size:22px}
main{display:grid;grid-template-columns:320px 1fr 1fr;gap:16px;padding:16px;align-items:start}
section{overflow-wrap:anywhere;word-break:break-word;background:#fff;border:1px solid #ddd;border-radius:10px;padding:16px;min-height:200px}
section h2{margin-top:0;font-size:17px}.box{border:1px solid #ddd;border-radius:8px;padding:10px;margin:10px 0}.ok{background:#eef9ee}.bad{background:#fdeeee}.data{background:#f4f7ff;white-space:pre-wrap}
textarea,input,select{width:100%;margin:6px 0 14px;padding:8px}
button{width:100%;padding:10px;font-size:16px;cursor:pointer}
img{max-width:100%;border:1px solid #ddd}
@media(max-width:900px){main{grid-template-columns:1fr}}
</style></head><body>
<header><h1>CLI By Meta Levity</h1></header>
<main>
<section><h2>Kaam</h2>
<label>Task</label>
<textarea id=task rows=5>Open Wikipedia, read the page title and first heading, take a snapshot, and report the title, heading, and snapshot path. Do not click anything else.</textarea>
<label>URL (khali chhodo to system khud chune ga)</label>
<input id=url placeholder="https://... (optional)">
<label>Provider</label>
<select id=provider><option>gemini</option><option>mock</option><option>openai</option></select>
<button onclick=run()>Run</button><button onclick=takeover()>Take Over (main kaam karunga)</button><button onclick=handover()>Hand Over (system kaam kare)</button><p id=mode>Mode: System</p><p>Browser khula rahega. Tum usi window mein kaam kar sakte ho, fir naya prompt do, system wahi se aage karega.</p></section>
<section><h2>Report</h2><div id=out><p>Run dabao, report yahan aayega.</p></div></section>
<section><h2>Photo</h2><img id=snap></section>
</main>
<script>
function esc(t){return String(t??'').replaceAll('&','&amp;').replaceAll('<','&lt;')}
function report(d,sec){
 let ok=(d.results||[]).filter(r=>r.success), bad=(d.results||[]).filter(r=>!r.success);
 let h='<div class="box '+(d.status==='succeeded'?'ok':'bad')+'"><h3>'+(d.status==='succeeded'?'Kaam ho gaya':'Kaam nahi hua')+'</h3>';
 h+='<b>Time:</b> '+sec+' second &nbsp; <b>Provider:</b> '+esc(d.provider)+' &nbsp; <b>Step:</b> '+esc(d.steps_executed)+'</div>';
 h+='<h4>Result</h4>';
 ok.forEach(r=>{ h+='<div class="box ok">'+esc(r.action)+' — ho gaya';
  if(r.data&&r.data.title) h+='<br><b>Title:</b> '+esc(String(r.data.title).slice(0,120));
  if(r.data&&r.data.url) h+='<br><b>Page:</b> '+esc(String(r.data.url).slice(0,120));
  h+='</div>'; });
 let texts=(d.results||[]).filter(r=>r.data&&r.data.text&&r.action!=='links');
 if(texts.length){ h+='<h4>Page par mila</h4><div class="box data">'+esc(texts[texts.length-1].data.text).split(String.fromCharCode(10)).filter(x=>x.length>3&&x.length<160).slice(0,15).join('<br>')+'</div>'; }
 if(bad.length||d.error){ h+='<h4>Problem</h4>';
  bad.forEach(r=>{ h+='<div class="box bad">'+esc(r.action)+' — nahi hua</div>'; });
  if(d.error) h+='<div class="box bad">'+esc(d.error).slice(0,200)+'</div>'; }
 return h;
}
function takeover(){document.getElementById('mode').textContent='Mode: Tum kaam kar rahe ho, browser khula hai';}
function handover(){document.getElementById('mode').textContent='Mode: System, naya prompt do aur Run dabao';}
async function run(){
 const out=document.getElementById('out'),snap=document.getElementById('snap'),task=document.getElementById('task'),url=document.getElementById('url'),provider=document.getElementById('provider');
 out.innerHTML='<p>Chal raha hai...</p>'; const t0=Date.now(); snap.removeAttribute('src');
 const r=await fetch('/run',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({task:task.value,url:url.value,provider:provider.value})});
 const d=await r.json(); out.innerHTML=report(d,Math.round((Date.now()-t0)/1000));
 const s=(d.results||[]).find(x=>x.data&&x.data.snapshot_path);
 if(s) snap.src='/'+s.data.snapshot_path.split(String.fromCharCode(92)).join('/');
}
</script></body></html>"""


def run_task(task, url, provider_name):
    import threading
    box = {}
    def work():
        try:
            box["result"] = _run_task(task, url, provider_name)
        except Exception as exc:
            box["result"] = {"status": "failed", "error": str(exc)}
    t = threading.Thread(target=work, daemon=True); t.start(); t.join()
    return box.get("result", {"status": "failed", "error": "no result"})

def _run_task(task, url, provider_name):
    from .orchestrator import TaskOrchestrator
    from .providers.gemini_adapter import GeminiProviderAdapter
    from .providers.mock_adapter import MockProviderAdapter
    from .providers.openai_adapter import OpenAIProviderAdapter

    providers = {"mock": MockProviderAdapter, "gemini": GeminiProviderAdapter, "openai": OpenAIProviderAdapter}
    orch = TaskOrchestrator(provider=providers[provider_name](), headless=False, keep_open=True)
    return orch.run(request_text=task, target_url=url)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            body = PAGE.encode()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body))); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)
        elif path.startswith("/snapshots/"):
            f = Path(path.lstrip("/"))
            if f.exists() and f.suffix == ".png":
                body = f.read_bytes()
                self.send_response(200); self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
            else:
                self.send_response(404); self.end_headers()
        else:
            self.send_response(404); self.end_headers()

    def do_POST(self):
        if urlparse(self.path).path != "/run":
            self.send_response(404); self.end_headers(); return
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        try:
            result = run_task(data.get("task", ""), data.get("url", ""), data.get("provider", "mock"))
        except Exception as exc:
            result = {"status": "failed", "error": str(exc)}
        body = json.dumps(result).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def log_message(self, *args):
        pass


def serve(port=8766):
    print(f"Web interface: http://127.0.0.1:{port}")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()
