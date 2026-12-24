#!/usr/bin/env python3
# Rebuilds the Sileo repo files from the .deb files in debs/. Run it after adding a new .deb. It uploads nothing.
import bz2, email.utils, gzip, hashlib, json, lzma, pathlib, subprocess, sys
R = pathlib.Path(__file__).resolve().parent
URL = (R / 'url.txt').read_text().strip().rstrip('/')
NAME = 'itsdubai'
PKG = 'com.crescentpane.crescent'
CHANGES = [
    ('0.4.3', 'The bell, Home and App Switcher buttons now work while Notifications is open.'),
    ('0.4.2', 'Works on iOS 15.'),
]
TESTED = ['iOS 15.1.1', 'iOS 16.0.3', 'iOS 16.4.1', 'iOS 17.7', 'iOS 18.6.2', 'iOS 26.0.1']
ABOUT = ('Crescent puts your shortcuts on an arc you can reach with one thumb.\n\n'
         'Drag in from the right edge, a bit above the bottom. Slide onto a button and let go, or let go early and tap one.\n\n'
         'Pick your buttons in **Settings > Crescent**: Control Center, Notifications, Home, App Switcher, Lock, Screenshot, Flashlight, '
         'Rotation Lock, Silent Mode, Low Power Mode, Dark Mode, Reachability, music controls, Respring, or your own apps.')
KNOWN = 'While an iPhone pop-up is on the screen, the buttons do not react. Close the pop-up first.'
NEEDS = 'A rootless jailbreak on iOS 15 or later.'

def fields(deb):
    out = subprocess.run(['dpkg-deb', '-f', str(deb)], capture_output=True, text=True, check=True).stdout
    d, k = {}, None
    for line in out.splitlines():
        if line[:1] in ' \t': d[k] += '\n' + line
        else: k, v = line.split(':', 1); d[k] = v.strip()
    return d

entries = []
for deb in sorted((R / 'debs').glob('*.deb')):
    d, data = fields(deb), deb.read_bytes()
    d.update({'Filename': 'debs/' + deb.name, 'Size': str(len(data)), 'MD5sum': hashlib.md5(data).hexdigest(),
              'SHA1': hashlib.sha1(data).hexdigest(), 'SHA256': hashlib.sha256(data).hexdigest(),
              'Icon': URL + '/assets/icon.png', 'Depiction': URL + '/', 'SileoDepiction': f'{URL}/depictions/{PKG}.json'})
    entries.append(d)
if not entries: sys.exit('no .deb files in debs/')
order = ['Package', 'Name', 'Version', 'Architecture']
text = '\n'.join('\n'.join(f'{k}: {d[k]}' for k in order + [k for k in d if k not in order]) + '\n' for d in entries).encode()
files = {'Packages': text, 'Packages.gz': gzip.compress(text, mtime=0), 'Packages.bz2': bz2.compress(text), 'Packages.xz': lzma.compress(text)}
for n, b in files.items(): (R / n).write_bytes(b)

rel = [f'Origin: {NAME}', f'Label: {NAME}', 'Suite: stable', 'Version: 1.0', 'Codename: ios', 'Architectures: iphoneos-arm64',
       'Components: main', 'Description: Jailbreak tweaks by itsdubai. Home of Crescent.', 'Date: ' + email.utils.formatdate(usegmt=True).replace('GMT', 'UTC')]
for title, h in (('MD5Sum', 'md5'), ('SHA256', 'sha256')):
    rel.append(title + ':'); rel += [f' {hashlib.new(h, b).hexdigest()} {len(b)} {n}' for n, b in files.items()]
(R / 'Release').write_text('\n'.join(rel) + '\n')

md = lambda s: {'class': 'DepictionMarkdownView', 'markdown': s}
head = lambda s: {'class': 'DepictionHeaderView', 'title': s}
row = lambda a, b: {'class': 'DepictionTableTextView', 'title': a, 'text': b}
new = max(entries, key=lambda d: [int(x) for x in d['Version'].split('.')])['Version']
dep = {'class': 'DepictionTabView', 'minVersion': '0.1', 'tintColor': '#4c8dff', 'tabs': [
    {'tabname': 'Details', 'class': 'DepictionStackView', 'views': [md(ABOUT), {'class': 'DepictionSeparatorView'}, head('Good to know'), md(KNOWN),
        {'class': 'DepictionSeparatorView'}, head('Information'), row('Version', new), row('Made by', 'itsdubai'), row('Needs', 'Rootless, iOS 15 or later'), row('Tested on', ', '.join(TESTED)), row('Price', 'Free')]},
    {'tabname': 'Changes', 'class': 'DepictionStackView', 'views': [v for ver, what in CHANGES for v in (head(ver), md(what))]}]}
(R / 'depictions' / f'{PKG}.json').write_text(json.dumps(dep, indent=1))

p = ABOUT.replace('**Settings > Crescent**', '<b>Settings &gt; Crescent</b>').split('\n\n')
(R / 'index.html').write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Crescent by {NAME}</title>
<link rel="icon" href="assets/icon.png"><style>
:root{{color-scheme:light dark;--bg:#f6f6fa;--fg:#14152a;--dim:#5a5d78;--line:#dcdde8;--go:#2f6bea}}
@media(prefers-color-scheme:dark){{:root{{--bg:#0c0d1a;--fg:#f0f1fa;--dim:#a2a6c4;--line:#292b45;--go:#3d78f2}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:17px/1.55 -apple-system,system-ui,sans-serif}}
main{{max-width:34rem;margin:0 auto;padding:3rem 1.25rem}}img{{width:84px;border-radius:19px}}h1{{margin:.8rem 0 .2rem;font-size:2rem}}h2{{font-size:1.1rem;margin:2rem 0 .3rem;border-top:1px solid var(--line);padding-top:1.4rem}}
.go{{display:block;text-align:center;background:var(--go);color:#fff;text-decoration:none;font-weight:600;padding:.9rem;border-radius:14px;margin:1.6rem 0 .6rem}}
code{{word-break:break-all}}.dim{{color:var(--dim)}}</style></head><body><main>
<img src="assets/icon.png" alt=""><h1>Crescent</h1><p class="dim">By itsdubai. Version {new}. Free.</p>
<a class="go" href="sileo://source/{URL}/">Add to Sileo</a><p class="dim">Or add this source by hand: <code>{URL}/</code></p>
{''.join(f'<p>{x}</p>' for x in p)}
<h2>What you need</h2><p>{NEEDS} Tested on {', '.join(TESTED)}.</p><h2>Good to know</h2><p>{KNOWN}</p>
<h2>Changes</h2>{''.join(f'<p><b>{v}</b><br>{w}</p>' for v, w in CHANGES)}</main></body></html>
''')
print(f'{len(entries)} package(s), newest {new}, for {URL}/')
