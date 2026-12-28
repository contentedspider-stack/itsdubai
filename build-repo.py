#!/usr/bin/env python3
# Rebuilds the Sileo repo files from the .deb files in debs/. Run it after adding a new .deb. It uploads nothing.
import bz2, email.utils, gzip, hashlib, json, lzma, pathlib, subprocess, sys
R = pathlib.Path(__file__).resolve().parent
URL = (R / 'url.txt').read_text().strip().rstrip('/')
NAME = 'itsdubai'

# Per-package display info. A package with no entry here still goes in the repo (so dependencies resolve),
# it just gets no depiction page of its own. "hidden" keeps a helper off the homepage.
PKGS = {
    'com.crescentpane.crescent': {
        'changes': [
            ('0.4.3', 'The bell, Home and App Switcher buttons now work while Notifications is open.'),
            ('0.4.2', 'Works on iOS 15.'),
        ],
        'tested': ['iOS 15.1.1', 'iOS 16.0.3', 'iOS 16.4.1', 'iOS 17.7', 'iOS 18.6.2', 'iOS 26.0.1'],
        'about': ('Crescent puts your shortcuts on an arc you can reach with one thumb.\n\n'
                  'Drag in from the right edge, a bit above the bottom. Slide onto a button and let go, or let go early and tap one.\n\n'
                  'Pick your buttons in **Settings > Crescent**: Control Center, Notifications, Home, App Switcher, Lock, Screenshot, Flashlight, '
                  'Rotation Lock, Silent Mode, Low Power Mode, Dark Mode, Reachability, music controls, Respring, or your own apps.'),
        'known': 'While an iPhone pop-up is on the screen, the buttons do not react. Close the pop-up first.',
        'needs': 'A rootless jailbreak on iOS 15 or later.',
    },
    'dev.itsdubai.encore-lite': {
        'changes': [
            ('next30', '**iOS 17 works now too.**\n\n**Get the last version of an app for your iOS.** It comes through your own App Store.\n\n'
                       '**Tweaks get the right app version by themselves.** You do not sign in to Apple in Encore Lite for that.\n\n'
                       '**The switch has a new name:** Updates for newer iOS. Turn it off to keep an older version of an app.\n\n'
                       '**Fixed:** a button that did nothing, and small errors in the app.'),
            ('next20', '**Another version for more apps.** Tap an app, then **It Does Not Work Well**. This is there for apps made for iOS 17 and 18 now too.\n\n'
                       '**Tweaks:** Encore Lite now tries your own App Store first for the version a tweak needs.\n\n**Both are new.** If one fails for you, tell us.'),
            ('next18', '**New name:** Encore Lite 26/27.\n\n**No Apple ID sign-in required anymore** in Encore Lite.\n\n**Apps come through your own App Store.** Encore Lite then makes them fit your iOS.\n\n'
                       '**More apps stay open.**\n\n**An app closes?** Encore Lite can get its iOS 18 version instead.'),
        ],
        'tested': ['iOS 16.0.3', 'iOS 16.1.1', 'iOS 16.3.1', 'iOS 16.4.1', 'iOS 16.5', 'iOS 17.1.1'],
        'about': ('**Run iOS 26 and 27 apps on iOS 16 and 17. iOS 18 is coming soon!** No Mac needed.\n\n'
                  '1. **Search** for an app in Encore Lite.\n2. Tap **Get** in the App Store.\n3. Go back to Encore Lite. **Done!**\n\n'
                  '**Tweaks, matched for you!** Some apps come with a tweak if you want. Encore Lite gets the right version of the app **and** the tweak by itself.\n\n'
                  '**First time?** Encore Lite asks you to get one small free app. Only once.'),
        'pictures': [('encore/1.png', 'Search for an app and tap Get'), ('encore/2.png', 'Tap Get in the App Store, then come back'), ('encore/3.png', 'The app is ready')],
        'known': ('**App closes?** Tap it on the Home tab, then **It Does Not Work Well**. You lose your data in that app.\n\n'
                  '**iOS 17 is new here.** Fewer apps open than on iOS 16, and some make the iPhone warm.\n\n**On iOS 18?** Stay on setup12 for now.'),
        'help': [('The two switches', '**Updates for newer iOS.** On: the App Store also offers updates made for iOS 17 and 18. Off: only updates made for your iOS. You can still get newer apps in Encore Lite.\n\n'
                  '**Update patches automatically.** Off: after an update, tap each app, then **Update Patch**.\n\n**Both on is best.** Want to keep an older version of an app? Turn the first one off.'),
                 ('Tap an app on the Home tab', '**It Does Not Work Well:** gets another version. **Your data in it is lost.**\n\n'
                  '**Reinstall Libraries:** repairs the app. Your data stays.\n\n'
                  '**Restore App Store Version:** undoes what Encore Lite changed. Your data stays, but the app may not open.'),
                 ('Good to know', '**\u201cOlder version\u201d pops up?** Tap **Cancel**, unless Encore Lite says **Download**.\n\n'
                  '**Adding a tweak?** Sign in to the app only after Encore Lite says that the tweak is on.\n\n'
                  '**Claude\u2019s artifact pages** that do not work on older iOS open in the **Reynard** app by themselves. You need that app.\n\n'
                  '**Apple ID?** Only an even older version asks for it, or a tweak when the App Store way fails.\n\n'
                  '**Something wrong?** Troubleshooting, then **Export Logs**.\n\n'
                  '**Not every app works.**')],
        'credit': 'Encore Lite by px86 (GPL-3.0)',
        'needs': 'A rootless jailbreak on iOS 16 or 17.',
    },
    'ai.akemi.appsyncunified': {
        'changes': [('116.0', 'The official file by Karen/あけみ, not changed.')],
        'tested': ['iOS 16.0.3', 'iOS 16.1.1', 'iOS 16.4.1', 'iOS 16.5'],
        'about': ('Encore Lite 26/27 needs this. It installs by itself when you get Encore Lite.\n\n'
                  'Made by Karen/あけみ and Linus Yang. This is their official file, not changed.\n\n'
                  '[Source code](https://github.com/akemin-dayo/AppSync/tree/116.0)'),
        'known': 'Problems with Encore Lite? Tell us, not the makers of AppSync Unified.',
        'needs': 'A rootless jailbreak on iOS 15 or later.',
        'credit': 'AppSync Unified by Karen/あけみ and Linus Yang (GPL-3.0)',
    },
    'dev.px86.encore-lite': {
        'changes': [
            ('fix6', 'For iOS 16 only. These apps open now: Costco, Target, ScreenKit, Doximity, EXPOSR, Creators and Curri Driver. Apps get ready faster after an update. '
                     'Export Logs also takes the crash reports of apps you deleted.'),
            ('setup11', 'Left out a Reddit tweak that changed your Reddit account.'),
            ('setup10', 'Added tested tweaks for YouTube Music, TikTok and X.'),
            ('setup9', 'First all-in-one build: setup, nine tested tweaks, and the Reynard helper for Claude pages.'),
        ],
        'tested': ['iOS 16.0.3', 'iOS 16.1.1', 'iOS 16.4.1', 'iOS 16.5'],
        'about': ('Get and run apps that need a newer iOS, right on the iPhone. No Mac needed.\n\n'
                  'Open **Encore Lite** on the Home Screen and follow it: one free app from the App Store, your Apple account, then search for the app you want. '
                  'Encore Lite downloads it, makes it fit this iOS, and opens it.\n\n'
                  'Not every app works. When the newest version will not open, Encore Lite asks whether to look for an older one that does. '
                  'Some apps can come with a tested, ad-hiding tweak.\n\n'
                  'Modified build of px86\u2019s Encore Lite (GPL-3.0). The Reynard helper installs with it, so Claude\u2019s pages open on older iOS.'),
        'known': ('Not every app can be made to fit. Some apps that need iOS 26 will not run on iOS 16.\n\n'
                  'On iOS 16 or 17, get **Encore Lite 26/27** instead: it replaces this one. On iOS 18, stay on setup12, or choose setup12 under the older versions.'),
        'needs': 'A rootless jailbreak on iOS 16. For iOS 17 and 18: version setup12.',
    },
}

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
    pkg = d['Package']
    d.update({'Filename': 'debs/' + deb.name, 'Size': str(len(data)), 'MD5sum': hashlib.md5(data).hexdigest(),
              'SHA1': hashlib.sha1(data).hexdigest(), 'SHA256': hashlib.sha256(data).hexdigest(),
              'Icon': URL + '/assets/icon.png', 'Depiction': URL + '/'})
    if (R / 'depictions' / f'{pkg}.json').exists() or pkg in PKGS:
        d['SileoDepiction'] = f'{URL}/depictions/{pkg}.json'
    entries.append(d)
