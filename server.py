"""Registration server with a configurable simulated WAN round trip."""
import argparse
import json
import re
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def validate(data):
    errors = {}
    if not isinstance(data, dict):
        return {'body': 'JSON phải là một object.'}
    username, email = data.get('username'), data.get('email')
    if not isinstance(username, str) or not re.fullmatch(r'[A-Za-z0-9_]{3,20}', username):
        errors['username'] = 'Tên gồm 3–20 chữ cái, chữ số hoặc dấu gạch dưới.'
    if not isinstance(email, str) or not re.fullmatch(r'[^\s@\ufeff]+@[^\s@\ufeff]+\.[^\s@\ufeff]+', email):
        errors['email'] = 'Email không đúng định dạng.'
    password = data.get('password', '')
    if not isinstance(password, str) or len(password) < 8:
        errors['password'] = 'Mật khẩu phải có ít nhất 8 ký tự.'
    return errors

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        name = {'/': 'index.html', '/validation.js': 'validation.js', '/app.js': 'app.js'}.get(self.path)
        if not name:
            self.send_error(404); return
        raw = (ROOT / name).read_bytes()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8' if name.endswith('.html') else 'text/javascript; charset=utf-8')
        self.send_header('Content-Length', str(len(raw))); self.end_headers(); self.wfile.write(raw)

    def do_POST(self):
        if self.path != '/api/register':
            self.send_error(404); return
        time.sleep(self.server.rtt_ms / 1000)
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= 16384: raise ValueError('Invalid size')
            data = json.loads(self.rfile.read(size))
            errors = validate(data)
        except (ValueError, RecursionError):
            errors = {'body': 'JSON không hợp lệ.'}
        raw = json.dumps({'ok': not errors, 'errors': errors}, ensure_ascii=False).encode()
        self.send_response(400 if errors else 201)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(raw))); self.end_headers(); self.wfile.write(raw)

def create_server(port=8001, rtt_ms=400):
    server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    server.rtt_ms = rtt_ms
    return server

if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--port', type=int, default=8001)
    parser.add_argument('--rtt-ms', type=float, default=400)
    parser.add_argument('--browser', action='store_true', help='open the form in the default browser')
    args = parser.parse_args()
    with create_server(args.port, args.rtt_ms) as server:
        url = f'http://127.0.0.1:{server.server_port}/'
        print(f'Địa chỉ biểu mẫu: {url}', flush=True)
        if args.browser:
            import threading
            import webbrowser

            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                try:
                    opened = webbrowser.open(url, new=2)
                except (webbrowser.Error, OSError):
                    opened = False
                if not opened:
                    print('Hãy mở địa chỉ trên bằng trình duyệt.')
                print('Giữ cửa sổ này mở khi dùng biểu mẫu. Nhấn Enter để dừng máy chủ.', flush=True)
                input()
            except (KeyboardInterrupt, EOFError):
                pass
            finally:
                server.shutdown()
                worker.join()
        else:
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
