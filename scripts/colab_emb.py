"""Encode les textes des clips Colab sur GitHub (16 Go de RAM) -> colab/emb.pt, pour que Colab gratuit (12 Go de RAM) n'ait pas à charger
le gros encodeur de texte (c'est là qu'il plantait : « Environnement d'exécution déconnecté »)."""
import json, torch
from diffusers import WanImageToVideoPipeline
BASE = 'Wan-AI/Wan2.2-I2V-A14B-Diffusers'
J = json.load(open('colab_jobs.json'))
if not J:
    P = json.load(open('prompts/hfk3ag.json'))['videos']
    J = [{'prompt': P[k]['prompt'], 'out': 'test__colab_' + k} for k in ('w14_eat', 'w14_walk')]
pipe = WanImageToVideoPipeline.from_pretrained(BASE, transformer=None, transformer_2=None, vae=None, torch_dtype=torch.bfloat16)
E = {}
with torch.no_grad():
    for j in J:
        E[j['out']] = pipe.encode_prompt(prompt=j['prompt'], do_classifier_free_guidance=False, device='cpu', dtype=torch.bfloat16)[0].to(torch.float16); print('ok', j['out'], tuple(E[j['out']].shape), flush=True)
torch.save(E, 'colab/emb.pt')
