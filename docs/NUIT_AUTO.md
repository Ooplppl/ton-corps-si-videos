# Production automatique de nuit : 5 vidéos par jour (sans demander d'autorisation)

Chaque étape est lancée par une tâche programmée dans une session neuve. Toujours répondre en français.
Date du lot `D` = date du jour de PUBLICATION (AAAAMMJJ), c'est-à-dire le lendemain de l'étape 1.

## 0. Installation (début de chaque étape)
```
git clone --depth 1 https://github.com/Ooplppl/ton-corps-si-videos /home/claude/ton-corps-si-videos   # ou git pull
pip install -q --break-system-packages faster-whisper soundfile opencv-python-headless
mkdir -p /home/claude/tcs /tmp/pp
```
La police est dans scripts/fonts/baloo.ttf ; gen7.py lit tous les plans/plans*.json et bad_clips.json du dépôt.

## Étape 1 (soir, ~20 h 45) : sujets + scripts
0. Lire docs/STYLE_GUIDE.md (rythme, hook, transitions, pastilles numérotées, ton) et l'appliquer.
1. Lire textes/sujets_faits.md : ne JAMAIS refaire un sujet. Choisir 5 sujets « corps humain / science du corps » variés
   (organes, réflexes, sens, sommeil, digestion, os, muscles, peau, cerveau, sang, immunité…), forme « Et si… ? » ou « Pourquoi… ? ».
   Interdits (halal) : vulgarité, sujets religieux sensibles, théorie de l'évolution, violence ou blessures gores, sexualité/puberté, drogues/alcool. Rester exact et prudent (pas de conseil médical risqué).
