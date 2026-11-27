// خادم ملفات بسيط للاختبار المحلي: node tests/serve.mjs <dir> <port>
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const dir = path.resolve(process.argv[2] || '.'), port = Number(process.argv[3] || 8767);
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.webmanifest': 'application/manifest+json' };
http.createServer((q, s) => {
  let p = decodeURIComponent(new URL(q.url, 'http://x').pathname); if (p === '/') p = '/index.html';
  const f = path.join(dir, p);
  if (!f.startsWith(dir)) { s.writeHead(403).end(); return; }
  fs.readFile(f, (e, b) => { if (e) { s.writeHead(404).end('not found'); return; } s.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-store' }).end(b); });
}).listen(port, '127.0.0.1', () => console.log('serving', dir, 'on', port));
