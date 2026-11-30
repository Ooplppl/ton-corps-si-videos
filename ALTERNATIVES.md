# Chaîne style Zelva — sources gratuites (testées le 29-30/11/2026)

## Chaîne principale (en place)
1. Images : **Agnes AI** (agnes-image-2.5-flash, gratuit, secret AGNES_API_KEY) via `scripts/gen.py` / workflow `images`.
2. Animation : **Wan 2.2 TI2V-5B (FastWan, 3 étapes)** sur les **machines CPU gratuites de GitHub Actions** (dépôt public = minutes non comptées), 14 jobs en parallèle, workflow `anim` + `scripts/wan_shard.py`. ~20-25 min par clip de 2 s (480x832).
3. Netteté : **Real-ESRGAN realesr-animevideov3** -> 1080x1920.
4. Montage : voix + fond vocal halal + sous-titres jaunes (fait par Claude).

## Secours si quelque chose casse
### Images
- **Pollinations** (FLUX) : anonyme = petit + logo ; avec clé gratuite (enter.pollinations.ai, secret POLLINATIONS_TOKEN) = sans logo. Déjà branché dans gen.py.
- **ElevenLabs** compte gratuit : 3 images/jour (Seedream 5 lite).
- **vidIQ** : ~22 crédits/image (150 crédits/mois) -> dépannage seulement.
- **Gemini (Google AI Plus)** : Nano Banana, mais seulement avec le PC allumé (Claude in Chrome).
- **Stable Diffusion local** (CPU) : marche mais qualité faible.

### Animation
- **Hugging Face ZeroGPU** (espaces Wan 2.2 / Wan 2.1 / LTX) : 2 min/jour sans compte, 3,5 min avec compte gratuit (secret HF_TOKEN) -> 3-5 clips/jour. Script `scripts/hfvid.py`.
- **Kaggle** (compte tktpas4) : 30 h GPU/semaine, mais file d'attente « Queued » très longue constatée. Scripts `kaggle_run.py` / `kaggle_kernel.py`.
- **Agnes vidéo** (agnes-video-2.5-flash, mode keyframe) : gratuit mais « queue full » en permanence lors des tests.
- **LTX-Video 2B sur CPU GitHub** : marche (~12 min/clip) mais visages déformés -> dernier recours.
- **Animation 2.5D en code** (détourage + profondeur + respiration) : toujours dispo, 0 dépendance.
- **Google AI Plus (Veo 3.1 Fast)** : 2 vidéos/jour, PC allumé uniquement.
- Payant / crédits d'essai (NE PAS utiliser sans accord) : Modal (5 $/mois sans carte), Lightning AI (crédit unique), SageMaker Studio Lab (4 h/jour mais manuel), Colab (manuel).

## Capacité estimée
- 1 vidéo (28 plans) ≈ 1 h avec 14 machines.
- GitHub gratuit : 20 jobs simultanés max -> ~45 clips/heure -> 5 vidéos/jour faisables la nuit (~3-4 h).
