# InfiniteTalk (Wan 2.1 I2V 14B GGUF Q4 + InfiniteTalk Q8 + LoRA lightx2v 6 étapes) via ComfyUI sans interface, sur T4 Kaggle.
# Chaque job : une image (url) + une réplique (prompt = chemin du .wav dans le dépôt). La bouche est générée dans le style de l'image.
import subprocess, sys, os, json, time, urllib.request, traceback, glob, shutil
JOBS = __JOBS__
W = os.environ.get('KW', '/kaggle/working'); T = os.environ.get('KT', '/kaggle/tmp'); os.makedirs(W, exist_ok=True); os.makedirs(T, exist_ok=True)
COLAB = os.environ.get('COLAB') == '1'   # Colab : 1 seul T4 et 12 Go de RAM → encodeur fp8 encodé d'abord, modèle chargé direct sur la carte
TE = 'umt5-xxl-enc-fp8_e4m3fn.safetensors' if COLAB else 'umt5-xxl-enc-bf16.safetensors'
log = open(f'{W}/log.txt', 'a')
def L(*a): print(*a, flush=True); print(*a, file=log, flush=True)
def sh(c, cwd=None):
    L('$', c[:200]); r = subprocess.run(c, shell=True, capture_output=True, text=True, cwd=cwd)
    if r.returncode: L('ERR', r.stdout[-800:], r.stderr[-2000:])
    return r.returncode
RAW = 'https://raw.githubusercontent.com/Ooplppl/ton-corps-si-videos/main/'
t0 = time.time(); C = f'{T}/ComfyUI'; PY = sys.executable
sh(f'git clone -q --depth 1 https://github.com/comfyanonymous/ComfyUI {C}')
for r in ['kijai/ComfyUI-WanVideoWrapper', 'Kosinkadink/ComfyUI-VideoHelperSuite']:
    sh(f'git clone -q --depth 1 https://github.com/{r} {C}/custom_nodes/{r.split("/")[1]}')
reqs = [f'{C}/requirements.txt'] + glob.glob(f'{C}/custom_nodes/*/requirements.txt')
lines = set()
for f in reqs:
    for l in open(f):
        l = l.strip()
        import re as _re
        if l and not l.startswith('#') and _re.split(r'[=<>~! \[;]', l)[0].lower() not in ('torch', 'torchvision', 'torchaudio'): lines.add(l)
open('/tmp/req.txt', 'w').write('\n'.join(sorted(lines)))
if sh(f'{PY} -m pip install -q -r /tmp/req.txt'):
    for l in sorted(lines): sh(f'{PY} -m pip install -q "{l}"')
sh(f'{PY} -m pip install -q torchsde "transformers>=4.49,<5" "diffusers>=0.33,<0.36" "huggingface_hub>=0.34,<1"')
sh(f'{PY} -c "import transformers,diffusers,huggingface_hub as h;print(transformers.__version__,diffusers.__version__,h.__version__);from diffusers import AutoencoderKL"')
L('deps ok', int(time.time() - t0))
from huggingface_hub import hf_hub_download
M = f'{C}/models'
def get(repo, f, sub):
    os.makedirs(f'{M}/{sub}', exist_ok=True)
    p = hf_hub_download(repo, f, local_dir=f'{T}/hf'); dst = f'{M}/{sub}/{os.path.basename(f)}'
    if not os.path.exists(dst): os.symlink(p, dst)