2. Écrire textes/nuit/D.json en suivant EXACTEMENT le modèle de scripts/plan8.py (tcs07-09) :
   10 phrases (~190-210 mots, tutoiement, 1re phrase = titre, petite blague sèche, chiffre concret, fin en clin d'œil, pas d'« abonne-toi »),
   hook (gros plan {FACE}… + réaction), L = 9 lignes (phrases 2 à 10), 1 ou 2 plans par ligne : [image, étiquette courte ou null, une seule action simple].
   PERSONNAGES (7/12) : ceux de l'utilisateur. "hero" = C3 (garçon au bonnet, défaut), C1 scientifique, C2 exploratrice, C4 sportif, C5 petit enfant ; varier selon le sujet. Anciens : B, G, A.
   (Ancienne règle : blanc par défaut.) Champ "hero" par vidéo : "B" garçon blanc (défaut), "G" fille blanche, "A" garçon d'origine ;
   on peut varier de temps en temps. {BOY} désigne le personnage choisi. Design simplifié, plat et minimaliste (fiches ref_B2 / ref_G2) : moins de détails = images plus régulières et animations qui se déforment moins. Personnages originaux, jamais ceux de Kurzgesagt.
   MASCOTTES (fiches de l'utilisateur) : {BRAIN} {HEART} {WBC} {GERM} {RBC} {NEURON} {STOMACH} → à utiliser dès qu'un de ces organes/cellules apparaît, au lieu d'un dessin libre.
   Le personnage {BOY} sur ~40 % des plans, le renard {FOX} 1 à 3 fois, au plus 2 personnages principaux.
   {CROWD} seulement quand la scène s'y prête (classe, rue, cantine…). ~12-14 plans par vidéo (quota Kaggle).
   HOOK façon Kurzgesagt (obligatoire) : champ "hook_motion" = [action gros plan, action réaction], grandes actions expressives (tête, yeux, cheveux, fond qui tourbillonne, particules).
   plan_nuit en fait 2 clips Kaggle par vidéo (tcsNN_hA/hB, en tête de file) ; gen7 les joue avec rayons, bokeh en parallaxe, titre qui claque, sortie en zoom-blur.
   HOOK v8 (analyse d'un short Kurzgesagt, conseillé) : "hook_style": "k". hook[0] = UN sujet symbolique lumineux centré sur fond presque noir étoilé (pas de gros plan de visage),
   hook[1] = la même scène transformée (un objet arrive, le sujet change). gen7 : spirale qui tourne derrière (seulement sur le fond sombre), titre lettre par lettre qui rebondit en 3D,
   la 2e scène tombe d'en haut avec rebond + bouffée de fumée + flash, sortie zoom-blur. Le hook = une transformation continue, pas un simple changement d'image.
   Champs aussi : sujet, titre (≤ 60 car.), description (2 phrases + 3-5 hashtags FR, ex. #corpshumain #science #shorts).
3. `python3 scripts/plan_nuit.py D` puis commit + push → les workflows assets (images Agnes) et voices (voix Gemini « Puck », 1 requête par vidéo puis découpe par phrase ; secret GEMINI_API_KEY) démarrent seuls.

## Étape 2 (~23 h 35) : images-clés
1. `git pull`. Vérifier que toutes les images de plans/motion_D.json existent dans images/tcsp (sinon `gh workflow run assets.yml` et reprogrammer +45 min).
2. Contrôle visuel UNIQUEMENT des images avec personnages ("perso": true) : UNE planche groupée (vignettes ~300 px). Raté (visage, yeux, membres, couleur de peau, objet humanisé) → simplifier le prompt dans textes/nuit/D.json, supprimer l'image, relancer plan_nuit.py D + push.
3. `python3 scripts/plan_nuit.py D motion`, commit + push, puis lancer le 14B sur 2 sessions Kaggle : `gh api -X POST repos/ooplppl/ton-corps-si-videos/actions/workflows/kaggle_ag.yml/dispatches -f ref=main -f 'inputs[slug]=tcs-wan14' -f 'inputs[part]=0/2'` et la même avec `slug=tcs-wan14b part=1/2` (~8 min par clip, quota 30 h/semaine ; le 5B kaggle.yml n'est plus utilisé).

## Étape 3 (~4 h 15) : contrôle des clips
1. `git pull`. `python3 scripts/qa_clips.py videos/hfk3` sur tous les plans du lot.
2. Contrôle visuel seulement des clips avec personnages + des clips signalés : planches groupées (6 images par clip), visages, yeux, membres, peau, foule du fond.
3. Raté → `python3 scripts/plan_nuit.py D redo <nom> "<action plus simple>"`, push, relancer kaggle_ag.yml (une seule fois ; ensuite bad_clips.json).

## Étape 4 (~7 h 45) : montage + publication
1. `git pull`. Clips relancés encore ratés (ou absents) → leur nom dans bad_clips.json (gen7 anime alors l'image fixe dans le code).
2. Pour chaque vidéo : `FLAT=0 python3 scripts/gen7.py tcsNN` → /home/claude/out7/tcsNN_v7.mp4. Regarder 6-8 images par vidéo (planche groupée).
3. Compresser sous 7,5 Mo (ffmpeg, 2 passes si besoin), copier dans publish/, commit + push.
4. Google Drive : envoyer, partager par lien.
5. Programmation (créneaux du jour D : 12 h, 14 h 30, 17 h, 19 h 30, 21 h) — Buffer et vidIQ gratuits sont chacun limités à 3 YouTube/jour :
   YouTube = 3 vidéos via vidIQ (vidiq_video_upload → vidiq_social_post_draft_create, public, catégorie 27 → vidiq_social_post_publish, compte @toncorpsi UC9Ynidg7gGoSo5iX9bRQ4HQ ; le compteur vidIQ repart à 9 h Paris)
   + 2 vidéos via Buffer (channel YouTube 6b03cbd08541f09ecb70a509, type short, catégorie 27).
   TikTok = les 5 via Buffer (channel 6b0f619b8541f09ecb1340e1 « ton.corps.si »). Les comptes TikTok lnc.* de vidIQ ne sont PAS ceux de la chaîne.
   Vidéos uploadées depuis https://raw.githubusercontent.com/ooplppl/ton-corps-si-videos/main/publish/tcsNN.mp4 (upload_asset Buffer / vidiq_video_upload).
6. Ne jamais rien payer ; ne jamais toucher aux vidéos déjà publiées. Envoyer un court bilan à l'utilisateur.

## Règles du 11/12 (analyse de 9 Shorts Kurzgesagt + guides Wan 2.2)
- TEXTE : passer les 10 phrases au skill de l'utilisateur anthropic-skills:humanizer (outil Skill). Sinon appliquer ses règles à la main :
  pas de « ce n'est pas X, c'est Y », pas de phrase de chute toute faite, pas d'ouverture mise en scène, pas de listes de trois forcées, pas de tirets partout,
  pas d'exagération ni de ton pub, pas de mots « IA » (fascinant, incroyable, véritable, crucial…). Écrire comme on parle à un pote, phrases simples.
  Les chiffres dits en mots ou en chiffres (deux, 25 %, 1 sur 4…) deviennent des badges qui comptent dans gen7 : en mettre 2 ou 3 par vidéo.
- MISE EN SCÈNE : 3 ou 4 « scènes » par vidéo au lieu d'une image différente à chaque plan. Dans une scène, les plans suivants commencent par « SAME: »
  suivi du SEUL changement (l'organe s'allume, une flèche apparaît, le personnage réagit) : plan_nuit donne le plan précédent en référence à Agnes
  (même cadrage, même fond, même pose) et gen7 fait un fondu doux au lieu d'une coupe. Le personnage {BOY} JOUE (réagit, bulle de pensée, petit gag).
  Vue « rayons X » souvent : le corps de {BOY} en silhouette translucide, l'organe qui brille dedans.
- COULEURS : environ 2 plans sur 3 sur fond bleu nuit / violet foncé presque noir avec une lueur ronde derrière le sujet ; sinon bleu ciel ou lavande doux en dégradé.
  Jamais de cyan fluo, de gris, ni de vrai décor réaliste (parc, rue, chambre détaillée). Sujet lumineux (rose, magenta, jaune-orange). Décrit dans S de plan_nuit.
- PERSONNAGES : on garde ceux de l'utilisateur, un "hero" différent d'une vidéo à l'autre selon le sujet.
- WAN 2.2 (I2V) : l'action de chaque plan = UNE action courte et précise (verbe + ce qui bouge + direction), ex. « The heart squeezes twice and pumps red dots up the tube ».
  plan_nuit ne redécrit plus l'image : il ajoute caméra + nombre exact de personnages + « nobody enters or leaves the frame » (avec CFG 1 le négatif ne sert à rien).
- ÉTIQUETTES : badge en haut de l'image (gen7, PILL_Y = 13 % de la hauteur) : laisser le tiers haut des images assez vide.
- 12/12 (retours de l'utilisateur sur tcs27-31) :
  - Couleurs bizarres sur certains clips (lune verte et rouge) : venait de la correction de couleur image par image de gen7 (lut_to), trop forte quand le cadrage du clip change. Limitée à ±24 niveaux.
  - Ralenti : le 14B avec Lightning bouge lentement. gen7 lit maintenant les clips à 26 i/s (ouvertures à 30) et les prompts Wan demandent « quick lively motion at normal speed (not slow motion) ».
  - Yeux différents de la DA : c'est l'image Agnes. S impose maintenant des visages « exactement comme la fiche du personnage » et aucun œil sur les objets ou organes (sauf mascotte).
  - Texte dans l'image (« SAVE » sur le cerveau) : ne pas écrire dans les prompts d'image d'objets qui portent du texte (bouton « save », panneau, écran) ; décrire une icône (disquette, flèche, coche).
  - Ouvertures : objets symboliques qui ressemblent à une silhouette (cheveu en boucle, lune avec bulle) → Wan en fait des personnages. Choisir des objets bien ronds et simples.
- 13/12 (retours sur tcs32-36, lot raté) :
  - TOUJOURS la méthode complète : TOUS les plans en Wan 14B (ouvertures comprises), Kaggle 2 sessions lancées tôt + Colab en renfort. Jamais d'images fixes pour gagner du temps, jamais de test « calques » (méthode Nik Popov rejetée par l'utilisateur : « trop moche »).
  - Ouverture : une vraie mini-histoire (objet → transformation) animée par Wan ; les images d'ouverture ne doivent contenir AUCUNE personne. Plus de « bouffée de fumée » blanche dans gen7 (supprimée).
  - Contrôle des clips : planches avec des images d'au moins 160 px de large et 4 images par clip, regarder chaque visage (un enfant a pris une tête de chien dans tcs33_03a, raté au contrôle).
  - Contrôle des images : TOUTES les images, pas seulement celles avec personnages (un doigt avait un visage dans tcs32_03a).
