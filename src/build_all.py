import os, sys

HERO = 'data:image/jpeg;base64,' + open('hero.b64').read()
LOGO = 'data:image/webp;base64,' + open('logo.b64').read()


def render(src_file, api, fs='null', lib=''):
    s = open(src_file, encoding='utf8').read()
    return s.replace('__HERO__', HERO).replace('__LOGO__', LOGO).replace('__API__', api).replace('__FS__', fs).replace('<!--__FSLIB__-->', lib)


# 1) Apps Script build (served by HtmlService, uses google.script.run)
open('Index.html', 'w', encoding='utf8').write(render('Index.src.html', ''))
open('Admin.html', 'w', encoding='utf8').write(render('Admin.src.html', ''))

# 2) static site build (GitHub Pages), talks to the Apps Script JSON API
api = sys.argv[1] if len(sys.argv) > 1 else ''
out = sys.argv[2] if len(sys.argv) > 2 else 'site'
os.makedirs(out, exist_ok=True)
fs = sys.argv[3] if len(sys.argv) > 3 else 'null'
lib = '<script src="admin-fs.js"></script>' if fs != 'null' else ''
open(os.path.join(out, 'index.html'), 'w', encoding='utf8').write(render('Index.src.html', api, fs))
open(os.path.join(out, 'admin.html'), 'w', encoding='utf8').write(render('Admin.src.html', api, fs, lib))
open(os.path.join(out, '.nojekyll'), 'w').write('')
import shutil
for f in os.listdir('pwa'):
    shutil.copy(os.path.join('pwa', f), os.path.join(out, f))
print('built; api =', api or '(none)', '->', out)
