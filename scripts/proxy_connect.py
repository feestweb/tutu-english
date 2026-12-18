import os,sys,socket,base64,select
from urllib.parse import urlparse
proxy=os.environ.get('https_proxy') or os.environ.get('HTTPS_PROXY') or os.environ.get('http_proxy')
host,port=sys.argv[1],int(sys.argv[2]); u=urlparse(proxy)
s=socket.create_connection((u.hostname,u.port))
req=f"CONNECT {host}:{port} HTTP/1.1\r\nHost: {host}:{port}\r\n"
if u.username: req+=f"Proxy-Authorization: Basic {base64.b64encode(f'{u.username}:{u.password}'.encode()).decode()}\r\n"
s.sendall((req+"\r\n").encode()); buf=b''
while b'\r\n\r\n' not in buf: buf+=s.recv(4096)
s.setblocking(0)
while True:
    r,_,_=select.select([s,sys.stdin.buffer],[],[])
    if s in r:
        d=s.recv(65536)
        if not d: break
        sys.stdout.buffer.write(d); sys.stdout.buffer.flush()
    if sys.stdin.buffer in r:
        d=os.read(0,65536)
        if not d: break
        s.setblocking(1); s.sendall(d); s.setblocking(0)
