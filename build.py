#!/usr/bin/env python3
"""Static site builder. Run:  python3 build.py   ->  writes ./public
Edit site.json (your details) and apps/*.json (one file per app). No installs needed."""
import json, glob, os, shutil, html, sys
H = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(f'{H}/site.json', encoding='utf-8'))
APPS = [json.load(open(p, encoding='utf-8')) for p in sorted(glob.glob(f'{H}/apps/*.json'))]
OUT = f'{H}/public'
e = html.escape
def T(s): return e(s.replace('[[EMAIL]]', S['email']))
def mail(): return f'<a href="mailto:{e(S["email"])}">{e(S["email"])}</a>'
PAGES = [('', 'Overview'), ('privacy', 'Privacy Policy'), ('data-safety', 'Data Safety'),
         ('data-collected', 'Data Collected'), ('data-storage', 'Data Storage'),
         ('user-rights', 'Your Rights'), ('support', 'Support')]
DIRECT_PAGES = [('download', 'Download'), ('buy', 'Buy')]
GUIDE_PAGE = [('guide', 'User Guide')]
written = []

def shell(title, body, path, desc='', app=None, cur=''):
    nav = ''
    if app:
        nav = '<nav class="sub" aria-label="App pages">' + ''.join(
            f'<a href="/{app["slug"]}/{p+"/" if p else ""}"{" class=on" if p == cur else ""}>{n}</a>' for p, n in (PAGES[:1] + (GUIDE_PAGE if app.get("guide") else []) + (DIRECT_PAGES if app.get("direct", {}).get("enabled") else []) + PAGES[1:])) + '</nav>'
    full = f'{title} | {S["site_name"]}' if title != S['site_name'] else title
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full)}</title><meta name="description" content="{e(desc or S["tagline"])}">
<link rel="canonical" href="https://{S["domain"]}{path}"><link rel="stylesheet" href="/style.css"></head><body>
<header class="top"><div class="wrap"><a class="brand" href="/">{e(S["site_name"])}</a>
<nav class="main"><a href="/">Apps</a><a href="/support/">Contact</a></nav></div></header>
<main class="wrap">{nav}{body}</main>
<footer><div class="wrap"><p>{"".join(f'<a href="/{a["slug"]}/privacy/">{e(a["short"])} privacy</a>' for a in APPS)}<a href="/support/">Contact</a></p>
<p>&copy; {S["updated"][:4]} {e(S["owner"])}. {e(S["site_name"])}.</p></div></footer></body></html>'''

def put(path, content):
    fp = OUT + (path if path.endswith(('.html', '.xml', '.txt', '.css')) else path.rstrip('/') + '/index.html')
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w', encoding='utf-8').write(content)
    if fp.endswith('index.html') or fp.endswith('404.html'): written.append(path)

def head(a, title, lead=''):
    return f'<h1>{e(title)}</h1><p class="meta">{e(a["name"])} &middot; Last updated {e(a["updated"])}</p>' + (f'<p class="lead">{T(lead)}</p>' if lead else '')

def links(a):
    p = a['platforms']; out = ''
    if p.get('google_play'): out += f'<a class="btn" href="{e(p["google_play"])}">Get it on Google Play</a>'
    if p.get('microsoft_store'): out += f'<a class="btn" href="{e(p["microsoft_store"])}">Get it from Microsoft Store</a>'
    if a.get('direct', {}).get('enabled'): out += f'<a class="btn" href="/{a["slug"]}/download/">Download for Android / Windows</a>'
    if p.get('web_subdomain'): out += f'<a class="btn alt" href="https://{e(p["web_subdomain"])}.{e(S["domain"])}/">Try the web version</a>'
    return out

def page_index(a):
    feats = ''.join(f'<li>{T(f)}</li>' for f in a['features'])
    desc = ''.join(f'<p>{T(d)}</p>' for d in a['description'])
    b = f'''<h1>{e(a["name"])}</h1><p class="lead">{T(a["tagline"])}</p><p>{links(a)}</p>{desc}
