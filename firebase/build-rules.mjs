// يولّد firestore.rules من القالب. الاستعمال: node build-rules.mjs <admin-email>
import fs from 'node:fs';
const email = process.argv[2] || 'admin@test.local';
if (!/^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+$/.test(email)) throw new Error('bad email');
fs.writeFileSync('firestore.rules', fs.readFileSync('firestore.rules.tpl', 'utf8').replaceAll('__ADMIN_EMAIL__', email));
console.log('rules built for', email);
