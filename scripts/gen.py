"""For each prompts/<batch>.json ({"style": str, "images": {name: prompt}}), make images/<batch>/<name>.jpg once."""
import json, os, glob, time, urllib.request, urllib.parse, urllib.error, random

import base64
def agnes(prompt, w, h, key, model, refs=None):
    b0 = {"model": model, "prompt": prompt, "size": f"{w}x{h}", "n": 1}
    if refs:  # reference images (characters + style key) -> consistent characters
        b0 = {"model": model, "prompt": prompt, "size": "2K", "ratio": "9:16", "n": 1,
              "extra_body": {"image": ['data:image/jpeg;base64,' + base64.b64encode(open(r, 'rb').read()).decode() for r in refs],
                             "response_format": "b64_json"}}
    body = json.dumps(b0).encode()
    req = urllib.request.Request('https://apihub.agnes-ai.com/v1/images/generations', data=body,
                                 headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'})
    r = json.loads(urllib.request.urlopen(req, timeout=300).read())
    if r.get('error') or ('payment' in json.dumps(r).lower()) or ('insufficient' in json.dumps(r).lower()):
        raise SystemExit('STOP: Agnes asks for payment or errors -> ' + json.dumps(r)[:300])
    d = r['data'][0]
    if d.get('b64_json'):
        return base64.b64decode(d['b64_json'])
    return urllib.request.urlopen(urllib.request.Request(d['url'], headers={'User-Agent': 'Mozilla/5.0'}), timeout=300).read()

os.makedirs('logs', exist_ok=True)
AK = os.environ.get('AGNES_API_KEY', '').strip()
if AK.startswith('sk') and not AK.startswith('sk-'):
    AK = 'sk-' + AK[2:]  # the dash got lost when pasting
log = open('logs/last.txt', 'w')
for pf in sorted(glob.glob('prompts/*.json')):
    b = os.path.splitext(os.path.basename(pf))[0]
    if os.environ.get('ONLY') and b != os.environ['ONLY']: continue
    J = json.load(open(pf))
    style = J.get('style', '')
    w, h = J.get('size', [768, 1344])
    os.makedirs(f'images/{b}', exist_ok=True)
    # v2: character sheets + a style key image, then every shot is drawn FROM those reference images
    jobs = []
    KEYP = J.get('style_key_path', 'images/_style/key.jpg')
    if J.get('style_key'):
        jobs.append((KEYP, J['style_key'], []))
    for k, cp in J.get('chars', {}).items():
        jobs.append((f'images/{b}/ref_{k}.jpg', cp, [KEYP] if J.get('style_key') else []))
    for name, pr in J.get('images', {}).items():
        if isinstance(pr, dict):
            jobs.append((f'images/{b}/{name}.jpg', pr['prompt'], [(f'images/{b}/{k[1:]}.jpg' if k.startswith('@') else f'images/{b}/ref_{k}.jpg') for k in pr.get('refs', [])] + ([KEYP] if J.get('style_key') else [])))
        else:
            jobs.append((f'images/{b}/{name}.jpg', pr, None))
    for out, pr, refs in jobs:
        name = os.path.basename(out)[:-4]
        os.makedirs(os.path.dirname(out), exist_ok=True)
        VER = '.' + J.get('img_ver', 'v2')
        if os.path.exists(out) and (refs is None or os.path.exists(out + VER)):
            continue
        full = (pr + ', ' + style).strip(', ')
        if refs is not None and AK:
            refs = [r for r in refs if os.path.exists(r)]
            try:
                for _try in range(8):  # free tier rate limit (429): wait and retry, never pay
                    try:
                        data = agnes(full, w, h, AK, J.get('agnes_model', 'agnes-image-2.5-flash'), refs); break
                    except urllib.error.HTTPError as he:
                        if he.code != 429 or _try == 7: raise
                        print('429 wait', out, file=log, flush=True); time.sleep(90 * (_try + 1))
                open(out, 'wb').write(data); open(out + VER, 'w').write(str(len(refs)))
                print('ok agnes-ref', out, len(refs), len(data), file=log, flush=True)
            except SystemExit as e:
                print(str(e), file=log, flush=True); log.close(); print(open('logs/last.txt').read()); raise SystemExit(0)
            except Exception as e:
                body = ''
                try: body = e.read().decode('utf8', 'ignore')[:300]
                except Exception: pass
                print('err agnes-ref', out, repr(e)[:200], body, file=log, flush=True)
            time.sleep(int(J.get('pause', 3)))
            continue
        seed = J.get('seed', 7)
        tok = os.environ.get('POLLINATIONS_TOKEN', '').strip()
        base = 'https://gen.pollinations.ai/image/' if tok else 'https://image.pollinations.ai/prompt/'
        url = base + urllib.parse.quote(full) + f'?width={w}&height={h}&model={J.get("model", "flux")}&seed={seed}&nologo=true&private=true'
        if AK and J.get('engine', 'agnes') == 'agnes':
            try:
                data = agnes(full, w, h, AK, J.get('agnes_model', 'agnes-image-2.5-flash'))
                open(out, 'wb').write(data); print('ok agnes', out, len(data), file=log, flush=True)
            except SystemExit as e:
                print(str(e), file=log, flush=True); log.close(); print(open('logs/last.txt').read()); raise SystemExit(0)
            except Exception as e:
                body = ''
                try: body = e.read().decode('utf8', 'ignore')[:300]
                except Exception: pass
                print('err agnes', out, repr(e)[:200], body, 'keylen', len(AK), 'prefix', AK[:3], file=log, flush=True)
            time.sleep(3)
            continue
        for k in range(4):
            try:
                hd = {'User-Agent': 'Mozilla/5.0'}
                if tok: hd['Authorization'] = 'Bearer ' + tok
                req = urllib.request.Request(url, headers=hd)
                data = urllib.request.urlopen(req, timeout=180).read()
                if len(data) < 5000:
                    raise RuntimeError('small ' + data[:200].decode('utf8', 'ignore'))
                open(out, 'wb').write(data)
                print('ok', out, len(data), file=log, flush=True)
                break
            except Exception as e:
                print('err', out, k, repr(e)[:300], file=log, flush=True)
                time.sleep(20 * (k + 1))
        time.sleep(6 if tok else 16)
log.close()
print(open('logs/last.txt').read())


# ---------- videos: {"videos": {name: {"image": "images/b/x.jpg", "prompt": "..."}}} ----------
def agnes_req(method, path, key, body=None):
    req = urllib.request.Request('https://apihub.agnes-ai.com' + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'})
    try:
        r = json.loads(urllib.request.urlopen(req, timeout=120).read())
    except urllib.error.HTTPError as e:
        r = {'http': e.code, 'body': e.read().decode('utf8', 'ignore')[:400]}
    t = json.dumps(r).lower()
    if 'payment' in t or 'insufficient' in t or 'quota' in t or 'balance' in t or 'credit' in t:
        raise SystemExit('STOP payment/quota: ' + json.dumps(r)[:300])
    return r

if AK:
    log = open('logs/last.txt', 'a')
    repo = os.environ.get('GITHUB_REPOSITORY', '')
    try:
        for pf in sorted(glob.glob('prompts/*.json')):
            b = os.path.splitext(os.path.basename(pf))[0]
            if os.environ.get('ONLY') and b != os.environ['ONLY']: continue   # ne pas relancer les vidéos Agnes à chaque lot d'images
            J = json.load(open(pf))
            for name, v in (J.get('videos', {}) if J.get('video_engine') == 'agnes' else {}).items():
                out = f'videos/{b}/{name}.mp4'
                if os.path.exists(out):
                    continue
                os.makedirs(f'videos/{b}', exist_ok=True)
                img = f'https://raw.githubusercontent.com/{repo}/main/' + v['image']
                body = {'model': v.get('model', J.get('video_model', 'agnes-video-2.5-flash')), 'prompt': v['prompt'], 'image': img, 'mode': 'ti2vid',
                        'width': v.get('w', 768), 'height': v.get('h', 1344), 'num_frames': v.get('frames', 121), 'frame_rate': 24, 'seed': 7,
                        'negative_prompt': 'text, watermark, deformed face, extra fingers, blurry'}
                if '2.5' in body['model']:
                    body = {'model': body['model'], 'mode': 'keyframe', 'prompt': v['prompt'], 'first_frame': img,
                            'seconds': str(v.get('dur', 5)), 'size': '720P', 'aspect_ratio': '9:16', 'n': 1}
                import re
                for attempt in range(20):
                    r = agnes_req('POST', '/v1/videos', AK, body)
                    if r.get('http') in (429, 500, 502, 503):
                        print('busy, retry', attempt, file=log, flush=True); time.sleep(60); continue
                    f = None
                    if r.get('http') == 400:
                        try: f = json.loads(r['body']).get('data', {}).get('param')
                        except Exception: f = None
                    if not f or f not in body:
                        break
                    print('drop field', f, file=log, flush=True); body.pop(f, None)
                vid = r.get('video_id') or r.get('id') or r.get('task_id')
                if not vid and r.get('http') in (429, 500, 502, 503):
                    print('agnes video queue still full, leaving the rest to Kaggle/HF', file=log, flush=True); raise SystemExit('queue full')
                print('video task', name, json.dumps(r)[:300], file=log, flush=True)
                if not vid:
                    continue
                for k in range(90):
                    time.sleep(20)
                    s = agnes_req('GET', f'/agnesapi?video_id={vid}&model_name=' + body['model'], AK)
                    st = json.dumps(s)
                    if '"completed"' in st or 'video_url' in st:
                        u = None
                        def find(o):
                            global u
                            if isinstance(o, dict):
                                for kk, vv in o.items():
                                    if kk in ('video_url', 'url') and isinstance(vv, str) and vv.startswith('http'): u = u or vv
                                    find(vv)
                            elif isinstance(o, list):
                                for x in o: find(x)
                        find(s)
                        if u:
                            open(out, 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=300).read())
                            print('ok video', out, file=log, flush=True)
                        else:
                            print('done but no url', st[:300], file=log, flush=True)
                        break
                    if '"failed"' in st:
                        print('video failed', st[:300], file=log, flush=True); break
    except SystemExit as e:
        print(str(e), file=log, flush=True)
    log.close()
    print(open('logs/last.txt').read())