<h2>What you can do</h2><ul>{feats}</ul>
<div class="box"><b>Price.</b> {T(a["pricing"])}</div>
<h2>Privacy and your data</h2>
<div class="grid">
<div class="card"><b>No ads. No tracking. No selling.</b><p>Your records live on your device. Read the <a href="/{a["slug"]}/privacy/">Privacy Policy</a> or the plain summary on <a href="/{a["slug"]}/data-safety/">Data Safety</a>.</p></div>
<div class="card"><b>You are in control.</b><p>See <a href="/{a["slug"]}/user-rights/">Your Rights and Data Control</a> to learn how to export, correct or delete your data.</p></div>
<div class="card"><b>Need help?</b><p>Visit <a href="/{a["slug"]}/support/">Support</a> or write to {mail()}.</p></div></div>'''
    put(f'/{a["slug"]}/', shell(a['name'], b, f'/{a["slug"]}/', a['tagline'], a, ''))

def page_privacy(a):
    d = a['data']
    off = [x for x in d if x['optional']]
    dev = [x for x in d if x['to_developer']]
    b = head(a, 'Privacy Policy', f'This policy explains what {a["name"]} ("the app") does with your information. In short: your records stay on your device, the app has no ads and no analytics, and we do not sell your data.')
    b += f'''<h2>Who we are</h2><p>The app is published by {e(S["owner"])}, {e(S["owner_type"])}{(" in " + e(S["country"])) if S["country"] else ""} ("we", "us"). Contact: {mail()}.</p>
<h2>In short</h2><ul><li>Your records are stored <b>on your own device</b>.</li>
<li>There are <b>no ads</b>, <b>no analytics or tracking</b>, and <b>no account with us</b>.</li>
<li>We <b>never sell</b> your data or share it for advertising.</li>
<li>Optional features (Google sign-in and backup, weather, icon search, purchases) use the internet and are explained below.</li></ul>
<h2>What the app stores on your device</h2><p>{T(a["device_data"])} This information stays on your device unless you choose to back it up or sync it with your own Google Drive.</p>
<h2>Information handled when you use optional or required online features</h2>'''
    for x in d:
        if x['id'] == 'records': continue
        b += f'<h3>{T(x["name"])}</h3><p>{T(x["what"])}</p><p class="meta">Where it goes: {T(x["where"])} Shared with: {T(x["shared_with"])} Why: {T(x["purpose"])}</p>'
    b += '<h2>Permissions the app asks for</h2><ul>' + ''.join(f'<li><b>{T(p["name"])}.</b> {T(p["why"])}</li>' for p in a['permissions']) + '</ul>'
    b += '<h2>Services we rely on</h2><ul>' + ''.join(f'<li><a href="{e(t["url"])}">{e(t["name"])}</a>: {T(t["role"])}</li>' for t in a['third_parties']) + '</ul><p>These services have their own privacy policies.</p>'
    b += f'''<h2>Sharing and selling</h2><p>We do not sell your personal information. We do not share it with advertisers. We share information only with the services listed above to run the features you use, or when the law requires.</p>
