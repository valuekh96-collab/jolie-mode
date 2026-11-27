// يعدّ المستندات في مجموعة عبر REST بصلاحية المالك: node tests/count.mjs bookings
const col = process.argv[2] || 'bookings'; let n = 0, tok = '';
for (;;) {
  const r = await fetch(`http://127.0.0.1:8080/v1/projects/demo-jolie/databases/(default)/documents/${col}?pageSize=300&mask.fieldPaths=code${tok ? '&pageToken=' + tok : ''}`, { headers: { Authorization: 'Bearer owner' } });
  const j = await r.json(); n += (j.documents || []).length; if (!j.nextPageToken) break; tok = j.nextPageToken;
}
console.log(n);
