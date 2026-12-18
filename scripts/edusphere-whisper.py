"""Loopback-only OpenAI-compatible transcription service for local EduSphere."""
import json
import os
import re
import subprocess
import tempfile
from email.parser import BytesParser
from email.policy import default
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

MAX_UPLOAD = 25 * 1024 * 1024


class TranscriptionHandler(BaseHTTPRequestHandler):
    def respond(self, status, data):
        payload = json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path == '/health':
            self.respond(200, {'status': 'ok'})
        else:
            self.respond(404, {'error': 'Not found'})

    def do_POST(self):
        if self.path != '/v1/audio/transcriptions':
            return self.respond(404, {'error': 'Not found'})
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= MAX_UPLOAD:
                return self.respond(413, {'error': 'Audio must be under 25 MB'})
            content_type = self.headers.get('Content-Type', '')
            message = BytesParser(policy=default).parsebytes(
                ('Content-Type: ' + content_type + '\r\n\r\n').encode() + self.rfile.read(length)
            )
            fields = {part.get_param('name', header='content-disposition'): part
                      for part in message.iter_parts()}
            audio = fields['file'].get_payload(decode=True)
            if not audio:
                return self.respond(400, {'error': 'Audio file is required'})
            language = fields['language'].get_content().strip().lower() if 'language' in fields else ''
            with tempfile.TemporaryDirectory() as directory:
                source = Path(directory) / 'recording.audio'
                source.write_bytes(audio)
                command = [os.environ.get('EDUSPHERE_WHISPER_BIN', 'whisper'), str(source),
                           '--model', os.environ.get('EDUSPHERE_WHISPER_MODEL', 'base'),
                           '--device', 'cpu', '--fp16', 'False', '--output_dir', directory,
                           '--output_format', 'txt', '--verbose', 'False', '--threads', '4']
                if re.fullmatch(r'[a-z]{2,3}', language) and language != 'auto':
                    command.extend(['--language', language])
                subprocess.run(command, check=True, timeout=180, stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL)
                text = (Path(directory) / 'recording.txt').read_text().strip()
            self.respond(200, {'text': text})
        except (KeyError, ValueError, TypeError):
            self.respond(400, {'error': 'Invalid audio upload'})
        except (OSError, subprocess.SubprocessError):
            self.respond(503, {'error': 'Local Whisper transcription failed. Check the installed model.'})


if __name__ == '__main__':
    HTTPServer(('127.0.0.1', 31416), TranscriptionHandler).serve_forever()