<h2>How long we keep information</h2><p>See <a href="/{a["slug"]}/data-storage/">Data Storage</a> for retention of each item.</p>
<h2>Your choices and rights</h2><p>You can use the app without signing in, turn off optional features, export or delete your records, and ask us to delete anything we hold. See <a href="/{a["slug"]}/user-rights/">Your Rights and Data Control</a>.</p>
<h2>Children</h2><p>{T(a["audience"])} We do not knowingly collect personal information from children. If you believe a child has given us information, email {mail()} and we will delete it.</p>
<h2>Security</h2><ul>{"".join(f"<li>{T(s)}</li>" for s in a["security"])}</ul><p>No system is perfectly secure, but we work to protect what little we hold.</p>
<h2>Changes</h2><p>If we change this policy we will update the date at the top. If a change is significant we will also tell you in the app.</p>
<h2>Contact</h2><p>{mail()}. {("Grievance contact: " + e(S["grievance_name"]) + ", " + e(S["grievance_email"]) + ".") if S["grievance_email"] else ""}</p>'''
    put(f'/{a["slug"]}/privacy/', shell('Privacy Policy - ' + a['name'], b, f'/{a["slug"]}/privacy/', f'Privacy Policy for {a["name"]}', a, 'privacy'))

def page_safety(a):
    d = a['data']
    def yn(v): return '<span class="yes">Yes</span>' if v else '<span class="no">No</span>'
    n = a['no']
    b = head(a, 'Data Safety and Privacy Declarations', 'A plain summary of our data practices. It matches what we declare in Google Play (Data safety) and the Microsoft Store.')
    b += '<h2>Declarations</h2><div class="tw"><table><tr><th>Question</th><th>Answer</th></tr>'
    rows = [('Does the app show ads?', yn(not n['ads'])), ('Does the app use analytics or tracking?', yn(not n['analytics'])),
            ('Does the app require an account with us?', yn(not n['accounts'])), ('Do we sell personal data?', yn(not n['selling'])),
            ('Do we share data with third parties for marketing?', '<span class="no">No</span>'),
            ('Is data encrypted in transit?', '<span class="no">Yes (HTTPS)</span>'),
            ('Can you ask us to delete your data?', '<span class="no">Yes</span>'), ('Is the app directed at children?', '<span class="no">No</span>')]
    for q, v in rows:
        if q.startswith(('Does the app show', 'Does the app use', 'Does the app require', 'Do we sell')): v = '<span class="no">No</span>'
        b += f'<tr><td>{q}</td><td>{v}</td></tr>'
    b += '</table></div>'
    b += '<h2>Data that leaves your device</h2><div class="tw"><table><tr><th>Data</th><th>Sent to us?</th><th>Optional?</th><th>Shared with</th><th>Purpose</th></tr>'
    for x in d:
        if x['id'] == 'records': continue
        b += f'<tr><td>{T(x["name"])}</td><td>{"Yes" if x["to_developer"] else "No"}</td><td>{"Yes" if x["optional"] else "No"}</td><td>{T(x["shared_with"])}</td><td>{T(x["purpose"])}</td></tr>'
    b += '</table></div>'
    b += '<h2>Security practices</h2><ul>' + ''.join(f'<li>{T(s)}</li>' for s in a['security']) + '</ul>'
    b += f'<h2>More</h2><p>Full details: <a href="/{a["slug"]}/privacy/">Privacy Policy</a>, <a href="/{a["slug"]}/data-collected/">Data Collected</a>, <a href="/{a["slug"]}/user-rights/">Your Rights</a>.</p>'
    put(f'/{a["slug"]}/data-safety/', shell('Data Safety - ' + a['name'], b, f'/{a["slug"]}/data-safety/', f'Data safety and privacy declarations for {a["name"]}', a, 'data-safety'))

def page_collected(a):
    b = head(a, 'Declaration of Data Collected', 'Exactly what information is collected, by whom, and why.')
    b += '<div class="box"><b>Short answer:</b> the developer receives almost nothing. Your records never reach us. The only data we receive is a scrambled device code for the free-trial check, a daily abuse counter, and anything you choose to email us.</div>'
    for x in a['data']:
        b += f'''<div class="card"><h3 style="margin-top:0">{T(x["name"])}</h3>
<p><b>What:</b> {T(x["what"])}</p><p><b>Purpose:</b> {T(x["purpose"])}</p>
<p><b>Received by the developer:</b> {"Yes" if x["to_developer"] else "No"} &nbsp; <b>Optional:</b> {"Yes" if x["optional"] else "No"}</p>
<p><b>Shared with:</b> {T(x["shared_with"])}</p></div>'''
    b += '<h2>What we do not collect</h2><ul><li>Your name, phone number or postal address (unless you buy directly or email us)</li><li>Your contacts, messages or call history</li><li>Your precise location</li><li>Your payment card, UPI or bank details (stores handle payments)</li><li>Advertising IDs or browsing history</li></ul>'
    put(f'/{a["slug"]}/data-collected/', shell('Data Collected - ' + a['name'], b, f'/{a["slug"]}/data-collected/', f'What data {a["name"]} collects', a, 'data-collected'))

def page_storage(a):
    b = head(a, 'Data Storage and Retention Policy', 'Where each kind of data is kept, how it is protected and how long it stays.')
    b += '<div class="tw"><table><tr><th>Data</th><th>Where it is stored</th><th>How long</th></tr>' + ''.join(
        f'<tr><td>{T(x["name"])}</td><td>{T(x["where"])}</td><td>{T(x["retention"])}</td></tr>' for x in a['data']) + '</table></div>'
    b += '<h2>Protection</h2><ul>' + ''.join(f'<li>{T(s)}</li>' for s in a['security']) + '</ul>'
    b += '<h2>Backups</h2><p>If you sign in with Google, backup copies are stored in your own Google Drive in a hidden app folder. Only you (through the app) can read them. We cannot access them.</p>'
    b += '<h2>Where servers are</h2><p>The trial server and this website run on Cloudflare\'s global network. Google Drive and the stores run on their own infrastructure. Data may therefore be processed in countries other than yours.</p>'
    b += f'<h2>Deletion</h2><p>See <a href="/{a["slug"]}/user-rights/">Your Rights and Data Control</a> for how to delete each item.</p>'
    put(f'/{a["slug"]}/data-storage/', shell('Data Storage - ' + a['name'], b, f'/{a["slug"]}/data-storage/', f'Data storage and retention policy for {a["name"]}', a, 'data-storage'))

def page_rights(a):
    b = head(a, 'Your Rights and Data Control', 'You control your data. Here is how to use that control.')
    b += '''<h2>Your rights</h2><ul><li><b>Access:</b> ask what we hold about you.</li><li><b>Correction:</b> ask us to fix wrong information.</li>