WM = 'wan2.1-i2v-14b-480p-Q3_K_S.gguf' if COLAB else 'wan2.1-i2v-14b-480p-Q4_K_M.gguf'   # Colab : 12 Go de RAM, le Q4 (11,3 Go) ne tient pas
get('city96/Wan2.1-I2V-14B-480P-gguf', WM, 'diffusion_models')
get('Kijai/WanVideo_comfy_GGUF', 'InfiniteTalk/Wan2_1-InfiniteTalk_Single_Q8.gguf', 'diffusion_models')
get('Kijai/WanVideo_comfy', TE, 'text_encoders')
get('Kijai/WanVideo_comfy', 'Wan2_1_VAE_bf16.safetensors', 'vae')
get('Kijai/WanVideo_comfy', 'Lightx2v/lightx2v_I2V_14B_480p_cfg_step_distill_rank64_bf16.safetensors', 'loras')
get('Comfy-Org/Wan_2.1_ComfyUI_repackaged', 'split_files/clip_vision/clip_vision_h.safetensors', 'clip_vision')
L('models ok', int(time.time() - t0)); sh(f'df -h {T} | tail -1')
def start(cache_none=True):
    extra = (' --disable-smart-memory' + (' --cache-none' if cache_none else '')) if COLAB else ''
    p = subprocess.Popen(f'{PY} main.py --listen 127.0.0.1 --port 8188 --disable-auto-launch' + extra, shell=True, cwd=C,
                         stdout=open(f'{W}/comfy.txt', 'a'), stderr=subprocess.STDOUT)
    for _ in range(300):
        try: urllib.request.urlopen('http://127.0.0.1:8188/system_stats', timeout=2); break
        except Exception: time.sleep(2)
    L('server up', int(time.time() - t0)); return p
srv = start()
def api(path, data=None):
    req = urllib.request.Request('http://127.0.0.1:8188' + path, data=json.dumps(data).encode() if data else None, headers={'Content-Type': 'application/json'})
    try: return json.loads(urllib.request.urlopen(req, timeout=60).read())
    except urllib.error.HTTPError as e: L('HTTP', e.code, e.read()[:3000]); raise
NEG = 'bright tones, overexposed, static, blurred details, subtitles, worst quality, low quality, JPEG artifacts, ugly, deformed face, extra fingers, photorealistic'
from PIL import Image
DEF = 'A stylised video game character talks to the camera with lively exaggerated facial expressions and small head and hand gestures; the camera stays still.'
def wait(pid):
    while True:
        time.sleep(5); h = api(f'/history/{pid}')
        if pid in h:
            st = h[pid].get('status', {})
            if st.get('status_str') == 'error': L('ERREUR', json.dumps(st.get('messages', []))[-3000:])
            return
if COLAB:
    for d in sorted({j.get('desc', DEF) for j in JOBS}):
        P0 = {'9': {'class_type': 'WanVideoTextEncodeCached', 'inputs': {'model_name': TE, 'precision': 'bf16', 'positive_prompt': d, 'negative_prompt': NEG,
               'quantization': 'fp8_e4m3fn', 'use_disk_cache': True, 'device': 'gpu'}}, 'p': {'class_type': 'PreviewAny', 'inputs': {'source': ['9', 2]}}}
        wait(api('/prompt', {'prompt': P0})['prompt_id'])
    L('textes encodés', int(time.time() - t0))
    srv.kill(); subprocess.run('pkill -f "main.py --listen"', shell=True); time.sleep(5); srv = start()   # 21/12 : sans --cache-none le modèle était rechargé en double -> OOM au 2e clip ; repart à vide : toute la RAM pour le gros modèle
