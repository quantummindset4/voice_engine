#!/usr/bin/env python3
"""QM Voice Studio container interface. Standard library HTTP and local FFmpeg."""
import argparse
import itertools
import http.client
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
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, urlencode
from uuid import uuid4

HTML = r'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>QM Voice Studio</title><link rel="icon" type="image/png" href="/favicon.png?v=2">
<style>
:root{color-scheme:dark;--bg:#10151d;--panel:#19212c;--line:#344252;--accent:#79e1cf;--muted:#aab8c8}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:#eef4f8;font:15px system-ui,sans-serif}main{max-width:1000px;margin:auto;padding:28px 20px 60px}h1{margin:0;font-size:29px}h2{font-size:18px;margin:0 0 12px}.sub,small{color:var(--muted)}.panel,.section{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px;margin:16px 0}.row{display:flex;gap:12px;align-items:center;flex-wrap:wrap}.row>*{min-width:0}.grow{flex:1}label{display:block;font-size:13px;color:var(--muted);margin:8px 0 5px}input,textarea,select,button{font:inherit;border:1px solid var(--line);border-radius:7px;background:#111923;color:#eef4f8;padding:9px}input,select,textarea{width:100%}textarea{min-height:105px;resize:vertical;line-height:1.6}button{cursor:pointer;width:auto}button.primary{background:var(--accent);color:#102323;font-weight:700;border:0}button:disabled{opacity:.5;cursor:not-allowed}.controls{display:grid;grid-template-columns:repeat(auto-fit,minmax(125px,1fr));gap:10px}audio{width:100%;height:38px;margin-top:8px}pre{white-space:pre-wrap;overflow-wrap:anywhere;max-height:260px;overflow:auto;background:#10151d;padding:12px;border-radius:8px;font-size:12px}a{color:var(--accent)}.error{color:#ffb2a8} .tag{color:var(--accent);font-size:13px}button:focus-visible,input:focus-visible,textarea:focus-visible,select:focus-visible{outline:2px solid var(--accent)}
</style></head><body><main><div class="row"><div class="grow"><h1>QM Voice Studio <small id="editionLabel">Bundle preview</small></h1><p class="sub" id="engineInfo">Telugu narration · IndicF5 · local Docker engine</p></div><span class="tag">LOCAL WORKSPACE</span><button id="qmExitStudio" type="button">Exit Studio</button></div>
<div class="panel"><label for="language">Voice library language</label><select id="language"><option value="telugu">Telugu · IndicF5</option><option value="english">English · Chatterbox Turbo</option></select><small>Choose the library to manage. In Mixed edition, choose the language of each narration section independently.</small></div><div class="panel"><h2>Voice library</h2><label for="root">Voice root (relative to workspace, or absolute inside workspace)</label><div class="row"><input id="root" class="grow" value="voices/telugu"><button id="refresh">Refresh voices</button></div><p id="library" class="sub" role="status"></p><small id="profileHint">New profiles: reference.wav and reference.txt in any nested directory. Existing legacy reference filenames are supported.</small><details style="margin-top:18px" id="manager"><summary style="cursor:pointer;font-weight:600">Manage voice profiles</summary><div class="row" style="margin-top:12px"><select id="existing" class="grow" aria-label="Existing voice"></select><button id="loadVoice" type="button">Load profile</button><button id="newVoice" type="button">New profile</button></div><label for="profilePath">Profile path relative to voice root</label><input id="profilePath" placeholder="people/my_narrator/energetic"><label for="refFile">Reference audio or video</label><input id="refFile" type="file" accept="audio/*,video/*,.mp3,.wav,.mp4,.m4a,.mkv,.webm,.mov,.flac,.ogg,.aac,.avi,.opus,.wma,.wmv,.m4v,.aiff,.caf,.ts,.3gp,.amr,.ape,.ac3,.eac3,.w64"><small>Up to 200 MB. Select a clean section with one speaker and no background music. Leave empty for transcript-only updates.</small><div class="controls"><div><label for="clipStart">Start time (seconds)</label><input id="clipStart" type="number" min="0" max="86400" step="0.01" value="0"></div><div><label for="clipDuration">Clip duration (seconds)</label><input id="clipDuration" type="number" min="1" max="30" step="0.01" value="10"></div></div><div class="row" style="margin-top:10px"><button id="prepareClip" type="button">Extract &amp; preview clip</button><span id="clipState" class="sub" role="status"></span></div><small>FFmpeg extracts the first audio track and converts to 24 kHz mono PCM WAV. Preview the exact extracted clip before writing its transcript.</small><audio id="managerAudio" controls preload="none" hidden></audio><label for="refText" id="transcriptLabel">Exact reference transcript</label><textarea id="refText" placeholder="Enter the exact words spoken in the extracted clip"></textarea><label><input id="replaceVoice" style="width:auto" type="checkbox"> Allow updating an existing profile (backup first)</label><label><input id="rights" style="width:auto" type="checkbox"> I have permission to use this recording for voice cloning and my intended output.</label><div class="row"><button id="saveVoice" class="primary" type="button">Save voice profile</button><span id="voiceState" role="status" class="sub"></span></div><small>Profile management writes only inside the workspace voices/ directory. Existing references are backed up under studio/voice_backups/.</small></details></div>
<div class="panel"><h2>Narration history</h2><div class="row"><select id="history" class="grow" aria-label="Saved narration jobs"></select><button id="refreshHistory">Refresh history</button><button id="openJob">Reopen script</button><button id="playJob">Play saved audio</button></div><p id="historyState" class="sub" role="status"></p><audio id="historyAudio" controls preload="none" hidden></audio><a id="historyDownload" download hidden>Download saved WAV</a><small>Generated jobs are saved locally. Older jobs may need the original voice root selected manually. Reopening replaces the current editor contents.</small></div>
<div class="row"><h2 class="grow">Narration sections</h2><button id="add">+ Add section</button></div><div id="sections"></div>
<div class="panel"><div class="row"><button id="generate" class="primary">Generate narration</button><span id="state" role="status" class="sub">Ready</span></div><pre id="log" hidden></pre><div id="result" hidden><audio id="output" controls preload="metadata"></audio><a id="download" download>Download WAV</a> · <span id="location" class="sub"></span></div></div>
</main><script>
const $=id=>document.getElementById(id);const edition=__QM_EDITION__, computeMode=__QM_DEVICE__, allowed=edition==='mixed'?['english','telugu']:[edition]; let voices=[],activeRoot='',activeLanguage='',language=allowed[0],busy=false,switching=false,refreshSerial=0;const sections=$('sections'), libraries={}; $('editionLabel').textContent=({english:'English',telugu:'Telugu',mixed:'Mixed English + Telugu'})[edition]; $('language').replaceChildren(...allowed.map(l=>new Option(l==='english'?'English · Chatterbox Turbo':'Telugu · IndicF5',l))); $('root').value='voices/'+language;
async function api(url,opts){const r=await fetch(url,opts);const d=await r.json();if(!r.ok)throw Error(d.error||'Request failed');return d;}
function showError(e){$('state').textContent=e.message;$('state').className='error';}
function updateSelect(s, items=voices){const old=s.value;s.replaceChildren(new Option('Select voice',''));for(const v of items)s.add(new Option(v,v));if(items.includes(old))s.value=old;else if(!old&&items.includes('male'))s.value='male';}
function sectionLanguage(el){return el.querySelector('.sectionLanguage').value;}
function updateSectionLibrary(el){const lib=libraries[sectionLanguage(el)];updateSelect(el.querySelector('.voice'),lib?lib.voices:[]);const a=el.querySelector('.reference');a.pause();a.hidden=true;}
async function loadLibrary(l,root){const d=await api('/api/voices?'+new URLSearchParams({language:l,root:root||'voices/'+l}));libraries[l]=d;return d;}
function renumber(){[...sections.children].forEach((el,i)=>{el.querySelector('h2').textContent='Section '+(i+1);el.querySelector('.remove').disabled=sections.children.length===1;});}
function addSection(initial=language){const el=document.createElement('div');el.className='section';el.innerHTML=`<div class="row"><h2 class="grow"></h2><button class="remove" type="button">Remove</button></div><div class="sectionLangRow"><label>Section language</label><select class="sectionLanguage"></select></div><label>Voice profile</label><div class="row"><select class="voice grow" aria-label="Voice profile"></select><button class="preview" type="button">Preview reference</button></div><audio class="reference" controls preload="none" hidden></audio><label>Narration text</label><textarea class="text" lang="te" aria-label="Narration text" placeholder="Paste Telugu narration here"></textarea><div class="expressions" hidden><small>Insert expression at cursor:</small><div class="row" style="gap:5px;margin:6px 0"></div></div><div class="controls"><div><label>Speed (0.75–1.25)</label><input class="speed" type="number" min="0.75" max="1.25" step="0.05" value="1.00"></div><div><label>Volume (dB)</label><input class="volume" type="number" min="-12" max="6" step="1" value="0"></div><div><label>Pause after (ms)</label><input class="pause" type="number" min="0" max="10000" step="1" value="0"></div><div><label class="modeLabel">Quality</label><select class="mode"><option value="fast">Fast · 16 steps</option><option value="quality">Quality · 32 steps</option></select></div></div><label>Delivery preset (speed and pause only)</label><select class="preset"><option value="">Custom</option><option value="1.15,300">Energetic opening</option><option value="1,400">Neutral</option><option value="0.9,500">Educational</option><option value="0.85,600">Calm</option><option value="0.9,900">Suspenseful pacing</option></select>`;const q=s=>el.querySelector(s);q('.sectionLanguage').replaceChildren(...allowed.map(l=>new Option(l==='english'?'English':'Telugu',l)));q('.sectionLanguage').value=initial;q('.sectionLangRow').hidden=edition!=='mixed';q('.sectionLanguage').onchange=()=>{q('.voice').value='';configureSection(el);updateSectionLibrary(el);};updateSectionLibrary(el);q('.remove').onclick=()=>{el.remove();renumber()};q('.preset').onchange=()=>{if(q('.preset').value){const [s,p]=q('.preset').value.split(',');q('.speed').value=s;q('.pause').value=p}};q('.preview').onclick=()=>{const l=sectionLanguage(el),lib=libraries[l];if(!q('.voice').value||!lib||switching)return;const a=q('.reference');a.hidden=false;a.src='/api/reference?'+new URLSearchParams({language:l,root:lib.root,voice:q('.voice').value});a.play().catch(()=>{});};q('.voice').onchange=()=>{q('.reference').pause();q('.reference').hidden=true;};configureSection(el);sections.append(el);renumber();}
function configureSection(el){
 const english=sectionLanguage(el)==='english', text=el.querySelector('.text'), mode=el.querySelector('.mode'), old=mode.value;
 text.lang=english?'en':'te';text.placeholder=english?'Paste English narration here':'Paste Telugu narration here';
 el.querySelector('.modeLabel').textContent=english?'Inference mode':'Quality';
 mode.replaceChildren(new Option(english?'Turbo (fixed)':'Fast · 16 steps','fast'));
 if(!english){mode.add(new Option('Quality · 32 steps','quality'));mode.value=old==='quality'?'quality':'fast';}
 mode.disabled=english;
 const panel=el.querySelector('.expressions'), row=panel.querySelector('.row');panel.hidden=!english;row.replaceChildren();
 if(english)for(const tag of ['laugh','chuckle','gasp','sigh','clear throat','cough','groan','sniff','shush']){
  const button=document.createElement('button');button.type='button';button.textContent='['+tag+']';button.onclick=()=>{
   const start=text.selectionStart,end=text.selectionEnd;
   const left=start>0&&!/\s/.test(text.value[start-1])?' ':'';
   const right=end<text.value.length&&/\s/.test(text.value[end])?'':' ';
   text.setRangeText(left+'['+tag+']'+right,start,end,'end');text.focus();
  };row.append(button);
 }
}
function languageLabels(){
 const english=language==='english';$('language').value=language;
 $('engineInfo').textContent=edition==='mixed'?'Mixed narration · independent language per section · local engines':english?'English narration · Chatterbox Turbo · local Docker engine':'Telugu narration · IndicF5 · local Docker engine';
 $('engineInfo').textContent+=' · '+computeMode.toUpperCase();
 $('profileHint').textContent=english?'New profiles: reference.wav; transcript optional. Nested directories and legacy WAV names are supported.':'New profiles: reference.wav and reference.txt in any nested directory. Existing legacy reference filenames are supported.';
 $('transcriptLabel').textContent=english?'Reference transcript (optional)':'Exact reference transcript (required)';
 $('refText').placeholder=english?'Optional notes: exact spoken words':'Enter the exact words spoken in the extracted clip';
}
function syncControls(){
 const locked=busy||switching||preparingClip||savingVoice;
 for(const id of ['language','root','refresh','openJob','generate'])$(id).disabled=locked;
 $('language').disabled=locked||allowed.length===1; $('add').disabled=locked;
}
function applyLibrary(d){
 libraries[d.language]=d;voices=d.voices;activeRoot=d.root;activeLanguage=d.language;$('root').value=d.root;
 $('library').textContent=voices.length+' voice profiles found';updateSelect($('existing'));
 for(const el of sections.children)if(sectionLanguage(el)===d.language)updateSectionLibrary(el);
}
async function refresh(){
 const serial=++refreshSerial,requested=language,root=$('root').value;
 try{const d=await api('/api/voices?'+new URLSearchParams({language:requested,root}));
 if(serial!==refreshSerial||requested!==language||root!==$('root').value)return;
 applyLibrary(d);
 }catch(e){if(serial!==refreshSerial||requested!==language)return;$('library').textContent=e.message;voices=[];activeRoot='';activeLanguage='';delete libraries[requested];updateSelect($('existing'));for(const el of sections.children)if(sectionLanguage(el)===requested)updateSectionLibrary(el);}
}
async function switchLanguage(next){
 if(next===language)return;
 if(busy||switching||preparingClip||savingVoice||!allowed.includes(next)){$('language').value=language;return;}
 switching=true;syncControls();++refreshSerial;
 try{const d=await loadLibrary(next,libraries[next]?.root);clearManager();language=next;languageLabels();applyLibrary(d);}
 catch(e){$('language').value=language;showError(e);}finally{switching=false;syncControls();}
}
function managerStatus(text,error=false){$('voiceState').textContent=text;$('voiceState').className=error?'error':'sub';}
function clearManager(){ invalidateClip();$('clipStart').value='0';$('clipDuration').value='10';$('profilePath').value='';$('refFile').value='';$('refText').value='';$('replaceVoice').checked=false;$('rights').checked=false;$('managerAudio').pause();$('managerAudio').hidden=true;managerStatus('');}
function currentRoot(){if(!activeRoot||activeLanguage!==language||$('root').value!==activeRoot)throw Error('Refresh the voice library first');return activeRoot;}
$('newVoice').onclick=clearManager;
$('loadVoice').onclick=async()=>{if(switching||busy||preparingClip||savingVoice)return;try{const root=currentRoot(),voice=$('existing').value,requested=language;if(!voice)throw Error('Select a profile');const d=await api('/api/profile?'+new URLSearchParams({language:requested,root,voice}));if(requested!==language||root!==activeRoot||switching)return;clearManager();$('profilePath').value=voice;$('refText').value=d.transcript;$('managerAudio').src='/api/reference?'+new URLSearchParams({language,root,voice});$('managerAudio').hidden=false;managerStatus('Loaded '+voice);}catch(e){managerStatus(e.message,true);}};
let savingVoice=false, preparingClip=false, preparedClip=null, clipURL=null, clipVersion=0;
function clipStatus(text,error=false){$('clipState').textContent=text;$('clipState').className=error?'error':'sub';}
function invalidateClip(){clipVersion++;preparedClip=null;const a=$('managerAudio');a.pause();a.removeAttribute('src');a.load();a.hidden=true;if(clipURL){URL.revokeObjectURL(clipURL);clipURL=null;}clipStatus('');}
for(const id of ['refFile','clipStart','clipDuration'])$(id).addEventListener(id==='refFile'?'change':'input',invalidateClip);
function clipControls(disabled){for(const id of ['prepareClip','saveVoice','refFile','clipStart','clipDuration','newVoice','loadVoice'])$(id).disabled=disabled;syncControls();}
$('prepareClip').onclick=async()=>{if(switching||preparingClip||savingVoice)return;try{const file=$('refFile').files[0];if(!file)throw Error('Choose an audio or video file first');if(file.size>200000000)throw Error('Source must be no larger than 200 MB');if(!file.size)throw Error('Source file is empty');if(busy)throw Error('Finish the narration job first');for(const id of ['clipStart','clipDuration'])if(!$(id).value||!$(id).checkValidity())throw Error('Check clip start and duration');invalidateClip();const version=clipVersion;preparingClip=true;clipControls(true);clipStatus('Uploading and extracting locally…');const q=new URLSearchParams({language,start:$('clipStart').value,duration:$('clipDuration').value});const r=await fetch('/api/clip?'+q,{method:'POST',headers:{'Content-Type':'application/octet-stream','X-QM-Local':'1'},body:file});if(!r.ok){const d=await r.json();throw Error(d.error||'Extraction failed');}const blob=await r.blob();if(version!==clipVersion)return;preparedClip=blob;clipURL=URL.createObjectURL(blob);$('managerAudio').src=clipURL;$('managerAudio').hidden=false;const duration=r.headers.get('X-Clip-Duration');clipStatus('Ready: '+duration+' seconds · '+(language==='english'?'listen to the extracted reference':'listen and enter the exact transcript'));}catch(e){clipStatus(e.message+' (If the file cannot be read, copy it to a readable local folder and reselect it.)',true);}finally{preparingClip=false;clipControls(false);}};
$('saveVoice').onclick=async()=>{if(switching||savingVoice)return;try{const root=currentRoot();if(busy)throw Error('Finish the narration job first');if(!$('rights').checked)throw Error('Confirm permission to use the reference');const voice=$('profilePath').value.trim(),transcript=$('refText').value.trim(),file=$('refFile').files[0];if(!voice||(language==='telugu'&&!transcript))throw Error(language==='telugu'?'Enter a profile path and transcript':'Enter a profile path');if(preparingClip)throw Error('Finish extracting the clip first');if(file&&!preparedClip)throw Error('Click Extract & preview clip first');savingVoice=true;clipControls(true);managerStatus('Saving…');let wav=null;if(file){const bytes=new Uint8Array(await preparedClip.arrayBuffer());let raw='';for(let i=0;i<bytes.length;i+=16384)raw+=String.fromCharCode(...bytes.subarray(i,i+16384));wav=btoa(raw);}const d=await api('/api/profiles',{method:'POST',headers:{'Content-Type':'application/json','X-QM-Local':'1'},body:JSON.stringify({language,root,voice,transcript,wav,replace:$('replaceVoice').checked,permission:true})});await refresh();$('existing').value=d.voice;invalidateClip();$('refFile').value='';$('replaceVoice').checked=false;$('rights').checked=false;$('managerAudio').src='/api/reference?'+new URLSearchParams({language,root,voice:d.voice});$('managerAudio').hidden=false;managerStatus('Saved '+d.voice+' · '+d.duration.toFixed(2)+' sec'+(d.backup?' · backup saved':''));}catch(e){managerStatus(e.message,true);}finally{savingVoice=false;clipControls(false);}};
$('refresh').onclick=refresh;$('add').onclick=()=>addSection();$('language').onchange=()=>switchLanguage($('language').value);languageLabels();addSection();switching=true;syncControls();Promise.allSettled(allowed.map(l=>loadLibrary(l))).then(results=>{if(libraries[language])applyLibrary(libraries[language]);for(const el of sections.children)updateSectionLibrary(el);for(const r of results)if(r.status==='rejected')showError(r.reason);}).finally(()=>{switching=false;syncControls();});
function readSections(){if($('root').value!==activeRoot)throw Error('Refresh the voice library first');return [...sections.children].map(el=>{const q=s=>el.querySelector(s),l=sectionLanguage(el),lib=libraries[l];for(const k of ['.speed','.volume','.pause'])if(!q(k).value||!q(k).checkValidity())throw Error('Check numeric section settings');if(!lib||!lib.voices.includes(q('.voice').value)||!q('.text').value.trim())throw Error('Each section needs a valid voice and text');return {language:l,root:lib.root,voice:q('.voice').value,text:q('.text').value.trim(),speed:Number(q('.speed').value),volume_db:Number(q('.volume').value),pause_ms:Number(q('.pause').value),mode:l==='english'?'fast':q('.mode').value}})}
function setBusy(b){busy=b;syncControls();}
let historyRows=[];
function historyStatus(t,error=false){$('historyState').textContent=t;$('historyState').className=error?'error':'sub';}
async function refreshHistory(){try{const old=$('history').value;const d=await api('/api/history?language=all');historyRows=d.jobs;$('history').replaceChildren();for(const j of historyRows){const label=new Date(j.modified*1000).toLocaleString()+' · '+({english:'English',telugu:'Telugu',mixed:'Mixed'})[j.language]+' · '+j.sections+' section(s) · '+j.status+' · '+j.id.slice(0,8);$('history').add(new Option(label,j.id));}if(historyRows.some(j=>j.id===old))$('history').value=old;historyStatus(historyRows.length+' saved narration jobs');}catch(e){historyStatus(e.message,true);}}
$('refreshHistory').onclick=refreshHistory;
$('openJob').onclick=async()=>{
 if(busy||switching||preparingClip||savingVoice)return;
 switching=true;syncControls();++refreshSerial;
 try{
  const id=$('history').value;if(!id)throw Error('Select a saved job');
  const d=await api('/api/history/'+id);
  if(!confirm('Replace the current narration editor with this saved script?'))return;
  const saved=d.sections.map(s=>({...s,language:s.language||d.language,root:s.root||d.root||'voices/'+(s.language||d.language)}));
  const nextLib={};for(const s of saved){if(!allowed.includes(s.language))throw Error('Language is not available');if(nextLib[s.language]&&nextLib[s.language].root!==s.root)throw Error('This job uses multiple roots for one language');if(!nextLib[s.language])nextLib[s.language]=await api('/api/voices?'+new URLSearchParams({language:s.language,root:s.root}));if(!nextLib[s.language].voices.includes(s.voice))throw Error('Missing voice profile: '+s.voice);}
  Object.assign(libraries,nextLib);clearManager();language=saved[0].language;languageLabels();sections.replaceChildren();applyLibrary(libraries[language]);
  for(const s of saved){addSection(s.language);const el=sections.lastElementChild;for(const [cls,k] of [['voice','voice'],['text','text'],['speed','speed'],['volume','volume_db'],['pause','pause_ms'],['mode','mode']])el.querySelector('.'+cls).value=k==='mode'&&s.language==='english'?'fast':s[k]??({speed:1,volume_db:0,pause_ms:0,mode:'fast'}[k]??'');}
  renumber();$('output').pause();$('result').hidden=true;$('log').hidden=true;$('state').textContent='Ready';$('state').className='sub';historyStatus('Reopened '+id.slice(0,8));
 }catch(e){historyStatus(e.message,true);}finally{switching=false;syncControls();}
};
$('playJob').onclick=()=>{try{const j=historyRows.find(x=>x.id===$('history').value);if(!j||j.status!=='completed')throw Error('No completed audio for this job');const u='/api/history-audio/'+j.id;const a=$('historyAudio');a.src=u;a.hidden=false;$('historyDownload').href=u;$('historyDownload').download=j.id+'.wav';$('historyDownload').hidden=false;a.play().catch(()=>{});historyStatus('Playing '+j.id.slice(0,8));}catch(e){historyStatus(e.message,true);}};
$('history').onchange=()=>{$('historyAudio').pause();$('historyAudio').hidden=true;$('historyDownload').hidden=true;};
refreshHistory();
async function poll(id){try{const d=await api('/api/jobs/'+id);$('log').hidden=false;$('log').textContent=d.log;$('log').scrollTop=$('log').scrollHeight;$('state').textContent=d.status;if(d.status==='queued'||d.status==='running'){setTimeout(()=>poll(id),1000);return}setBusy(false);if(d.status==='completed'){$('result').hidden=false;$('output').src='/api/output/'+id;$('download').href='/api/output/'+id;$('download').download=id+'.wav';$('location').textContent=d.output;}else $('state').className='error';refreshHistory();}catch(e){showError(e);setBusy(false);}}
$('generate').onclick=async()=>{if(busy||switching)return;if(preparingClip||savingVoice){showError(Error('Finish preparing or saving the voice profile first'));return;}try{const data={sections:readSections()};setBusy(true);$('result').hidden=true;$('output').pause();$('log').hidden=false;$('log').textContent='Submitting job…';$('state').className='sub';$('state').textContent='Starting';const d=await api('/api/jobs',{method:'POST',headers:{'Content-Type':'application/json','X-QM-Local':'1'},body:JSON.stringify(data)});poll(d.id)}catch(e){showError(e);setBusy(false);}};
</script><script>
document.getElementById('qmExitStudio').addEventListener('click', async function () {
    if (busy || preparingClip || savingVoice || switching) {
        alert('Studio is busy. Finish the current operation before exiting.');
        return;
    }
    if (!confirm('Exit QM Voice Studio? Unsaved editor changes will be lost.')) return;
    this.disabled = true;
    try {
        await api('/api/shutdown', {
            method: 'POST',
            headers: {'X-QM-Local':'1','Content-Type':'application/json'},
            body: '{}'
        });
        document.body.innerHTML = '<main><h1>QM Voice Studio</h1><p>Shutdown accepted. You may close this tab.</p><p>Use the desktop icon to start Studio again.</p></main>';
    } catch (error) {
        alert(error.message);
        this.disabled = false;
    }
});
</script></body></html>'''


def within(path, root):
    path = path.resolve()
    if not path.is_relative_to(root):
        raise ValueError('Path must stay inside the workspace')
    return path


ENGINES = {
    'telugu': ('qm-telugu', 8002),
    'english': ('qm-english', 8001),
}


def check_language(value):
    if not isinstance(value, str) or value not in ENGINES:
        raise ValueError('Language must be telugu or english')
    return value


class Studio:
    def __init__(self, workspace, edition, device):
        self.workspace = workspace.resolve()
        self.device = device
        self.edition = edition
        self.jobs_dir = within(self.workspace / 'studio/jobs', self.workspace)
        self.output_dirs = {
            language: within(self.workspace / 'output' / language, self.workspace)
            for language in ([*ENGINES, 'mixed'] if edition == 'mixed' else ENGINES)
        }
        self.jobs_dir.mkdir(parents=True, exist_ok=True)
        for directory in self.output_dirs.values():
            directory.mkdir(parents=True, exist_ok=True)
        self.jobs = {}
        self.lock = threading.Lock()
        self.active = None

    def root(self, value, language='telugu'):
        check_language(language)
        if not isinstance(value, str) or not value.strip():
            raise ValueError('Specify a voice root')
        p = within(self.workspace / value, self.workspace)
        if not p.is_dir():
            raise ValueError('Voice root does not exist')
        library = (self.workspace / 'voices' / language)
        if library.resolve() != library or not p.is_relative_to(library):
            raise ValueError('Voice root must be inside voices/' + language)
        return p

    def profile(self, root, voice, language='telugu'):
        check_language(language)
        if not isinstance(voice, str) or not voice or Path(voice).is_absolute():
            raise ValueError('Invalid voice profile')
        folder = within(root / voice, root)
        wav = within(folder / 'reference.wav', root)
        if not wav.is_file():
            wav = within(folder / (folder.name + '_reference.wav'), root)
        if not wav.is_file():
            raise ValueError('Incomplete voice profile: ' + voice)
        if language == 'telugu':
            txt = within(folder / 'reference.txt', root)
            if not txt.is_file() or not txt.read_text(encoding='utf-8').strip():
                raise ValueError('Incomplete voice profile: ' + voice)
        return wav

    def voices(self, root, language='telugu'):
        check_language(language)
        found = []
        if language == 'telugu':
            candidates = (p.parent for p in root.rglob('reference.txt'))
        else:
            candidates = (p.parent for p in root.rglob('*.wav')
                          if p.name in ('reference.wav', p.parent.name + '_reference.wav'))
        for folder in set(candidates):
            name = folder.relative_to(root).as_posix()
            try:
                self.profile(root, name, language)
                found.append(name)
            except (ValueError, OSError):
                pass
        return sorted(set(found))

    def profile_details(self, root, voice, language='telugu'):
        wav = self.profile(root, voice, language)
        folder = within(root / voice, root)
        txt = within(folder / 'reference.txt', root)
        return {'voice': voice, 'transcript': txt.read_text(encoding='utf-8') if txt.is_file() else '', 'file': wav.name, 'language': language}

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

    def extract_clip(self, stream, size, start, duration, language='telugu'):
        check_language(language)
        if not (0 < size <= 200_000_000):
            raise ValueError('Media upload must be 1 byte to 200 MB')
        if not (math.isfinite(start) and math.isfinite(duration) and 0 <= start <= 86400 and 1 <= duration <= 30):
            raise ValueError('Start must be 0–86400 seconds and duration 1–30 seconds')
        with self.lock:
            if self.active is not None:
                raise RuntimeError('Finish the narration job before extracting a clip')
        temp_root = within(self.workspace / 'studio', self.workspace)
        temp_root.mkdir(parents=True, exist_ok=True)
        # Seekable local files support MP4 with metadata at the end of the file.
        # No user-controlled filename, shell execution, or external URLs.
        with tempfile.TemporaryDirectory(prefix='clip_', dir=temp_root) as tmp:
            folder = Path(tmp)
            source, dest = folder/'source.media', folder/'clip.wav'
            with source.open('wb') as out:
                left = size
                while left:
                    data = stream.read(min(left, 1024*1024))
                    if not data:
                        raise ValueError('Incomplete media upload; reselect the file and retry')
                    out.write(data)
                    left -= len(data)
            formats = 'mov,mp3,wav,matroska,webm,flac,aac,ogg,avi,mpeg,mpegts,asf,ac3,eac3,aiff,amr,ape,au,flv,caf,w64'
            cmd = ['ffmpeg',
                   '-hide_banner','-loglevel','error','-nostdin','-n',
                   '-protocol_whitelist','file,pipe','-format_whitelist',formats,
                   '-ss',str(start),'-i',str(source),
                   '-t',str(duration),'-map','0:a:0','-vn','-sn','-dn',
                   '-ac','1','-ar','24000','-c:a','pcm_s16le','-map_metadata','-1',
                   str(dest)]
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            except subprocess.TimeoutExpired as e:
                raise RuntimeError('Audio extraction timed out. Try a shorter or smaller source.') from e
            if result.returncode or not dest.is_file():
                raise ValueError('FFmpeg could not extract an audio track. Check the file and clip start. ' + result.stderr[-600:].strip())
            raw = dest.read_bytes()
            actual = self.validate_wav(raw)
            if actual < 1:
                raise ValueError('Extracted audio is less than one second. Choose an earlier start or longer clip.')
            return raw, actual

    def save_profile(self, data):
        language = check_language(data.get('language', next(iter(ENGINES))))
        root = self.root(data['root'], language)
        library = self.workspace / 'voices'
        if not root.is_relative_to(library) or library.resolve() != library:
            raise ValueError('Profile management is restricted to workspace voices/')
        voice = data['voice']
        if not isinstance(voice, str) or not 1 <= len(voice) <= 240 or any(not v or v in ('.','..') or v.startswith('.') or len(v)>100 or not all(c.isalnum() or c in ' _-.' for c in v) for v in voice.split('/')):
            raise ValueError('Use nested names containing letters, numbers, spaces, dots, underscores or hyphens')
        folder = root / voice
        if folder.resolve() != folder or not folder.is_relative_to(root):
            raise ValueError('Symbolic links are not supported for profile changes')
        transcript = data.get('transcript', '')
        if not isinstance(transcript, str) or len(transcript.strip()) > 10000:
            raise ValueError('Reference transcript must be at most 10000 characters')
        if language == 'telugu' and not transcript.strip():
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
                if language == 'telugu':
                    duration = self.validate_wav(source.read_bytes())
                else:
                    # Existing English references can be stereo or have a
                    # different sample rate. Do not rewrite them just to edit text.
                    try:
                        with wave.open(str(source), 'rb') as w:
                            n, rate = w.getnframes(), w.getframerate()
                            if n < 1 or rate < 1:
                                raise ValueError('Empty reference WAV')
                            w.setpos(n - 1)
                            if len(w.readframes(1)) != w.getnchannels() * w.getsampwidth():
                                raise ValueError('Truncated reference WAV')
                            duration = n / rate
                    except (wave.Error, EOFError) as e:
                        raise ValueError('Cannot read existing PCM WAV; import a new clip') from e
            backup = None
            if existing:
                backup = within(self.workspace/'studio/voice_backups'/uuid4().hex, self.workspace)
                backup.mkdir(parents=True, exist_ok=False)
                for target in existing: shutil.copy2(target,backup/target.name)
                (backup/'profile.json').write_text(json.dumps({'root':str(root.relative_to(self.workspace)), 'voice':voice, 'language':language},ensure_ascii=False),encoding='utf-8')
            folder.mkdir(parents=True, exist_ok=True)
            updates = []
            if language == 'telugu' or transcript.strip() or txt.is_file():
                updates.append((txt,transcript.strip().encode('utf-8')))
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

    def engine_health(self, language):
        host, port = ENGINES[check_language(language)]
        conn = http.client.HTTPConnection(host, port, timeout=5)
        try:
            conn.request('GET', '/health')
            with conn.getresponse() as response:
                data = json.loads(response.read(65536))
                if response.status != 200 or data.get('language') != language or data.get('status') != 'ready' or data.get('api_version') != 1 or data.get('requested_device') != self.device:
                    raise RuntimeError(f'{language} engine health mismatch')
                return data
        finally:
            conn.close()

    def engine_groups(self, language, voice_root, items):
        # Keep existing language/root grouping and respect the tested API's 1 MiB limit.
        library = self.workspace / 'voices' / language
        root = self.root(voice_root, language)
        batch = []
        def encode(rows):
            return json.dumps({'sections': rows}, ensure_ascii=False).encode('utf-8')
        for section in items:
            folder = within(root / section['voice'], root)
            # Validate the reference again before sending a relative profile name.
            self.profile(root, section['voice'], language)
            item = {k: v for k, v in section.items() if k not in ('root', 'language')}
            item['voice'] = folder.relative_to(library).as_posix()
            if len(encode(batch + [item])) > 1024 * 1024:
                if not batch: raise ValueError('Section exceeds engine request limit')
                yield encode(batch)
                batch = []
            if len(encode([item])) > 1024 * 1024:
                raise ValueError('Section exceeds engine request limit')
            batch.append(item)
        if batch: yield encode(batch)

    def request_audio(self, language, body, output):
        host, port = ENGINES[check_language(language)]
        conn = http.client.HTTPConnection(host, port, timeout=1860)
        try:
            conn.request('POST', '/generate', body=body, headers={'Content-Type':'application/json'})
            with conn.getresponse() as response:
                if response.status != 200:
                    raw = response.read(4096)
                    try: detail = json.loads(raw).get('error', 'unknown error')
                    except (ValueError, AttributeError): detail = 'invalid error response'
                    raise RuntimeError(f'{language} engine HTTP {response.status}: {detail}')
                if response.getheader('Content-Type') != 'audio/wav':
                    raise ValueError('Unexpected engine response type')
                length = int(response.getheader('Content-Length', '0'))
                if not 0 < length <= 256 * 1024 * 1024:
                    raise ValueError('Invalid engine WAV length')
                with output.open('xb') as dest:
                    remaining = length
                    while remaining:
                        data = response.read(min(65536, remaining))
                        if not data: raise ValueError('Truncated engine response')
                        dest.write(data)
                        remaining -= len(data)
        finally:
            conn.close()

    def check_job_language(self, value):
        if not isinstance(value,str) or value not in self.output_dirs:
            raise ValueError('Job language unavailable in this edition')
        return value

    def submit(self, data):
        sections = data['sections']
        if not isinstance(sections, list) or not 1 <= len(sections) <= 100:
            raise ValueError('Provide 1–100 narration sections')
        clean = []
        with self.lock:
            if self.active is not None:
                raise RuntimeError('A narration is already running')
            for s in sections:
                if not isinstance(s,dict): raise ValueError('Invalid section')
                language = check_language(s['language'])
                root = self.root(s['root'], language)
                voice, text = s['voice'], s['text']
                self.profile(root, voice, language)
                if not isinstance(text, str) or not text.strip() or len(text) > 20000:
                    raise ValueError('Each section needs 1–20000 characters')
                speed, volume, pause = float(s['speed']), float(s['volume_db']), float(s['pause_ms'])
                mode = s['mode']
                if not (0.75 <= speed <= 1.25 and -12 <= volume <= 6 and 0 <= pause <= 10000 and pause.is_integer() and mode in ('fast','quality')):
                    raise ValueError('Invalid section settings')
                clean.append(dict(language=language,root=root.relative_to(self.workspace).as_posix(),voice=voice,text=text.strip(),speed=speed,volume_db=volume,pause_ms=int(pause),mode='fast' if language=='english' else mode))
            langs = {s['language'] for s in clean}
            language = next(iter(langs)) if len(langs)==1 else 'mixed'
            self.check_job_language(language)
            ident = uuid4().hex
            job = self.jobs_dir / (ident + '.json')
            output = self.output_dirs[language] / (ident + '.wav')
            job.write_text(json.dumps({'language': language, 'sections': clean}, ensure_ascii=False, indent=2), encoding='utf-8')
            self.jobs[ident] = dict(status='queued', log='', language=language, output=str(output.relative_to(self.workspace)))
            self.active = ident
        threading.Thread(target=self.run, args=(ident, None, job, output, language), daemon=False).start()
        return ident

    def history_detail(self, ident):
        if not re.fullmatch(r'[a-f0-9]{32}', ident):
            raise ValueError('Invalid job ID')
        path = within(self.jobs_dir / (ident + '.json'), self.jobs_dir)
        data = json.loads(path.read_text(encoding='utf-8'))
        sections = data['sections']
        if not isinstance(sections, list) or not 1 <= len(sections) <= 100 or any(not isinstance(s, dict) or not isinstance(s.get('voice'), str) or not isinstance(s.get('text'), str) for s in sections):
            raise ValueError('Invalid saved job')
        return {'id': ident, 'language': self.check_job_language(data.get('language', 'telugu')), 'root': data.get('root'), 'sections': sections}

    def history_audio(self, ident):
        detail = self.history_detail(ident)
        directory = self.output_dirs[detail['language']]
        path = within(directory / (ident + '.wav'), directory)
        with self.lock:
            live = self.jobs.get(ident, {}).get('status')
        if live is not None and live != 'completed':
            raise ValueError('Output not ready')
        if not path.is_file():
            raise ValueError('Saved audio not found')
        # Validate the WAV header and declared data length before serving older files.
        with wave.open(str(path), 'rb') as w:
            n = w.getnframes()
            if n < 1 or w.getnchannels() != 1 or w.getsampwidth() != 2 or w.getframerate() != 24000:
                raise ValueError('Invalid saved WAV')
            w.setpos(n-1)
            if len(w.readframes(1)) != 2:
                raise ValueError('Incomplete saved WAV')
        return path

    def history(self, language=None):
        if language is not None:
            self.check_job_language(language)
        result = []
        for path in sorted(self.jobs_dir.glob('*.json'), key=lambda p:p.stat().st_mtime, reverse=True):
            ident = path.stem
            try:
                d = self.history_detail(ident)
                if language is not None and d['language'] != language:
                    continue
                with self.lock:
                    status = self.jobs.get(ident, {}).get('status')
                if status is None or status == 'completed':
                    try:
                        self.history_audio(ident)
                        status = 'completed'
                    except (OSError, ValueError, wave.Error, EOFError):
                        status = 'no saved audio'
                result.append({'id':ident,'modified':path.stat().st_mtime,'sections':len(d['sections']),'status':status,'language':d['language']})
            except (OSError, ValueError, KeyError, TypeError):
                continue
        return result

    def run(self, ident, root, job, output, language='telugu'):
        def update(**kw):
            with self.lock:
                self.jobs[ident].update(kw)
        def append(line):
            with self.lock:
                self.jobs[ident]['log'] = (self.jobs[ident]['log'] + line)[-60000:]
        update(status='running')
        try:
            sections = json.loads(job.read_text(encoding='utf-8'))['sections']
            groups = itertools.groupby(sections,key=lambda s:(s['language'],s['root']))
            with tempfile.TemporaryDirectory(prefix='render_',dir=output.parent) as tmp:
                work=Path(tmp)
                parts=[]
                for i,((lang,voice_root),items) in enumerate(groups,1):
                    append(f'\nGroup {i}: {lang}\n')
                    for batch_no,body in enumerate(self.engine_groups(lang,voice_root,items),1):
                        part=work/f'group_{i}_{batch_no}.wav'
                        append(f'Sending {lang} batch {batch_no} to private engine API ({self.device})...\n')
                        self.request_audio(lang,body,part)
                        parts.append(part)
                        append(f'{lang} batch {batch_no} received.\n')
                combined=work/'combined.wav'
                with wave.open(str(combined),'wb') as dest:
                    dest.setparams((1,2,24000,0,'NONE','not compressed'))
                    for part in parts:
                        with wave.open(str(part),'rb') as src:
                            if (src.getnchannels(),src.getsampwidth(),src.getframerate(),src.getcomptype())!=(1,2,24000,'NONE') or src.getnframes()<1:
                                raise ValueError('Invalid engine audio format')
                            remaining=src.getnframes()
                            while remaining:
                                n=min(remaining,24000); frames=src.readframes(n)
                                if len(frames)!=n*2: raise ValueError('Truncated engine WAV')
                                dest.writeframesraw(frames); remaining-=n
                combined.replace(output)
            append('\nNARRATION COMPLETE\n')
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
    operation_lock = threading.Lock()
    operation_state = {'count': 0, 'closing': False}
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
                if url.path == '/': return self.send_data(200,HTML.replace('__QM_EDITION__',json.dumps(app.edition)).replace('__QM_DEVICE__',json.dumps(app.device)).encode(),'text/html; charset=utf-8')
                if url.path == '/api/health':
                    engines = {}
                    for lang in ENGINES:
                        try: engines[lang] = app.engine_health(lang)
                        except Exception: engines[lang] = {'status':'unavailable'}
                    ready = all(e['status']=='ready' for e in engines.values())
                    return self.json(200 if ready else 503, {'status':'ready' if ready else 'unavailable','edition':app.edition,'device':app.device,'engines':engines})
                if url.path in ('/favicon.ico', '/favicon.png'):
                    icon = Path(__file__).resolve().parent / 'favicon.png'
                    if not icon.is_file():
                        return self.json(404, {'error':'Icon not found'})
                    return self.send_data(200, icon.read_bytes(), 'image/png')
                if url.path == '/api/voices':
                    language = check_language(q.get('language',[next(iter(ENGINES))])[0])
                    root = app.root(q.get('root',[f'voices/{language}'])[0], language)
                    return self.json(200,{'language':language,'root':root.relative_to(app.workspace).as_posix(),'voices':app.voices(root, language)})
                if url.path == '/api/profile':
                    language = check_language(q.get('language',[next(iter(ENGINES))])[0])
                    return self.json(200,app.profile_details(app.root(q['root'][0], language),q['voice'][0],language))
                if url.path == '/api/reference':
                    language = check_language(q.get('language',[next(iter(ENGINES))])[0])
                    return self.audio(app.profile(app.root(q['root'][0], language),q['voice'][0],language))
                if url.path == '/api/history':
                    # V4 browser requests without a language remain Telugu-only.
                    language = q.get('language',[next(iter(ENGINES))])[0]
                    return self.json(200, {'jobs': app.history(None if language == 'all' else language)})
                m = re.fullmatch(r'/api/(history|history-audio)/([a-f0-9]{32})', url.path)
                if m:
                    kind, ident = m.groups()
                    if kind == 'history': return self.json(200, app.history_detail(ident))
                    try: return self.audio(app.history_audio(ident))
                    except (wave.Error, EOFError) as e: raise ValueError('Invalid saved audio') from e
                m = re.fullmatch(r'/api/(jobs|output)/([a-f0-9]{32})',url.path)
                if m:
                    kind,ident = m.groups()
                    with app.lock: data = dict(app.jobs.get(ident,{}))
                    if not data: return self.json(404,{'error':'Job not found'})
                    if kind=='jobs': return self.json(200,data)
                    if data['status']!='completed': return self.json(409,{'error':'Output not ready'})
                    return self.audio(within(app.workspace / data['output'],app.output_dirs[data['language']]))
                return self.json(404,{'error':'Not found'})
            except (BrokenPipeError, ConnectionResetError): pass
            except (ValueError,KeyError,OSError) as e: self.json(400,{'error':str(e)})
        def do_POST(self):
            if not self.valid_host() or self.headers.get('X-QM-Local')!='1' or self.headers.get('Origin') not in {None,*(f'http://{h}' for h in allowed_hosts)}:
                return self.json(403, {'error':'Local application requests only'})
            if urlparse(self.path).path == '/api/shutdown':
                with operation_lock:
                    with app.lock:
                        busy = app.active is not None or operation_state['count'] > 0
                    if busy:
                        status, result = 409, {'error':'Studio is busy. Wait for narration or voice operations to finish.'}
                    elif operation_state['closing']:
                        status, result = 409, {'error':'Studio is already shutting down.'}
                    else:
                        operation_state['closing'] = True
                        status, result = 200, {'status':'stopping'}
                if status != 200:
                    return self.json(status, result)
                try:
                    self.json(status, result)
                finally:
                    threading.Thread(target=self.server.shutdown, daemon=False).start()
                return
            with operation_lock:
                closing = operation_state['closing']
                if not closing:
                    operation_state['count'] += 1
            if closing:
                return self.json(503, {'error':'Studio is shutting down.'})
            try:
                return self.handle_operation()
            finally:
                with operation_lock:
                    operation_state['count'] -= 1

        def handle_operation(self):
            if not self.valid_host() or self.headers.get('X-QM-Local')!='1' or self.headers.get('Origin') not in {None,*(f'http://{h}' for h in allowed_hosts)}:
                return self.json(403,{'error':'Local application requests only'})
            url = urlparse(self.path)
            if url.path not in ('/api/jobs','/api/profiles','/api/clip'): return self.json(404,{'error':'Not found'})
            try:
                n=int(self.headers.get('Content-Length','0'))
                if url.path == '/api/clip':
                    q = parse_qs(url.query)
                    if self.headers.get('Content-Type') != 'application/octet-stream':
                        raise ValueError('Expected a media file upload')
                    language = check_language(q.get('language',[next(iter(ENGINES))])[0])
                    raw, actual = app.extract_clip(self.rfile, n, float(q['start'][0]), float(q['duration'][0]), language)
                    self.send_response(200)
                    self.send_header('Content-Type','audio/wav')
                    self.send_header('Content-Length',str(len(raw)))
                    self.send_header('X-Clip-Duration',f'{actual:.3f}')
                    self.send_header('Cache-Control','no-store')
                    self.send_header('X-Content-Type-Options','nosniff')
                    self.end_headers()
                    self.wfile.write(raw)
                    return
                limit=12_000_000 if url.path=='/api/profiles' else 4_000_000
                if not 0<n<=limit: raise ValueError('Invalid request size')
                data=json.loads(self.rfile.read(n))
                if url.path=='/api/profiles': return self.json(200,app.save_profile(data))
                return self.json(202,{'id':app.submit(data)})
            except RuntimeError as e: self.json(409,{'error':str(e)})
            except (ValueError,KeyError,TypeError,OSError) as e: self.json(400,{'error':str(e)})
    return Handler


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace',type=Path,default=Path(__file__).resolve().parent.parent)
    parser.add_argument('--port',type=int,default=8766)
    parser.add_argument('--edition',choices=('english','telugu','mixed'),required=True)
    parser.add_argument('--device',choices=('cpu','cuda'),required=True)
    args=parser.parse_args()
    if args.edition != 'mixed':
        for language in list(ENGINES):
            if language != args.edition: del ENGINES[language]
    for language in ENGINES:
        (args.workspace/'voices'/language).mkdir(parents=True,exist_ok=True)
    if not shutil.which('ffmpeg'): parser.error('FFmpeg not found in Studio container')
    app=Studio(args.workspace,args.edition,args.device)
    server=ThreadingHTTPServer(('0.0.0.0',args.port),make_handler(app,args.port))
    print(f'QM Voice Studio container: port {args.port}; {args.edition}; {args.device}',flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()

if __name__=='__main__': main()