<li><b>Deletion:</b> ask us to delete what we hold.</li><li><b>Portability:</b> take your records with you using the app's export and backup.</li>
<li><b>Withdraw consent:</b> sign out of Google or turn off an optional feature at any time.</li><li><b>Complaint:</b> raise a concern with us, or with your local data protection authority.</li></ul>
<h2>What you can do yourself</h2><div class="tw"><table><tr><th>Data</th><th>How to delete or control it</th></tr>'''
    b += ''.join(f'<tr><td>{T(x["name"])}</td><td>{T(x["delete"])}</td></tr>' for x in a['data']) + '</table></div>'
    b += f'''<h2>Ask us</h2><p>Email {mail()} from the address you used with us. Say what you want (access, correction or deletion). For the trial record, include the Device ID from Settings &gt; Subscription. We reply {e(S["response_time"])}.</p>
<p>We may need to confirm it is really you, and we may keep records that the law requires (for example sales records for tax).</p>'''
    put(f'/{a["slug"]}/user-rights/', shell('Your Rights - ' + a['name'], b, f'/{a["slug"]}/user-rights/', f'User rights and data control for {a["name"]}', a, 'user-rights'))

def page_support(a):
    faq = ''.join(f'<details><summary>{T(f["q"])}</summary><p>{T(f["a"])}</p></details>' for f in a['faq'])
    b = head(a, 'Support and Contact') + f'''<div class="card"><b>Email us</b><p>{mail()}<br>We reply {e(S["response_time"])}.</p>
<p class="meta">Please include: your device (Android or Windows), the app version (Settings), and what went wrong. Never send passwords or card numbers.</p></div>
<h2>Common questions</h2>{faq}
<h2>Policies</h2><p><a href="/{a["slug"]}/privacy/">Privacy Policy</a> &middot; <a href="/{a["slug"]}/data-safety/">Data Safety</a> &middot; <a href="/{a["slug"]}/user-rights/">Your Rights</a></p>'''
    if S.get('address'): b += f'<h2>Postal address</h2><p>{e(S["address"])}</p>'
    put(f'/{a["slug"]}/support/', shell('Support - ' + a['name'], b, f'/{a["slug"]}/support/', f'Support for {a["name"]}', a, 'support'))

def stores(a):
    p = a['platforms']
    return (f'<a href="{e(p["google_play"])}">Google Play</a> ' if p.get('google_play') else '') + (f'<a href="{e(p["microsoft_store"])}">Microsoft Store</a>' if p.get('microsoft_store') else '')

def dl(a, plat):
    d = a['direct']; return f'https://github.com/{d["repo"]}/releases/latest/download/{d[plat]["file"]}'

def page_download(a):
    d = a['direct']
    b = head(a, 'Download', f'Download {a["name"]} directly from this website. Free for 14 days, then buy a key on the Buy page.')
    b += f'''<div class="grid"><div class="card"><h3 style="margin-top:0">Android</h3><p>Version {e(d["android"]["version"])} &middot; {e(d["android"]["min"])}</p><p><a class="btn" href="{e(dl(a,"android"))}">Download APK</a></p></div>
