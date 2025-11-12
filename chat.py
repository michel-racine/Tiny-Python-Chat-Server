from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.parse
import threading

PORT = 8000
messages = []

HTML = """<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>LAN Chat</title>
<style>
body {{ font-family: system-ui, sans-serif; margin: 20px; }}
#chat {{ border:1px solid #ccc; border-radius:8px; padding:10px; height:300px; overflow-y:auto; background:#fff; margin-bottom:10px; }}
#chat div {{ background:#e3f2fd; margin:4px 0; padding:6px 10px; border-radius:8px; }}
form {{ display:flex; gap:6px; }}
input[type=text] {{ flex:1; padding:6px; }}
button {{ padding:6px 12px; }}
</style>
</head>
<body>
<h1>LAN Chat</h1>
<div id="chat"></div>
<form id="f">
<input id="msg" type="text" placeholder="Type message..." autocomplete="off" required>
<button>Send</button>
</form>
<script>
const chat = document.getElementById('chat');
const f = document.getElementById('f');
const msg = document.getElementById('msg');

async function load() {{
    const r = await fetch('/msgs');
    const t = await r.text();
    chat.innerHTML = t;
    chat.scrollTop = chat.scrollHeight;
}}
f.onsubmit = async e => {{
    e.preventDefault();
    if(msg.value.trim() === '') return;
    msg.value += '';
    await fetch('/add?text=' + encodeURIComponent(msg.value));
    msg.value = '';
    load();
}};
setInterval(load, 2000);
load();
</script>
</body>
</html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type','text/html')
            self.end_headers()
            self.wfile.write(HTML.encode('utf-8'))
        elif self.path.startswith('/msgs'):
            self.send_response(200)
            self.send_header('Content-type','text/html')
            self.end_headers()
            # self.wfile.write("\n".join(messages).encode('utf-8'))
            self.wfile.write("".join(f"<div>{m}</div>" for m in messages).encode('utf-8'))
        elif self.path.startswith('/add'):
            # Add message
            query = urllib.parse.urlparse(self.path).query
            params = urllib.parse.parse_qs(query)
            text = params.get('text',[''])[0].strip()
            if text:
                messages.append(text)
            self.send_response(200)
            self.end_headers()
        else:
            self.send_error(404)

def run():
    server = HTTPServer(('0.0.0.0', PORT), Handler)
    print(f"Chat running on http://localhost:{PORT}")
    print("Accessible on LAN at http://<your-LAN-IP>:{PORT}")
    server.serve_forever()

run()
