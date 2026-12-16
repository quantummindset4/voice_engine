#!/usr/bin/env python3
"""Local-only QM Voice Studio host interface. Standard library only."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, urlencode
from uuid import uuid4

HTML = r'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>QM Voice Studio</title>
<style>
:root{color-scheme:dark;--bg:#10151d;--panel:#19212c;--line:#344252;--accent:#79e1cf;--muted:#aab8c8}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:#eef4f8;font:15px system-ui,sans-serif}main{max-width:1000px;margin:auto;padding:28px 20px 60px}h1{margin:0;font-size:29px}h2{font-size:18px;margin:0 0 12px}.sub,small{color:var(--muted)}.panel,.section{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px;margin:16px 0}.row{display:flex;gap:12px;align-items:center;flex-wrap:wrap}.row>*{min-width:0}.grow{flex:1}label{display:block;font-size:13px;color:var(--muted);margin:8px 0 5px}input,textarea,select,button{font:inherit;border:1px solid var(--line);border-radius:7px;background:#111923;color:#eef4f8;padding:9px}input,select,textarea{width:100%}textarea{min-height:105px;resize:vertical;line-height:1.6}button{cursor:pointer;width:auto}button.primary{background:var(--accent);color:#102323;font-weight:700;border:0}button:disabled{opacity:.5;cursor:not-allowed}.controls{display:grid;grid-template-columns:repeat(auto-fit,minmax(125px,1fr));gap:10px}audio{width:100%;height:38px;margin-top:8px}pre{white-space:pre-wrap;overflow-wrap:anywhere;max-height:260px;overflow:auto;background:#10151d;padding:12px;border-radius:8px;font-size:12px}a{color:var(--accent)}.error{color:#ffb2a8} .tag{color:var(--accent);font-size:13px}button:focus-visible,input:focus-visible,textarea:focus-visible,select:focus-visible{outline:2px solid var(--accent)}
</style><main><div class="row"><div class="grow"><h1>QM Voice Studio</h1><p class="sub">Telugu narration · IndicF5 · local Docker GPU engine</p></div><span class="tag">LOCAL WORKSPACE</span></div>
<div class="panel"><h2>Voice library</h2><label for="root">Voice root (relative to workspace, or absolute inside workspace)</label><div class="row"><input id="root" class="grow" value="voices/telugu"><button id="refresh">Refresh voices</button></div><p id="library" class="sub" role="status"></p><small>New profiles: reference.wav and reference.txt in any nested directory. Existing legacy reference filenames are supported.</small></div>
<div class="row"><h2 class="grow">Narration sections</h2><button id="add">+ Add section</button></div><div id="sections"></div>
<div class="panel"><div class="row"><button id="generate" class="primary">Generate narration</button><span id="state" role="status" class="sub">Ready</span></div><pre id="log" hidden></pre><div id="result" hidden><audio id="output" controls preload="metadata"></audio><a id="download" download>Download WAV</a> · <span id="location" class="sub"></span></div></div>
</main><script>
const $=id=>document.getElementById(id);let voices=[],activeRoot='',busy=false;const sections=$('sections');
async function api(url,opts){const r=await fetch(url,opts);const d=await r.json();if(!r.ok)throw Error(d.error||'Request failed');return d;}
function showError(e){$('state').textContent=e.message;$('state').className='error';}
function updateSelect(s){const old=s.value;s.replaceChildren();for(const v of voices){let o=new Option(v,v);s.add(o)}if(voices.includes(old))s.value=old;else if(voices.includes('male'))s.value='male';}
function renumber(){[...sections.children].forEach((el,i)=>{el.querySelector('h2').textContent='Section '+(i+1);el.querySelector('.remove').disabled=sections.children.length===1;});}
function addSection(){const el=document.createElement('div');el.className='section';el.innerHTML=`<div class="row"><h2 class="grow"></h2><button class="remove" type="button">Remove</button></div><label>Voice profile</label><div class="row"><select class="voice grow" aria-label="Voice profile"></select><button class="preview" type="button">Preview reference</button></div><audio class="reference" controls preload="none" hidden></audio><label>Narration text</label><textarea class="text" lang="te" aria-label="Narration text" placeholder="Paste Telugu narration here"></textarea><div class="controls"><div><label>Speed (0.75–1.25)</label><input class="speed" type="number" min="0.75" max="1.25" step="0.05" value="1.00"></div><div><label>Volume (dB)</label><input class="volume" type="number" min="-12" max="6" step="1" value="0"></div><div><label>Pause after (ms)</label><input class="pause" type="number" min="0" max="10000" step="1" value="0"></div><div><label>Quality</label><select class="mode"><option value="fast">Fast · 16 steps</option><option value="quality">Quality · 32 steps</option></select></div></div><label>Delivery preset (speed and pause only)</label><select class="preset"><option value="">Custom</option><option value="1.15,300">Energetic opening</option><option value="1,400">Neutral</option><option value="0.9,500">Educational</option><option value="0.85,600">Calm</option><option value="0.9,900">Suspenseful pacing</option></select>`;const q=s=>el.querySelector(s);updateSelect(q('.voice'));q('.remove').onclick=()=>{el.remove();renumber()};q('.preset').onchange=()=>{if(q('.preset').value){const [s,p]=q('.preset').value.split(',');q('.speed').value=s;q('.pause').value=p}};q('.preview').onclick=()=>{if(!q('.voice').value)return;const a=q('.reference');a.hidden=false;a.src='/api/reference?'+new URLSearchParams({root:activeRoot,voice:q('.voice').value});a.play().catch(()=>{});};q('.voice').onchange=()=>{q('.reference').pause();q('.reference').hidden=true;};sections.append(el);renumber();}
async function refresh(){try{const d=await api('/api/voices?'+new URLSearchParams({root:$('root').value}));voices=d.voices;activeRoot=d.root;$('root').value=d.root;$('library').textContent=voices.length+' voice profiles found';for(const el of sections.children){updateSelect(el.querySelector('.voice'));el.querySelector('.reference').pause();el.querySelector('.reference').hidden=true;}}catch(e){$('library').textContent=e.message;voices=[];activeRoot='';for(const el of sections.children)updateSelect(el.querySelector('.voice'));}}
$('refresh').onclick=refresh;$('add').onclick=addSection;addSection();refresh();
function readSections(){return [...sections.children].map(el=>{const q=s=>el.querySelector(s);for(const k of ['.speed','.volume','.pause'])if(!q(k).value||!q(k).checkValidity())throw Error('Check numeric section settings');if(!q('.voice').value||!q('.text').value.trim())throw Error('Each section needs a voice and text');return {voice:q('.voice').value,text:q('.text').value.trim(),speed:Number(q('.speed').value),volume_db:Number(q('.volume').value),pause_ms:Number(q('.pause').value),mode:q('.mode').value}})}
function setBusy(b){busy=b;$('generate').disabled=b;}
async function poll(id){try{const d=await api('/api/jobs/'+id);$('log').hidden=false;$('log').textContent=d.log;$('log').scrollTop=$('log').scrollHeight;$('state').textContent=d.status;if(d.status==='queued'||d.status==='running'){setTimeout(()=>poll(id),1000);return}setBusy(false);if(d.status==='completed'){$('result').hidden=false;$('output').src='/api/output/'+id;$('download').href='/api/output/'+id;$('download').download=id+'.wav';$('location').textContent=d.output;}else $('state').className='error';}catch(e){showError(e);setBusy(false);}}
$('generate').onclick=async()=>{if(busy)return;try{if(!activeRoot||$('root').value!==activeRoot)throw Error('Refresh the voice library first');const data={root:activeRoot,sections:readSections()};setBusy(true);$('result').hidden=true;$('output').pause();$('log').hidden=false;$('log').textContent='Submitting job…';$('state').className='sub';$('state').textContent='Starting';const d=await api('/api/jobs',{method:'POST',headers:{'Content-Type':'application/json','X-QM-Local':'1'},body:JSON.stringify(data)});poll(d.id)}catch(e){showError(e);setBusy(false);}};
</script></html>'''


def within(path, root):
    path = path.resolve()
    if not path.is_relative_to(root):
        raise ValueError('Path must stay inside the workspace')
    return path


class Studio:
    def __init__(self, workspace):
        self.workspace = workspace.resolve()
        self.jobs_dir = within(self.workspace / 'studio/jobs', self.workspace)
        self.output_dir = within(self.workspace / 'output/telugu', self.workspace)
        self.jobs_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.jobs = {}
        self.lock = threading.Lock()
        self.active = None

    def root(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError('Specify a voice root')
        p = within(self.workspace / value, self.workspace)
        if not p.is_dir():
            raise ValueError('Voice root does not exist')
        return p

    def profile(self, root, voice):
        if not isinstance(voice, str) or not voice or Path(voice).is_absolute():
            raise ValueError('Invalid voice profile')
        folder = within(root / voice, root)
        txt = within(folder / 'reference.txt', root)
        wav = within(folder / 'reference.wav', root)
        if not wav.is_file():
            wav = within(folder / (folder.name + '_reference.wav'), root)
        if not wav.is_file() or not txt.is_file() or not txt.read_text(encoding='utf-8').strip():
            raise ValueError('Incomplete voice profile: ' + voice)
        return wav

    def voices(self, root):
        found = []
        for txt in root.rglob('reference.txt'):
            name = txt.parent.relative_to(root).as_posix()
            try:
                self.profile(root, name)
                found.append(name)
            except (ValueError, OSError):
                pass
        return sorted(set(found))

    def container_path(self, path):
        return '/studio/' + within(path, self.workspace).relative_to(self.workspace).as_posix()

    def submit(self, data):
        root = self.root(data['root'])
        sections = data['sections']
        if not isinstance(sections, list) or not 1 <= len(sections) <= 100:
            raise ValueError('Provide 1–100 narration sections')
        clean = []
        for s in sections:
            voice, text = s['voice'], s['text']
            self.profile(root, voice)
            if not isinstance(text, str) or not text.strip() or len(text) > 20000:
                raise ValueError('Each section needs 1–20000 characters')
            speed, volume, pause = float(s['speed']), float(s['volume_db']), float(s['pause_ms'])
            mode = s['mode']
            if not (0.75 <= speed <= 1.25 and -12 <= volume <= 6 and 0 <= pause <= 10000 and pause.is_integer() and mode in ('fast','quality')):
                raise ValueError('Invalid section settings')
            clean.append(dict(voice=voice, text=text.strip(), speed=speed, volume_db=volume, pause_ms=int(pause), mode=mode))
        with self.lock:
            if self.active is not None:
                raise RuntimeError('A narration is already running')
            ident = uuid4().hex
            job = self.jobs_dir / (ident + '.json')
            output = self.output_dir / (ident + '.wav')
            job.write_text(json.dumps({'sections': clean}, ensure_ascii=False, indent=2), encoding='utf-8')
            self.jobs[ident] = dict(status='queued', log='', output=str(output.relative_to(self.workspace)))
            self.active = ident
        threading.Thread(target=self.run, args=(ident, root, job, output), daemon=True).start()
        return ident

    def run(self, ident, root, job, output):
        def update(**kw):
            with self.lock:
                self.jobs[ident].update(kw)
        def append(line):
            with self.lock:
                self.jobs[ident]['log'] = (self.jobs[ident]['log'] + line)[-60000:]
        update(status='running')
        try:
            cmd = ['docker','exec','qm-voice-telugu-gpu','/opt/indicf5/bin/python','-u','/studio/telugu/studio.py','--voices-root',self.container_path(root),'--job',self.container_path(job),'--output',self.container_path(output)]
            with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace') as proc:
                for line in proc.stdout:
                    append(line)
                code = proc.wait()
            if code or not output.is_file():
                raise RuntimeError(f'Engine failed (exit {code}). See log. If CUDA is unavailable, restart the GPU container before retrying.')
            update(status='completed')
        except Exception as e:
            append('\nERROR: '+str(e)+'\n')
            update(status='failed')
        finally:
            with self.lock:
                self.active = None


def make_handler(app, port):
    allowed_hosts = {f'127.0.0.1:{port}', f'localhost:{port}'}
    class Handler(BaseHTTPRequestHandler):
        def send_data(self, status, data, ctype):
            self.send_response(status)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            self.wfile.write(data)
        def json(self, status, value):
            self.send_data(status, json.dumps(value, ensure_ascii=False).encode(), 'application/json; charset=utf-8')
        def audio(self, path):
            size = path.stat().st_size
            start, end = 0, size-1
            requested = self.headers.get('Range')
            if requested:
                m = re.fullmatch(r'bytes=(\d+)-(\d*)', requested)
                if not m or int(m[1]) >= size or (m[2] and int(m[2]) < int(m[1])):
                    self.send_response(416); self.send_header('Content-Range',f'bytes */{size}'); self.end_headers(); return
                start = int(m[1]); end = min(end, int(m[2])) if m[2] else end
            self.send_response(206 if requested else 200)
            self.send_header('Content-Type','audio/wav')
            self.send_header('Content-Length',str(end-start+1))
            self.send_header('Accept-Ranges','bytes')
            self.send_header('X-Content-Type-Options','nosniff')
            if requested: self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
            self.end_headers()
            with path.open('rb') as f:
                f.seek(start); remaining=end-start+1
                while remaining:
                    chunk=f.read(min(65536,remaining))
                    if not chunk: break
                    self.wfile.write(chunk); remaining-=len(chunk)
        def valid_host(self):
            return self.headers.get('Host') in allowed_hosts
        def do_GET(self):
            if not self.valid_host(): return self.json(403,{'error':'Local host only'})
            url = urlparse(self.path); q = parse_qs(url.query)
            try:
                if url.path == '/': return self.send_data(200,HTML.encode(),'text/html; charset=utf-8')
                if url.path == '/api/voices':
                    root = app.root(q.get('root',['voices/telugu'])[0]); return self.json(200,{'root':root.relative_to(app.workspace).as_posix(),'voices':app.voices(root)})
                if url.path == '/api/reference':
                    return self.audio(app.profile(app.root(q['root'][0]),q['voice'][0]))
                m = re.fullmatch(r'/api/(jobs|output)/([a-f0-9]{32})',url.path)
                if m:
                    kind,ident = m.groups()
                    with app.lock: data = dict(app.jobs.get(ident,{}))
                    if not data: return self.json(404,{'error':'Job not found'})
                    if kind=='jobs': return self.json(200,data)
                    if data['status']!='completed': return self.json(409,{'error':'Output not ready'})
                    return self.audio(within(app.workspace / data['output'],app.output_dir))
                return self.json(404,{'error':'Not found'})
            except (BrokenPipeError, ConnectionResetError): pass
            except (ValueError,KeyError,OSError) as e: self.json(400,{'error':str(e)})
        def do_POST(self):
            if not self.valid_host() or self.headers.get('X-QM-Local')!='1' or self.headers.get('Origin') not in {None,*(f'http://{h}' for h in allowed_hosts)}:
                return self.json(403,{'error':'Local application requests only'})
            if self.path!='/api/jobs': return self.json(404,{'error':'Not found'})
            try:
                n=int(self.headers.get('Content-Length','0'))
                if not 0<n<=4_000_000: raise ValueError('Invalid request size')
                data=json.loads(self.rfile.read(n))
                return self.json(202,{'id':app.submit(data)})
            except RuntimeError as e: self.json(409,{'error':str(e)})
            except (ValueError,KeyError,TypeError,OSError) as e: self.json(400,{'error':str(e)})
    return Handler


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace',type=Path,default=Path(__file__).resolve().parent.parent)
    parser.add_argument('--port',type=int,default=8765)
    args=parser.parse_args()
    if not (args.workspace/'telugu/studio.py').is_file():
        parser.error('Workspace must contain telugu/studio.py')
    if not shutil.which('docker'): parser.error('Docker CLI not found on host')
    app=Studio(args.workspace)
    server=ThreadingHTTPServer(('127.0.0.1',args.port),make_handler(app,args.port))
    print(f'QM Voice Studio: http://127.0.0.1:{args.port}',flush=True)
    print('Keep this terminal open. Press Ctrl+C to stop the web server when idle.',flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()

if __name__=='__main__': main()