def run_job(j):
    global srv
    t = time.time()
    VW, VH = int(j.get('w', 384 if COLAB else 448)), int(j.get('h', 672 if COLAB else 784))   # Colab : 384x672 (~40 % plus rapide), agrandi au montage   # 21/12 : 448x784 (~20 % plus rapide, comme Ton Corps Si)
    try:
        urllib.request.urlretrieve(j['url'], '/tmp/in.jpg')
        Image.open('/tmp/in.jpg').convert('RGB').resize((VW, VH), Image.LANCZOS).save(f'{C}/input/in.png')
        FW = 81
        if j.get('mode') != 'i2v':
            urllib.request.urlretrieve(RAW + j['prompt'], f'{C}/input/in.wav')
            import wave, math
            with wave.open(f'{C}/input/in.wav') as wf: dur = wf.getnframes() / wf.getframerate()
            FW = min(81, 4 * math.ceil(dur * 25 / 4) + 1)   # fenêtre à la taille de la voix (une réplique courte ne calcule plus 81 images)
            L(j['out'], 'voix', round(dur, 2), 's -> fenêtre', FW)
        P = {
         '1': {'class_type': 'LoadImage', 'inputs': {'image': 'in.png'}},
         '2': {'class_type': 'LoadAudio', 'inputs': {'audio': 'in.wav'}},
         '3': {'class_type': 'CLIPVisionLoader', 'inputs': {'clip_name': 'clip_vision_h.safetensors'}},
         '4': {'class_type': 'WanVideoVAELoader', 'inputs': {'model_name': 'Wan2_1_VAE_bf16.safetensors', 'precision': 'fp16'}},
         '5': {'class_type': 'WanVideoLoraSelect', 'inputs': {'lora': 'lightx2v_I2V_14B_480p_cfg_step_distill_rank64_bf16.safetensors', 'strength': 1.0, 'low_mem_load': False, 'merge_loras': False}},
         '6': {'class_type': 'WanVideoBlockSwap', 'inputs': {'blocks_to_swap': int(j.get('swap', 5 if COLAB else 10)), 'offload_img_emb': False, 'offload_txt_emb': False}},
         '7': {'class_type': 'MultiTalkModelLoader', 'inputs': {'model': 'Wan2_1-InfiniteTalk_Single_Q8.gguf'}},
         '8': {'class_type': 'WanVideoModelLoader', 'inputs': {'model': WM, 'base_precision': 'fp16', 'quantization': 'disabled',
               'load_device': 'main_device' if COLAB else 'offload_device', 'attention_mode': 'sdpa', 'block_swap_args': ['6', 0], 'lora': ['5', 0], 'multitalk_model': ['7', 0]}},
         '9': {'class_type': 'WanVideoTextEncodeCached', 'inputs': {'model_name': TE, 'precision': 'bf16',
               'positive_prompt': j.get('desc', DEF),
               'negative_prompt': NEG, 'quantization': 'fp8_e4m3fn' if COLAB else 'disabled', 'use_disk_cache': True, 'device': 'gpu'}},
         '10': {'class_type': 'DownloadAndLoadWav2VecModel', 'inputs': {'model': 'TencentGameMate/chinese-wav2vec2-base', 'base_precision': 'fp16', 'load_device': 'main_device'}},
         '11': {'class_type': 'WanVideoClipVisionEncode', 'inputs': {'clip_vision': ['3', 0], 'image_1': ['1', 0], 'strength_1': 1.0, 'strength_2': 1.0, 'crop': 'center', 'combine_embeds': 'average', 'force_offload': True}},
         '12': {'class_type': 'MultiTalkWav2VecEmbeds', 'inputs': {'wav2vec_model': ['10', 0], 'audio_1': ['2', 0], 'normalize_loudness': True, 'num_frames': 400, 'fps': 25.0,
               'audio_scale': 1.0, 'audio_cfg_scale': 1.0, 'multi_audio_type': 'para'}},
         '13': {'class_type': 'WanVideoImageToVideoMultiTalk', 'inputs': {'vae': ['4', 0], 'width': VW, 'height': VH, 'frame_window_size': FW, 'motion_frame': 9,
               'force_offload': False, 'colormatch': 'disabled', 'start_image': ['1', 0], 'clip_embeds': ['11', 0], 'mode': 'infinitetalk', 'tiled_vae': True}},
         '14': {'class_type': 'WanVideoSampler', 'inputs': {'model': ['8', 0], 'image_embeds': ['13', 0], 'steps': int(j.get('steps', 4)), 'cfg': 1.0, 'shift': 11.0, 'seed': 2, 'force_offload': not COLAB,
               'scheduler': j.get('sched', 'lcm'), 'riflex_freq_index': 0, 'text_embeds': ['9', 0], 'multitalk_embeds': ['12', 0], 'rope_function': 'comfy'}},
         '15': {'class_type': 'WanVideoPassImagesFromSamples', 'inputs': {'samples': ['14', 0]}},
         '16': {'class_type': 'VHS_VideoCombine', 'inputs': {'images': ['15', 0], 'audio': ['2', 0], 'frame_rate': 25, 'loop_count': 0, 'filename_prefix': j['out'],
               'format': 'video/h264-mp4', 'pix_fmt': 'yuv420p', 'crf': 17, 'save_metadata': False, 'trim_to_audio': True, 'pingpong': False, 'save_output': True}},
        }
        if j.get('mode') == 'i2v':   # plan d'action sans voix : Wan 2.1 I2V classique (vitesse normale), image de fin facultative
            for k in ('2', '7', '10', '12', '13', '15', '16'): P.pop(k)
            P['8']['inputs'].pop('multitalk_model')
            P['13'] = {'class_type': 'WanVideoImageToVideoEncode', 'inputs': {'width': VW, 'height': VH, 'num_frames': int(j.get('frames', 49)), 'noise_aug_strength': 0.0,
                       'start_latent_strength': 1.0, 'end_latent_strength': 1.0, 'force_offload': True, 'vae': ['4', 0], 'clip_embeds': ['11', 0], 'start_image': ['1', 0],
                       'fun_or_fl2v_model': False, 'tiled_vae': True}}
            if j.get('last'):
                urllib.request.urlretrieve(RAW + j['last'], '/tmp/end.jpg')
                Image.open('/tmp/end.jpg').convert('RGB').resize((VW, VH), Image.LANCZOS).save(f'{C}/input/end.png')
                P['17'] = {'class_type': 'LoadImage', 'inputs': {'image': 'end.png'}}; P['13']['inputs']['end_image'] = ['17', 0]
            P['14']['inputs'].pop('multitalk_embeds'); P['14']['inputs']['shift'] = 5.0
            P['15'] = {'class_type': 'WanVideoDecode', 'inputs': {'vae': ['4', 0], 'samples': ['14', 0], 'enable_vae_tiling': True, 'tile_x': 272, 'tile_y': 272, 'tile_stride_x': 144, 'tile_stride_y': 128}}
            P['16'] = {'class_type': 'VHS_VideoCombine', 'inputs': {'images': ['15', 0], 'frame_rate': 16, 'loop_count': 0, 'filename_prefix': j['out'],
                       'format': 'video/h264-mp4', 'pix_fmt': 'yuv420p', 'crf': 17, 'save_metadata': False, 'pingpong': False, 'save_output': True}}
        pid = api('/prompt', {'prompt': P})['prompt_id']
        while True:
            time.sleep(10); h = api(f'/history/{pid}')
            if pid in h:
                st = h[pid].get('status', {})
                if st.get('status_str') == 'error': L('ERREUR', json.dumps(st.get('messages', []))[-3000:])
                break
        outs = sorted(glob.glob(f'{C}/output/{j["out"]}*.mp4'), key=os.path.getmtime)
        outs = [o for o in outs if not o.endswith('-audio.mp4')] or outs
        if outs: shutil.copy(outs[-1], f"{W}/{j['out']}.mp4"); L('ok', j['out'], int(time.time() - t), 's'); return True
        L('echec', j['out'], int(time.time() - t), 's')
    except Exception:
        L('echec', j['out'], traceback.format_exc()[-1500:])
    return False
for j in JOBS:
    if not run_job(j):   # 21/12 : un plantage (OOM) ne doit plus faire échouer tous les clips suivants
        L('redémarrage de ComfyUI puis 2e essai', j['out'])
        srv.kill(); subprocess.run('pkill -f "main.py --listen"', shell=True); time.sleep(5); srv = start(); run_job(j)
L('--- comfy ---'); L(open(f'{W}/comfy.txt', errors='ignore').read()[-5000:])
L('fini', int(time.time() - t0), 's')
