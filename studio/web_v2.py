#!/usr/bin/env python3
"""Local-only QM Voice Studio host interface. Standard library only."""
import argparse
import base64
import binascii
import io
import tempfile
import wave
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
<div class="panel"><h2>Voice library</h2><label for="root">Voice root (relative to workspace, or absolute inside workspace)</label><div class="row"><input id="root" class="grow" value="voices/telugu"><button id="refresh">Refresh voices</button></div><p id="library" class="sub" role="status"></p><small>New profiles: reference.wav and reference.txt in any nested directory. Existing legacy reference filenames are supported.</small><details style="margin-top:18px" id="manager"><summary style="cursor:pointer;font-weight:600">Manage voice profiles</summary><div class="row" style="margin-top:12px"><select id="existing" class="grow" aria-label="Existing voice"></select><button id="loadVoice" type="button">Load profile</button><button id="newVoice" type="button">New profile</button></div><label for="profilePath">Profile path relative to voice root</label><input id="profilePath" placeholder="people/my_narrator/energetic"><label for="refFile">Reference WAV (24 kHz, mono, 16-bit PCM; around 10 seconds)</label><input id="refFile" type="file" accept=".wav,audio/wav"><small>Leave the file empty when updating only the transcript. New profiles require a WAV.</small><audio id="managerAudio" controls preload="none" hidden></audio><label for="refText">Exact reference transcript</label><textarea id="refText" placeholder="Enter the words spoken in the reference recording"></textarea><label><input id="replaceVoice" style="width:auto" type="checkbox"> Allow updating an existing profile (backup first)</label><label><input id="rights" style="width:auto" type="checkbox"> I have permission to use this recording for voice cloning and my intended output.</label><div class="row"><button id="saveVoice" class="primary" type="button">Save voice profile</button><span id="voiceState" role="status" class="sub"></span></div><small>Profile management writes only inside the workspace voices/ directory. Existing references are backed up under studio/voice_backups/.</small></details></div>
<div class="row"><h2 class="grow">Narration sections</h2><button id="add">+ Add section</button></div><div id="sections"></div>
<div class="panel"><div class="row"><button id="generate" class="primary">Generate narration</button><span id="state" role="status" class="sub">Ready</span></div><pre id="log" hidden></pre><div id="result" hidden><audio id="output" controls preload="metadata"></audio><a id="download" download>Download WAV</a> · <span id="location" class="sub"></span></div></div>
</main><script>
const $=id=>document.getElementById(id);let voices=[],activeRoot='',busy=false;const sections=$('sections');
async function api(url,opts){const r=await fetch(url,opts);const d=await r.json();if(!r.ok)throw Error(d.error||'Request failed');return d;}
function showError(e){$('state').textContent=e.message;$('state').className='error';}
function updateSelect(s){const old=s.value;s.replaceChildren();for(const v of voices){let o=new Option(v,v);s.add(o)}if(voices.includes(old))s.value=old;else if(voices.includes('male'))s.value='male';}
function renumber(){[...sections.children].forEach((el,i)=>{el.querySelector('h2').textContent='Section '+(i+1);el.querySelector('.remove').disabled=sections.children.length===1;});}
function addSection(){const el=document.createElement('div');el.className='section';el.innerHTML=`<div class="row"><h2 class="grow"></h2><button class="remove" type="button">Remove</button></div><label>Voice profile</label><div class="row"><select class="voice grow" aria-label="Voice profile"></select><button class="preview" type="button">Preview reference</button></div><audio class="reference" controls preload="none" hidden></audio><label>Narration text</label><textarea class="text" lang="te" aria-label="Narration text" placeholder="Paste Telugu narration here"></textarea><div class="controls"><div><label>Speed (0.75–1.25)</label><input class="speed" type="number" min="0.75" max="1.25" step="0.05" value="1.00"></div><div><label>Volume (dB)</label><input class="volume" type="number" min="-12" max="6" step="1" value="0"></div><div><label>Pause after (ms)</label><input class="pause" type="number" min="0" max="10000" step="1" value="0"></div><div><label>Quality</label><select class="mode"><option value="fast">Fast · 16 steps</option><option value="quality">Quality · 32 steps</option></select></div></div><label>Delivery preset (speed and pause only)</label><select class="preset"><option value="">Custom</option><option value="1.15,300">Energetic opening</option><option value="1,400">Neutral</option><option value="0.9,500">Educational</option><option value="0.85,600">Calm</option><option value="0.9,900">Suspenseful pacing</option></select>`;const q=s=>el.querySelector(s);updateSelect(q('.voice'));q('.remove').onclick=()=>{el.remove();renumber()};q('.preset').onchange=()=>{if(q('.preset').value){const [s,p]=q('.preset').value.split(',');q('.speed').value=s;q('.pause').value=p}};q('.preview').onclick=()=>{if(!q('.voice').value)return;const a=q('.reference');a.hidden=false;a.src='/api/reference?'+new URLSearchParams({root:activeRoot,voice:q('.voice').value});a.play().catch(()=>{});};q('.voice').onchange=()=>{q('.reference').pause();q('.reference').hidden=true;};sections.append(el);renumber();}
async function refresh(){try{const d=await api('/api/voices?'+new URLSearchParams({root:$('root').value}));voices=d.voices;activeRoot=d.root;$('root').value=d.root;$('library').textContent=voices.length+' voice profiles found';updateSelect($('existing'));for(const el of sections.children){updateSelect(el.querySelector('.voice'));el.querySelector('.reference').pause();el.querySelector('.reference').hidden=true;}}catch(e){$('library').textContent=e.message;voices=[];activeRoot='';updateSelect($('existing'));for(const el of sections.children)updateSelect(el.querySelector('.voice'));}}
function managerStatus(text,error=false){$('voiceState').textContent=text;$('voiceState').className=error?'error':'sub';}
function clearManager(){ $('profilePath').value='';$('refFile').value='';$('refText').value='';$('replaceVoice').checked=false;$('rights').checked=false;$('managerAudio').pause();$('managerAudio').hidden=true;managerStatus('');}
function currentRoot(){if(!activeRoot||$('root').value!==activeRoot)throw Error('Refresh the voice library first');return activeRoot;}
$('newVoice').onclick=clearManager;
$('loadVoice').onclick=async()=>{try{const root=currentRoot(),voice=$('existing').value;if(!voice)throw Error('Select a profile');const d=await api('/api/profile?'+new URLSearchParams({root,voice}));clearManager();$('profilePath').value=voice;$('refText').value=d.transcript;$('managerAudio').src='/api/reference?'+new URLSearchParams({root,voice});$('managerAudio').hidden=false;managerStatus('Loaded '+voice);}catch(e){managerStatus(e.message,true);}};
let savingVoice=false;
$('saveVoice').onclick=async()=>{if(savingVoice)return;try{const root=currentRoot();if(busy)throw Error('Finish the narration job first');if(!$('rights').checked)throw Error('Confirm permission to use the reference');const voice=$('profilePath').value.trim(),transcript=$('refText').value.trim(),file=$('refFile').files[0];if(!voice||!transcript)throw Error('Enter a profile path and transcript');if(file&&file.size>8000000)throw Error('WAV must be no larger than 8 MB');savingVoice=true;$('saveVoice').disabled=true;managerStatus('Saving…');let wav=null;if(file){const bytes=new Uint8Array(await file.arrayBuffer());let raw='';for(let i=0;i<bytes.length;i+=16384)raw+=String.fromCharCode(...bytes.subarray(i,i+16384));wav=btoa(raw);}const d=await api('/api/profiles',{method:'POST',headers:{'Content-Type':'application/json','X-QM-Local':'1'},body:JSON.stringify({root,voice,transcript,wav,replace:$('replaceVoice').checked,permission:true})});await refresh();$('existing').value=d.voice;$('refFile').value='';$('replaceVoice').checked=false;$('rights').checked=false;$('managerAudio').src='/api/reference?'+new URLSearchParams({root,voice:d.voice});$('managerAudio').hidden=false;managerStatus('Saved '+d.voice+' · '+d.duration.toFixed(2)+' sec'+(d.backup?' · backup saved':''));}catch(e){managerStatus(e.message,true);}finally{savingVoice=false;$('saveVoice').disabled=false;}};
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

    def profile_details(self, root, voice):
        wav = self.profile(root, voice)
        folder = within(root / voice, root)
        return {'voice': voice, 'transcript': within(folder / 'reference.txt', root).read_text(encoding='utf-8'), 'file': wav.name}

    @staticmethod
    def validate_wav(raw):
        try:
            with wave.open(io.BytesIO(raw), 'rb') as w:
                if (w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getcomptype()) != (1, 2, 24000, 'NONE'):
                    raise ValueError('Use 24 kHz mono 16-bit PCM WAV')
                n = w.getnframes()
                if not 1 <= n <= 30 * 24000:
                    raise ValueError('Reference WAV must be 1 sample to 30 seconds; around 10 seconds is recommended')
                frames = w.readframes(n)
                if len(frames) != n * 2:
                    raise ValueError('Truncated WAV recording')
                if not any(frames):
                    raise ValueError('Reference WAV is silent')
                return n / 24000
        except (wave.Error, EOFError) as e:
            raise ValueError('Invalid PCM WAV recording') from e

    def save_profile(self, data):
        root = self.root(data['root'])
        library = self.workspace / 'voices'
        if not root.is_relative_to(library) or library.resolve() != library:
            raise ValueError('Profile management is restricted to workspace voices/')
        voice = data['voice']
        if not isinstance(voice, str) or not 1 <= len(voice) <= 240 or any(not v or v in ('.','..') or v.startswith('.') or len(v)>100 or not all(c.isalnum() or c in ' _-.' for c in v) for v in voice.split('/')):
            raise ValueError('Use nested names containing letters, numbers, spaces, dots, underscores or hyphens')
        folder = root / voice
        if folder.resolve() != folder or not folder.is_relative_to(root):
            raise ValueError('Symbolic links are not supported for profile changes')
        transcript = data['transcript']
        if not isinstance(transcript, str) or not 1 <= len(transcript.strip()) <= 10000:
            raise ValueError('Enter a reference transcript (1–10000 characters)')
        if data.get('permission') is not True:
            raise ValueError('Confirm permission to use the recording')
        encoded = data.get('wav')
        raw = None
        if encoded is not None:
            if not isinstance(encoded,str) or len(encoded)>10_700_000:
                raise ValueError('WAV is too large')
            try: raw = base64.b64decode(encoded, validate=True)
            except (ValueError,binascii.Error) as e: raise ValueError('Invalid WAV upload') from e
            if len(raw)>8_000_000: raise ValueError('WAV is too large')
            duration = self.validate_wav(raw)
        with self.lock:
            if self.active is not None:
                raise RuntimeError('Finish the narration job before editing profiles')
            txt, wav = folder/'reference.txt', folder/'reference.wav'
            legacy = folder/(folder.name+'_reference.wav')
            candidates = list(dict.fromkeys((txt,wav,legacy)))
            for target in candidates:
                if target.is_symlink() or (target.exists() and not target.is_file()):
                    raise ValueError('Invalid existing reference file')
            existing = [target for target in candidates if target.is_file()]
            if existing and data.get('replace') is not True:
                raise RuntimeError('Profile already exists; confirm update to replace it')
            if raw is None:
                source = wav if wav.is_file() else legacy
                if not source.is_file(): raise ValueError('New profile requires a WAV recording')
                duration = self.validate_wav(source.read_bytes())
            backup = None
            if existing:
                backup = within(self.workspace/'studio/voice_backups'/uuid4().hex, self.workspace)
                backup.mkdir(parents=True, exist_ok=False)
                for target in existing: shutil.copy2(target,backup/target.name)
                (backup/'profile.json').write_text(json.dumps({'root':str(root.relative_to(self.workspace)), 'voice':voice},ensure_ascii=False),encoding='utf-8')
            folder.mkdir(parents=True, exist_ok=True)
            updates = [(txt,transcript.strip().encode('utf-8'))]
            if raw is not None: updates.append((wav,raw))
            staged = []
            changed = []
            try:
                for target, content in updates:
                    with tempfile.NamedTemporaryFile(dir=folder,delete=False) as tmp:
                        staged.append((Path(tmp.name),target))
                        tmp.write(content)
                    os.chmod(staged[-1][0],0o644)
                for temp,target in staged:
                    os.replace(temp,target)
                    changed.append(target)
            except Exception:
                for target in changed:
                    original = backup/target.name if backup else None
                    if original and original.is_file(): shutil.copy2(original,target)
                    else: target.unlink(missing_ok=True)
                raise
            finally:
                for temp,_ in staged: temp.unlink(missing_ok=True)
        return {'voice':voice,'duration':duration,'backup':str(backup.relative_to(self.workspace)) if backup else None}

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
            status='completed'
        except Exception as e:
            append('\nERROR: '+str(e)+'\n')
            status='failed'
        finally:
            with self.lock:
                self.jobs[ident]['status']=status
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
                if url.path == '/api/profile':
                    return self.json(200,app.profile_details(app.root(q['root'][0]),q['voice'][0]))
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
            if self.path not in ('/api/jobs','/api/profiles'): return self.json(404,{'error':'Not found'})
            try:
                n=int(self.headers.get('Content-Length','0'))
                limit=12_000_000 if self.path=='/api/profiles' else 4_000_000
                if not 0<n<=limit: raise ValueError('Invalid request size')
                data=json.loads(self.rfile.read(n))
                if self.path=='/api/profiles': return self.json(200,app.save_profile(data))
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