<div class="card"><h3 style="margin-top:0">Windows</h3><p>Version {e(d["windows"]["version"])} &middot; {e(d["windows"]["min"])}</p><p><a class="btn" href="{e(dl(a,"windows"))}">Download installer</a></p></div></div>
<div class="box">Prefer an app store? {stores(a) or "Store links will appear here once the apps are published."}</div>
<h2>Install on Android</h2><ol><li>Tap <b>Download APK</b>. If the browser warns that this type of file can harm your device, choose <b>Download anyway</b> (it warns about every APK).</li>
<li>Open the downloaded file. If Android asks, allow your browser (or Files app) to <b>install unknown apps</b>, then go back and tap <b>Install</b>.</li>
<li>If Google Play Protect says "unrecognised app", tap <b>More details &rarr; Install anyway</b>. We are a small developer and this build is not distributed through Play.</li>
<li>Open the app. It needs the internet once to start your free trial.</li></ol>
<h2>Install on Windows</h2><ol><li>Download the installer and double-click it.</li>
<li>If Windows shows "Windows protected your PC", click <b>More info &rarr; Run anyway</b>. This appears for small publishers whose installers are not yet widely downloaded.</li>
<li>Follow the steps, then open <b>{e(a["name"])}</b> from the Start menu.</li></ol>
<h2>Using it</h2><p>You get 14 days free. To continue, see <a href="/{a["slug"]}/buy/">Buy</a>. Each key works on one device. Your records stay on your device either way.</p>
<h2>After installing</h2><p>Read the <a href="/{a["slug"]}/guide/">User Guide</a> for a quick start.</p><h2>Updates</h2><p>Download the newest file from this page and install it over the old one. Your records are kept.</p>'''
    put(f'/{a["slug"]}/download/', shell('Download - ' + a['name'], b, f'/{a["slug"]}/download/', f'Download {a["name"]} for Android and Windows', a, 'download'))

def page_buy(a):
    d = a['direct']; pr = d['prices']
    subj = 'Licence for ' + a['name']
    body = 'My name: %0D%0ADevice ID: %0D%0APlan (yearly or lifetime): %0D%0APaid amount: %0D%0AUPI reference (UTR): %0D%0A'
    mailto = f'mailto:{S["email"]}?subject={subj.replace(" ", "%20")}&body={body}'
    wa = (f'<a class="btn alt" href="https://wa.me/{e(S["whatsapp"])}">WhatsApp us</a>' if S.get('whatsapp') else '')
    upi = f'upi://pay?pa={S["upi_id"]}&pn={S["upi_payee"].replace(" ", "%20")}&cu=INR'
    b = head(a, 'Buy a licence', 'Buying here, instead of a store? Pay by UPI and we send you a personal key. It takes a few minutes during working hours.')
    b += f'''<div class="grid"><div class="card"><h3 style="margin-top:0">Yearly</h3><p style="font-size:28px;margin:.2em 0"><b>&#8377;{pr["yearly"]}</b> <span class="meta">/ year</span></p><p>One year of all features on one device. Renew any time.</p></div>
