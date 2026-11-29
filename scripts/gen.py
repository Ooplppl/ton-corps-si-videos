"""For each prompts/<batch>.json ({"style": str, "images": {name: prompt}}), make images/<batch>/<name>.jpg once."""
import json, os, glob, time, urllib.request, urllib.parse, random
os.makedirs('logs', exist_ok=True)
log = open('logs/last.txt', 'w')
for pf in sorted(glob.glob('prompts/*.json')):
    b = os.path.splitext(os.path.basename(pf))[0]
    J = json.load(open(pf))
    style = J.get('style', '')
    w, h = J.get('size', [768, 1344])
    os.makedirs(f'images/{b}', exist_ok=True)
    for name, pr in J['images'].items():
        out = f'images/{b}/{name}.jpg'
        if os.path.exists(out):
            continue
        full = (pr + ', ' + style).strip(', ')
        seed = J.get('seed', 7)
        url = 'https://image.pollinations.ai/prompt/' + urllib.parse.quote(full) + f'?width={w}&height={h}&model={J.get("model", "flux")}&seed={seed}&nologo=true&private=true'
        for k in range(4):
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                data = urllib.request.urlopen(req, timeout=180).read()
                if len(data) < 5000:
                    raise RuntimeError('small ' + data[:200].decode('utf8', 'ignore'))
                open(out, 'wb').write(data)
                print('ok', out, len(data), file=log, flush=True)
                break
            except Exception as e:
                print('err', out, k, repr(e)[:300], file=log, flush=True)
                time.sleep(20 * (k + 1))
        time.sleep(16)
log.close()
print(open('logs/last.txt').read())
