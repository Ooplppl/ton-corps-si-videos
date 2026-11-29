import os, json, traceback
from gradio_client import Client
out = open('logs/hfprobe.txt', 'w')
for sp in ['Lightricks/ltx-video-distilled', 'multimodalart/wan2-1-fast', 'zerogpu-aoti/wan2-2-fp8da-aoti-faster', 'Lightricks/LTX-Video-Playground']:
    try:
        c = Client(sp, verbose=False)
        info = c.view_api(return_format='dict', print_info=False)
        print('=== ', sp, file=out)
        for name, ep in info.get('named_endpoints', {}).items():
            ps = [(p.get('parameter_name'), p.get('python_type', {}).get('type'), str(p.get('parameter_default'))[:30]) for p in ep.get('parameters', [])]
            print(name, ps, file=out)
    except Exception as e:
        print('ERR', sp, repr(e)[:300], file=out)
    out.flush()