if not entries: sys.exit('no .deb files in debs/')

order = ['Package', 'Name', 'Version', 'Architecture']
text = '\n'.join('\n'.join(f'{k}: {d[k]}' for k in order + [k for k in d if k not in order]) + '\n' for d in entries).encode()
files = {'Packages': text, 'Packages.gz': gzip.compress(text, mtime=0), 'Packages.bz2': bz2.compress(text), 'Packages.xz': lzma.compress(text)}
for n, b in files.items(): (R / n).write_bytes(b)

rel = [f'Origin: {NAME}', f'Label: {NAME}', 'Suite: stable', 'Version: 1.0', 'Codename: ios', 'Architectures: iphoneos-arm64',
       'Components: main', 'Description: Jailbreak tweaks by itsdubai. Home of Crescent and Encore Lite.', 'Date: ' + email.utils.formatdate(usegmt=True).replace('GMT', 'UTC')]
for title, h in (('MD5Sum', 'md5'), ('SHA256', 'sha256')):
    rel.append(title + ':'); rel += [f' {hashlib.new(h, b).hexdigest()} {len(b)} {n}' for n, b in files.items()]
(R / 'Release').write_text('\n'.join(rel) + '\n')

# Depiction pages
md = lambda s: {'class': 'DepictionMarkdownView', 'markdown': s}
head = lambda s: {'class': 'DepictionHeaderView', 'title': s}
row = lambda a, b: {'class': 'DepictionTableTextView', 'title': a, 'text': b}
def pictures(info):
    if not info.get('pictures'): return []
    return [{'class': 'DepictionScreenshotsView', 'itemCornerRadius': 14, 'itemSize': '{120, 261}', 'screenshots': [{'url': f'{URL}/assets/{f}', 'accessibilityText': t} for f, t in info['pictures']]}]