<div class="card"><h3 style="margin-top:0">Lifetime</h3><p style="font-size:28px;margin:.2em 0"><b>&#8377;{pr["lifetime"]}</b> <span class="meta">once</span></p><p>Pay once, use for ever on one device.</p></div></div>
<h2>How to buy (4 steps)</h2><ol>
<li><b>Install the app</b> from the <a href="/{a["slug"]}/download/">Download page</a> and open it.</li>
<li><b>Copy your Device ID</b>: Settings &rarr; Subscription (it looks like <code>C334-9579-4BB0-F177</code>). The key is made for this one device.</li>
<li><b>Pay by UPI</b> to <b>{e(S["upi_id"])}</b> ({e(S["upi_payee"])}). Phone users can <a href="{e(upi)}">tap here to open a UPI app</a>. Pay the exact price of your plan and keep the UPI reference number (UTR).</li>
<li><b>Send us your Device ID and UTR</b> by email or WhatsApp. We check the payment and send your key, usually within a few hours on working days.</li></ol>
<p><a class="btn" href="{e(mailto)}">Email payment details</a>{wa}</p>
<h2>Activate</h2><p>Paste the whole key (starting <code>HR1.</code>) in Settings &rarr; Subscription (or on the trial-ended page) and tap <b>Activate</b>.</p>
<p>New to the app? Read the <a href="/{a["slug"]}/guide/">User Guide</a>.</p><h2>Good to know</h2><ul><li>A key works on <b>one device</b> only. New phone or PC? Write to us and we will help.</li>
<li>Bought from Google Play or Microsoft Store instead? You do not need a key. Use <b>Restore purchase</b> in the app.</li>
<li>We keep your name, Device ID, UPI reference and key for sales records. See the <a href="/{a["slug"]}/data-collected/">data page</a>.</li></ul>
<h2>Refund</h2><p>{T(d["refund"])}</p><p class="meta">Questions? <a href="/{a["slug"]}/support/">Support</a>.</p>'''
    put(f'/{a["slug"]}/buy/', shell('Buy - ' + a['name'], b, f'/{a["slug"]}/buy/', f'Buy a licence for {a["name"]}', a, 'buy'))

def page_guide(a):
    b = head(a, 'User Guide', f'How to set up and use {a["name"]}, step by step.')
    b += f'<p><a class="btn alt" href="/{a["slug"]}/User-Guide.pdf">Download as PDF</a></p><div class="box"><b>Contents:</b> ' + ' &middot; '.join(f'<a href="#{s["id"]}">{e(s["title"].split(". ",1)[-1])}</a>' for s in a['guide']) + '</div>'
    for s in a['guide']:
        b += f'<h2 id="{s["id"]}">{e(s["title"])}</h2>'
        if s.get('intro'): b += f'<p>{s["intro"]}</p>'
        if s.get('steps'): b += '<ol>' + ''.join(f'<li>{x}</li>' for x in s['steps']) + '</ol>'
        for sh in s.get('shots', []):
            m = next(x for x in a['guide_shots'] if x['img'] == sh)
            b += f'<figure class="shot"><img src="/{a["slug"]}/guide/img/{sh}.jpg" alt="{e(m["title"])}" width="420" height="933" loading="lazy"><figcaption><b>{e(m["title"])}</b><ol>' + ''.join(f'<li>{e(i)}</li>' for i in m['items']) + '</ol></figcaption></figure>'
        for f in s.get('faq', []): b += f'<details><summary>{e(f["q"])}</summary><p>{e(f["a"])}</p></details>'
    b += f'<p class="meta">Menu names may look slightly different in newer versions. Need help? <a href="/{a["slug"]}/support/">Support</a>.</p>'
    put(f'/{a["slug"]}/guide/', shell('User Guide - ' + a['name'], b, f'/{a["slug"]}/guide/', f'User guide for {a["name"]}', a, 'guide'))

shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
shutil.copy(f'{H}/static/style.css', OUT + '/style.css')
for a in APPS:
    for f in (page_index, page_privacy, page_safety, page_collected, page_storage, page_rights, page_support): f(a)
    if a.get('guide'):
        page_guide(a)
        pdf = f'{H}/static/User-Guide-{a["slug"]}.pdf'
        if os.path.isdir(f'{H}/static/guide'): shutil.copytree(f'{H}/static/guide', f'{OUT}/{a["slug"]}/guide/img', dirs_exist_ok=True)
        if os.path.exists(pdf): shutil.copy(pdf, f'{OUT}/{a["slug"]}/User-Guide.pdf')
    if a.get('direct', {}).get('enabled'): page_download(a); page_buy(a)
cards = ''.join(f'<div class="card"><h3 style="margin-top:0"><a href="/{a["slug"]}/">{e(a["name"])}</a></h3><p>{T(a["tagline"])}</p><p><a href="/{a["slug"]}/privacy/">Privacy</a> &middot; <a href="/{a["slug"]}/support/">Support</a></p></div>' for a in APPS)
put('/', shell(S['site_name'], f'<h1>{e(S["site_name"])}</h1><p class="lead">{e(S["tagline"])}</p><h2>Apps</h2><div class="grid">{cards}</div>', '/'))
put('/support/', shell('Contact', f'<h1>Contact</h1><div class="card"><p>{mail()}</p><p class="meta">We reply {e(S["response_time"])}. For help with a specific app, open its Support page:</p><ul>' + ''.join(f'<li><a href="/{a["slug"]}/support/">{e(a["name"])}</a></li>' for a in APPS) + '</ul></div>', '/support/'))
put('/404.html', shell('Page not found', '<h1>Page not found</h1><p>Try the <a href="/">home page</a>.</p>', '/404.html'))
open(OUT + '/CNAME', 'w').write(S['domain'] + '\n'); open(OUT + '/.nojekyll', 'w').write('')
open(OUT + '/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nSitemap: https://{S["domain"]}/sitemap.xml\n')
urls = [p for p in written if p != '/404.html']
open(OUT + '/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>https://{S["domain"]}{u}</loc></url>' for u in urls) + '</urlset>')
print('built', len(urls), 'pages ->', OUT)
