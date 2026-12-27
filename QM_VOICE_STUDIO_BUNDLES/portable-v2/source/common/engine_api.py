#!/usr/bin/env python3
"""Development-only private engine HTTP API; one inference at a time per engine."""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MAX_REQUEST = 1024 * 1024
MAX_AUDIO = 256 * 1024 * 1024


def handler_for(language, device, script, voices):
    gate = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, data):
            body = json.dumps(data).encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == '/health':
                self.reply(200, {'status': 'ready', 'language': language,
                                 'requested_device': device, 'busy': gate.locked(),
                                 'api_version': 1})
            else:
                self.reply(404, {'error': 'not found'})

        def do_POST(self):
            if self.path != '/generate':
                self.reply(404, {'error': 'not found'})
                return
            if self.headers.get_content_type() != 'application/json':
                self.reply(415, {'error': 'application/json required'})
                return
            try:
                length = int(self.headers.get('Content-Length', '0'))
                if not 0 < length <= MAX_REQUEST:
                    raise ValueError('invalid request length')
                self.connection.settimeout(30)
                job = json.loads(self.rfile.read(length))
                if not isinstance(job, dict) or set(job) != {'sections'}:
                    raise ValueError('expected job with sections only')
                sections = job['sections']
                if not isinstance(sections, list) or not 1 <= len(sections) <= 100:
                    raise ValueError('expected 1 to 100 sections')
                for section in sections:
                    if not isinstance(section, dict) or not isinstance(section.get('voice'), str) or not isinstance(section.get('text'), str):
                        raise ValueError('each section requires voice and text strings')
                    if not section['voice'] or not section['text'].strip():
                        raise ValueError('empty voice or text')
                    folder = (voices / section['voice']).resolve()
                    if not folder.is_relative_to(voices.resolve()):
                        raise ValueError('invalid voice path')
            except (ValueError, TypeError, OSError) as e:
                self.reply(400, {'error': str(e)})
                return
            if not gate.acquire(blocking=False):
                self.reply(409, {'error': 'engine busy'})
                return
            try:
                with tempfile.TemporaryDirectory(prefix='qm-engine-') as tmp:
                    job_path = Path(tmp) / 'job.json'
                    audio = Path(tmp) / 'audio.wav'
                    job_path.write_text(json.dumps(job, ensure_ascii=False), encoding='utf-8')
                    try:
                        subprocess.run([sys.executable, '-u', str(script), '--device', device,
                                        '--voices-root', str(voices), '--job', str(job_path),
                                        '--output', str(audio)], check=True, timeout=1800)
                        with wave.open(str(audio), 'rb') as w:
                            if (w.getnchannels(), w.getsampwidth(), w.getframerate()) != (1, 2, 24000) or not w.getnframes():
                                raise ValueError('invalid output format')
                        if audio.stat().st_size > MAX_AUDIO:
                            raise ValueError('audio exceeds response limit')
                    except subprocess.TimeoutExpired:
                        self.reply(504, {'error': 'inference timed out; see engine log'})
                        return
                    except (subprocess.CalledProcessError, OSError, ValueError, wave.Error):
                        self.reply(500, {'error': 'inference failed; see engine log'})
                        return
                    self.send_response(200)
                    self.send_header('Content-Type', 'audio/wav')
                    self.send_header('Content-Length', str(audio.stat().st_size))
                    self.end_headers()
                    with audio.open('rb') as f:
                        shutil.copyfileobj(f, self.wfile)
            except (BrokenPipeError, ConnectionResetError):
                pass
            finally:
                gate.release()

    return Handler


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--language', choices=['english', 'telugu'], required=True)
    p.add_argument('--device', choices=['auto', 'cpu', 'cuda'], default='auto')
    p.add_argument('--port', type=int, required=True)
    args = p.parse_args()
    script = Path('/studio') / args.language / 'studio.py'
    voices = Path('/studio/voices') / args.language
    if not script.is_file() or not voices.is_dir():
        p.error('missing engine script or voices directory')
    server = ThreadingHTTPServer(('0.0.0.0', args.port), handler_for(args.language, args.device, script, voices))
    print(f'QM {args.language} API listening on {args.port}; requested device={args.device}', flush=True)
    server.serve_forever()


if __name__ == '__main__':
    main()
