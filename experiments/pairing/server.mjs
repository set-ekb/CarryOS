import http from 'node:http';
import https from 'node:https';
import { readFile, stat } from 'node:fs/promises';
import { createReadStream } from 'node:fs';
import { randomBytes } from 'node:crypto';
import { resolve, extname, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import QRCode from 'qrcode';
import { WebSocketServer, WebSocket } from 'ws';

const root = fileURLToPath(new URL('.', import.meta.url));
const dist = resolve(root, 'node_modules/unkernel/dist');
const origin = new URL(process.env.PUBLIC_ORIGIN || 'http://127.0.0.1:8123');
const tls = origin.protocol === 'https:';
if (!tls && !['127.0.0.1','localhost'].includes(origin.hostname)) throw Error('LAN requires HTTPS');
const server = tls ? https.createServer({
  cert: await readFile(process.env.TLS_CERT), key: await readFile(process.env.TLS_KEY)
}) : http.createServer();
server.on('request', async (req, res) => {
  const path = new URL(req.url, origin).pathname;
  let file;
  if (path === '/' || path === '/phone') file = resolve(root,'app.html');
  if (path.startsWith('/sdk/')) {
    const candidate = resolve(dist, path.slice(5));
    if (candidate.startsWith(dist + sep)) file = candidate;
  }
  try {
    if (!file || !(await stat(file)).isFile()) throw Error();
    const type = {'.html':'text/html','.mjs':'text/javascript','.wasm':'application/wasm'};
    res.writeHead(200, {'Content-Type':type[extname(file)] || 'application/octet-stream','Cache-Control':'no-store','Referrer-Policy':'no-referrer'});
    createReadStream(file).on('error', () => res.destroy()).pipe(res);
  } catch { res.writeHead(404).end(); }
});
const ws = new WebSocketServer({noServer:true,maxPayload:8192});
server.on('upgrade',(req,socket,head) => {
  if (req.headers.origin !== origin.origin || !['/desktop','/mobile'].includes(req.url) || ws.clients.size >= 32) return socket.destroy();
  ws.handleUpgrade(req,socket,head,client => ws.emit('connection',client,req));
});
// A silent handset can disappear without sending a WebSocket close frame.
const heartbeat = setInterval(() => {
  for (const client of ws.clients) {
    if (client.awaitingPong) {
      client.terminate();
    } else if (client.readyState === WebSocket.OPEN) {
      client.awaitingPong = true;
      client.ping();
    }
  }
}, 5000);
heartbeat.unref();
const invites = new Map();
const send = (s,m) => s.send(JSON.stringify(m));
ws.on('connection',(s,req) => {
  s.on('pong', () => { s.awaitingPong = false; });
  s.on('error',()=>s.terminate());
  const timer = setTimeout(()=>s.close(1008,'Pairing expired'),120000);
  let token;
  s.on('close',()=>{
    clearTimeout(timer);
    if (token) invites.delete(token);
    if (s.peer?.readyState === WebSocket.OPEN) s.peer.close(1000,'Peer disconnected');
  });
  if (req.url === '/desktop') {
    token = randomBytes(24).toString('base64url');
    invites.set(token,s);
    const link = origin.origin + '/phone#' + token;
    QRCode.toDataURL(link).then(qr=>{if(s.readyState===WebSocket.OPEN) send(s,{type:'invite',link,qr});}).catch(()=>s.close());
  }
  s.on('message',raw=>{
    try {
      const msg=JSON.parse(raw);
      if (msg.type === 'probe') {
        if (req.url !== '/desktop' || !Number.isSafeInteger(msg.id)) return s.close(1008,'Invalid probe');
        send(s,{type:'relay-alive', id:msg.id});
        return;
      }
      if (msg.type === 'relay-alive') return s.close(1008,'Reserved message');
      if (!s.peer) {
        const desk=invites.get(msg.token);
        if (req.url!=='/mobile' || msg.type!=='approve' || !desk || desk.readyState!==WebSocket.OPEN) return s.close(1008,'Invalid invite');
        invites.delete(msg.token);
        s.peer=desk; desk.peer=s;
        clearTimeout(timer); clearTimeout(desk.pairTimer);
        send(s,{type:'ready'}); return;
      }
      if (s.peer.readyState===WebSocket.OPEN) send(s.peer,msg);
    } catch { s.close(1008,'Invalid message'); }
  });
  s.pairTimer=timer;
});
server.listen(Number(origin.port || (tls?443:80)),tls?'0.0.0.0':'127.0.0.1');
