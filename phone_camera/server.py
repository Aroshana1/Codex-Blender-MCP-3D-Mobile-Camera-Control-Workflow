"""Loopback-only browser bridge. No Blender API calls or remote file access."""
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import json,socket,sys,secrets,math,os
ROOT=Path(__file__).parent
TOKEN=sys.argv[1]
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def reply(self,status,body,kind='application/json'):
  self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
 def do_GET(self):
  if self.path=='/':self.reply(200,(ROOT/'controller.html').read_bytes(),'text/html; charset=utf-8')
  elif self.path=='/health':self.reply(200,json.dumps({'ready':True,'parent_pid':os.getppid()}).encode())
  else:self.reply(404,b'{}')
 def do_POST(self):
  host=self.headers.get('Host','')
  if self.path!='/control' or host not in ('localhost:8765','127.0.0.1:8765') or self.headers.get('Origin') not in (None,'http://localhost:8765','http://127.0.0.1:8765'):
   self.reply(403,b'{"error":"origin"}');return
  try:
   size=int(self.headers.get('Content-Length','0'))
   if not 0<size<4096:raise ValueError()
   d=json.loads(self.rfile.read(size))
   if not secrets.compare_digest(str(d.get('pin','')),TOKEN):self.reply(403,b'{"error":"Enter the PIN shown in Blender"}');return
   allowed={'pin','move','lift','q','action','mode','speed'}
   if set(d)-allowed:raise ValueError()
   d['token']=d.pop('pin')
   with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as u:
    u.settimeout(.65);u.sendto(json.dumps(d).encode(),('127.0.0.1',8766));data,_=u.recvfrom(4096)
   self.reply(200,data)
  except socket.timeout:self.reply(503,b'{"error":"Blender not responding; start Phone Camera"}')
  except (ValueError,TypeError,json.JSONDecodeError):self.reply(400,b'{"error":"Invalid controls"}')
class ExclusiveServer(HTTPServer):
 allow_reuse_address=False
 def server_bind(self):
  if hasattr(socket,'SO_EXCLUSIVEADDRUSE'):self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
  super().server_bind()
server=ExclusiveServer(('127.0.0.1',8765),Handler);server.timeout=.5
parent=None
if os.name=='nt':
 import ctypes
 kernel=ctypes.WinDLL('kernel32',use_last_error=True)
 kernel.OpenProcess.restype=ctypes.c_void_p;kernel.WaitForSingleObject.argtypes=[ctypes.c_void_p,ctypes.c_ulong];kernel.CloseHandle.argtypes=[ctypes.c_void_p]
 parent=kernel.OpenProcess(0x100000,False,os.getppid())
try:
 while not parent or kernel.WaitForSingleObject(parent,0)!=0:server.handle_request()
finally:
 server.server_close()
 if parent:kernel.CloseHandle(parent)
