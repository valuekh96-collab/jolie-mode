// يولّد firestore.rules من القالب. الاستعمال: node build-rules.mjs a@x.com,b@y.com
import fs from 'node:fs';
const emails = (process.argv[2] || 'admin@test.local').split(',').map((e) => e.trim().toLowerCase()).filter(Boolean);
for (const e of emails) if (!/^[a-z0-9._%+-]+@[a-z0-9.-]+$/.test(e)) throw new Error('bad email: ' + e);
fs.writeFileSync('firestore.rules', fs.readFileSync('firestore.rules.tpl', 'utf8').replaceAll('__ADMIN_EMAILS__', emails.map((e) => `'${e}'`).join(', ')));
console.log('rules built for', emails.join(', '));