by_pkg = {d['Package']: d for d in entries}
for pkg, info in PKGS.items():
    if pkg not in by_pkg: continue
    d = by_pkg[pkg]
    dep = {'class': 'DepictionTabView', 'minVersion': '0.1', 'tintColor': '#4c8dff', 'tabs': [
        {'tabname': 'Details', 'class': 'DepictionStackView', 'views': [md(info['about']), *pictures(info), *(v for t, w in info.get('more', []) for v in ({'class': 'DepictionSeparatorView'}, head(t), md(w))), {'class': 'DepictionSeparatorView'}, head('Good to know'), md(info['known']),
            {'class': 'DepictionSeparatorView'}, head('Information'), row('Version', d['Version']), row('Made by', 'itsdubai'),
            row('Needs', info['needs']), row('Tested on', ', '.join(info['tested'])), row('Price', 'Free'), *([row('Based on', info['credit'])] if 'credit' in info else [])]},
        {'tabname': 'Changes', 'class': 'DepictionStackView', 'views': [v for ver, what in info['changes'] for v in (head(ver), md(what))]}]}
    if 'help' in info:          # one short page, and what the buttons do in a tab of its own
        line = {'class': 'DepictionSeparatorView'}
        dep['tabs'] = [{'tabname': 'Details', 'class': 'DepictionStackView', 'views': [md(info['about']), *pictures(info), md(info['known']), line,
                           row('Version', d['Version'].rsplit('+', 1)[1]), row('Needs', info['needs'].rstrip('.')), row('Based on', info['credit'])]},
                       {'tabname': 'Help', 'class': 'DepictionStackView', 'views': [v for t, w in info['help'] for v in (head(t), md(w))]}, dep['tabs'][1]]
    (R / 'depictions' / f'{pkg}.json').write_text(json.dumps(dep, indent=1))

# Homepage: one card per visible app
apps = [by_pkg[p] for p in PKGS if p in by_pkg]
cards = ''
for d in apps:
    cards += (f'<div class="app"><h2>{d.get("Name", d["Package"])}</h2>'
              f'<p class="dim">{d.get("Description","").splitlines()[0]}</p>'
              f'<p class="dim">Version {d["Version"]} &middot; Free</p></div>\n')
(R / 'index.html').write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{NAME} repo</title>
<link rel="icon" href="assets/icon.png"><style>
:root{{color-scheme:light dark;--bg:#f6f6fa;--fg:#14152a;--dim:#5a5d78;--line:#dcdde8;--go:#2f6bea}}
@media(prefers-color-scheme:dark){{:root{{--bg:#0c0d1a;--fg:#f0f1fa;--dim:#a2a6c4;--line:#292b45;--go:#3d78f2}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:17px/1.55 -apple-system,system-ui,sans-serif}}
main{{max-width:34rem;margin:0 auto;padding:3rem 1.25rem}}img{{width:84px;border-radius:19px}}h1{{margin:.8rem 0 .2rem;font-size:2rem}}
.app{{border-top:1px solid var(--line);padding-top:1.1rem;margin-top:1.1rem}}.app h2{{font-size:1.2rem;margin:0 0 .2rem}}
.go{{display:block;text-align:center;background:var(--go);color:#fff;text-decoration:none;font-weight:600;padding:.9rem;border-radius:14px;margin:1.6rem 0 .6rem}}
code{{word-break:break-all}}.dim{{color:var(--dim)}}</style></head><body><main>
<img src="assets/icon.png" alt=""><h1>{NAME}</h1><p class="dim">Jailbreak apps by itsdubai. Free.</p>
<a class="go" href="sileo://source/{URL}/">Add to Sileo</a><p class="dim">Or add this source by hand: <code>{URL}/</code></p>
{cards}</main></body></html>
''')
print(f'{len(entries)} package(s): ' + ', '.join(f"{d.get('Name',d['Package'])} {d['Version']}" for d in entries))
print(f'repo URL {URL}/')
