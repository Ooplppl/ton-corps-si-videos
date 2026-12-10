---
name: ton-corps-si-style
description: Guide de style des shorts « Ton Corps Si… » (vulgarisation du corps humain, vertical 9:16), tiré de l'analyse de 7 shorts de référence de grandes chaînes de vulgarisation animée. À lire avant d'écrire un lot (textes/nuit/D.json) ou de toucher au montage (scripts/gen7.py).
---

# Guide de style « Ton Corps Si… »

Source : analyse plan par plan de 7 shorts de référence (52 à 71 s, 480×854, 9:16) envoyés par l'utilisateur le 8/12.
On reprend le RYTHME, la MISE EN SCÈNE et les PROCÉDÉS. Jamais leurs personnages, leurs dessins ni leurs titres :
nos personnages et mascottes sont ceux de l'utilisateur (fiches ref_C*, ref_M_*, renard ref_FX).

## Chiffres mesurés
| Mesure | Références | Règle pour nous |
|---|---|---|
| Durée | 52–71 s (moy. 61 s) | 55–65 s |
| Coupes franches | 3 à 11 par vidéo (~7/min) | peu de coupes sèches |
| Nouvelle idée visuelle | toutes les 2–4 s | 1 plan par phrase, 2 si phrase > 4 s |
| Hook | 0–3 s, UNE action continue sous le titre | voir plus bas |
| Volume moyen | −15 à −24 dB (voix + effets) | loudnorm −14 LUFS |

## Hook (0–3 s)
- Le titre-question est déjà là à la 1re image, ou il s'écrit en moins d'1 s. Gros, sur 2–3 lignes, en haut de l'image, avec un mot-clé énorme.
- Sous le titre, UNE action forte et continue : un laser qui sort, une haltère qu'on soulève, une silhouette qui tourne, un objet qui se transforme. Pas une image fixe.
- Fond très contrasté : soit sombre (navy / violet / noir) avec un sujet lumineux, soit couleur vive unie.
- Vers 2–3 s, la scène se TRANSFORME (un objet arrive, un zoom traverse) plutôt que de couper.

## Corps de la vidéo
- Un seul sujet central, gros et lisible, sur un fond simple (aplat, dégradé, motif hexagonal ou points).
- Transitions par le MOUVEMENT : zoom qui traverse, glissé latéral (whip), objet qui remplit l'écran, loupe/cercle qui s'ouvre. Coupe sèche seulement pour une chute comique.
- Étiquettes en pastilles arrondies (« Dopamine », « Gravité »). Étapes numérotées : rond jaune avec 1, 2, 3 collé à la pastille (étiquette « 1 Payer » dans le JSON).
- Chiffres mis en scène : gros nombre dans une pastille (prix, compte, pourcentage).
- Mascottes et personnages récurrents qui réagissent (sueur, sursaut, clin d'œil) : ils rendent les explications drôles.
- Sous-titres : 2 mots à la fois, blancs, centrés aux 3/4 de la hauteur, jamais sur le visage.

## Ton du texte
- 1re phrase = la question du titre. Puis du concret tout de suite (« Tu tournes dix fois… »).
- Une blague sèche ou une réplique d'un personnage dans une bulle toutes les 15–20 s.
- Fin : une chute courte et un peu culottée, ou une grosse carte texte (« Et si… ? »). Pas d'« abonne-toi ».

## Son (règle halal de la chaîne)
- Les références ont une musique ; PAS NOUS : pas de musique instrumentale. Voix + bruitages courts (whoosh à chaque transition, pop sur chaque étiquette, boum sur le hook).

## Où c'est appliqué dans le code
- scripts/gen7.py : hook v8 (`hook_style: "k"`, spirale, titre qui rebondit, chute + fumée), pastilles numérotées (`"1 Texte"`), transitions loupe / flash / whip, sous-titres 2 mots.
- scripts/plan_nuit.py : personnages {BOY} (héros C1–C5), mascottes {BRAIN} {HEART} {WBC} {GERM} {RBC} {NEURON} {STOMACH}, renard {FOX}.
- docs/NUIT_AUTO.md : procédure de nuit (renvoie à ce guide).

## Méthode de travail (de la référence à la vidéo finie)
1. **Outils** (déjà en place dans le dépôt) : FFmpeg (coupe, compression, export), faster-whisper (minutage des sous-titres), gen7.py (montage et motion design en code, rôle d'un Remotion), Agnes (images-clés), Wan 2.2 et AnimeGen sur Kaggle (animation), edge-tts Rémy (voix).
2. **Dossiers** : références dans `refs/` (vidéos d'inspiration, jamais republiées), fiches personnages/mascottes dans `images/tcsp/ref_*`, rushs/clips dans `videos/hfk3` (Wan) et `videos/hfk3ag` (AnimeGen), exports dans `publish/`.
3. **Extraire un style** : 1 à 5 vidéos du même style ; mesurer durée, coupes (ffmpeg scene > 0.3), planche des 4 premières secondes (3 img/s) et planche générale (1 img/4 s) ; noter hook, titres, sous-titres, étiquettes, transitions, ton, son ; mettre à jour CE guide plutôt que tout réexpliquer.
4. **Appliquer par étapes, en validant à chaque fois** :
   a. texte + découpage (D.json) → b. images-clés (planche des images avec personnages) → c. clips (planche 4 images/clip : visage, membres, texte parasite, mains qui entrent) → d. aperçu des 3 premières secondes (hook) → e. montage complet → f. compression < 7,5 Mo → g. programmation.
   CONTRÔLE OBLIGATOIRE à chaque génération (demande de l'utilisateur) : planche des clips puis planche de la vidéo finale (PAS les images-clés : trop de crédits) (1 image / 2,5 s). Tout ce qui n'est pas bon est refait avant d'envoyer.
   Montrer à l'utilisateur au moins le hook (étape d) avant de tout monter quand il est là.
5. **Retouches ciblées** : un retour = un réglage précis (vitesse d'un zoom, style du titre, un clip à refaire avec une action plus simple), pas tout refaire. Un clip raté deux fois → image fixe animée en code (bad_clips.json).
6. **Animation** : Wan 2.2 14B (I2V A14B GGUF Q4 + LoRA Lightning, 4 étapes, 65 images, kaggle_kernel_w14.py, 2 sessions Kaggle en parallèle, ~8 min par clip) depuis le 9/12 ; le 5B est abandonné (visages qui disparaissent). Wan seulement (décision de l'utilisateur, 8/12) ; AnimeGen abandonné (trop lent sur le T4 gratuit). Jamais le nom d'une marque dans les consignes d'animation (le modèle l'écrit à l'écran).

## Qualité d'animation (corrections du 8/12 sur le 5B — historique ; le réglage HQ et le nettoyage FLAT sont abandonnés : montage avec FLAT=0)
Défauts constatés : couleurs qui bavent, personnages qui glissent sans marcher, visages déformés, gestes qui ne se font pas (il « mange » sans bouger la main).
1. **Plans avec personnage → réglage HQ** : 704×1280 (résolution native de Wan 2.2 TI2V-5B), 20 étapes, CFG 5, pas d'accentuation après agrandissement. Plans sans personnage (organes, schémas) : 480×832, 12 étapes (plus rapide).
2. **Consignes « sur place »** : le personnage ne marche jamais, ne se déplace pas ; pieds plantés ; seuls bras, tête et visage bougent. Pas de « walks », « runs », « steps out » dans les actions.
3. **Gestes écrits en entier** : décrire le trajet de la main (« lève la fourchette de l'assiette jusqu'à sa bouche, mâche, la repose ») au lieu d'un verbe vague (« mange »).
4. **Négatif renforcé** : smeared colors, deformed face, extra fingers, sliding feet, text, watermark.
5. **Nettoyage « aplats » au montage** (gen7, FLAT=1) : lissage qui garde les bords + rapprochement doux des couleurs de la palette de l'image-clé → plus de bavures.
6. **Coupe de fin** (clip_trim.json) quand un intrus n'entre qu'à la fin ; image fixe animée seulement après 2 échecs.
Test du 8/12 (même image, ancien vs nouveau réglage) : le garçon porte enfin la fourchette et la cuillère à la bouche, se tient la tête en reniflant, aucun intrus, couleurs nettes. Coût : environ 4 fois plus de calcul par plan avec personnage.

## Couleurs et ambiance (analyse du 9/12 : 3 shorts de référence vs nos tcs17-21)
Mesures (40 images par vidéo) : références saturation moyenne 0,71 (nous 0,60), 23 % de pixels sombres (nous 13 %),
teintes dominantes CYAN/TURQUOISE 22 % et VIOLET 32 % (nous : cyan 4 %, beaucoup d'orange/rouge/brun 19 %).
1. Aplats purs : pas de dégradés, pas de texture, pas de grain, pas de paillettes, pas de halos partout (nos images en avaient sur chaque plan).
2. Fond = un grand aplat (cyan vif, turquoise, menthe, rose vif) ou une nuit violet profond ; beaucoup de vide, UN seul sujet.
3. Palette : violet/pourpre + cyan/turquoise + rose/magenta, accents jaune-orangé ; très peu de brun/beige.
4. Étiquettes petites, près de l'objet, jamais sur un visage (gen7 : PILL_Y = 68,5 % de la hauteur, juste au-dessus des sous-titres).
5. Ne plus écrire « sparkles », « glowing », « glitter » dans les textes d'images (textes/nuit/D.json) ; le suffixe de style S de plan_nuit le dit déjà.
6. gen7 : plus de points/paillettes ajoutés par-dessus les plans ; étalonnage final saturation ×1,18, contraste ×1,06.
7. Kaggle 14B : tuile VAE pleine largeur (sinon coupure verticale avec deux teintes, vu sur tcs19) ; négatif « grainy, blotchy, painterly ».

## Voix (9/12)
Voix de la chaîne : Gemini « Puck », modèle gemini-3.8-flash-tts SANS consigne de style (ce modèle lit la consigne à voix haute), choix de l'utilisateur.
Tout le texte d'une vidéo en 1 requête (intonation continue) puis découpe par phrase (scripts/gemini_tts.py make, lancé par voices.yml) ; 10 requêtes/jour par modèle, bascule auto sur les 3 autres modèles.
Puck parle vite : ~45 s pour 150 mots → viser ~190-210 mots par vidéo pour revenir vers 55 s.
8. (9/12, complété 10/12) Les personnages ne parlent JAMAIS (la voix est un narrateur) : bouche fermée, pas de mouvement des lèvres ; les yeux gardent leur forme et leur regard (consignes MOVE/MOVEP/HMOVE + négatif du 14B). Les plans « réaction » décrivent un geste (bras, tête), pas une parole.
9. (9/12) Références de style Agnes pour les plans sans personnage principal : images/tcsp/ref_PAL.jpg (carte de bandes de couleur = palette mesurée sur les 3 shorts de référence, k-means 10 couleurs ; aucun dessin copié) + ref_DECOR1/ref_DECOR2 (nos décors validés). Jamais d'image tirée d'une vidéo de Kurzgesagt comme référence (Agnes recopierait leurs dessins).
10. (9/12) Décors de référence de l'utilisateur, version SIMPLE (comme les références : 3-5 gros objets, aplats, clair) : images/tcsp/ref_D_S_{chambre, piece_chaude, labo_tube, labo_capsule, espace, dehors, mer}.jpg, choisis par mots-clés du lieu (écrire le lieu en anglais). Les décors détaillés (ref_D_chambre_labo…) et les paysages chargés ne sont plus utilisés. Jamais un décor qui recopie une scène de Kurzgesagt (la cuisine jaune avec hotte bleue, étagère rose et bananes a été écartée).
11. (10/12) Yeux : en marchant (vue de profil), le 14B remplaçait les yeux ronds des personnages par des yeux réalistes. La consigne d'animation impose maintenant « même dessin d'yeux que l'image (points ronds ou ovales simples), jamais d'yeux réalistes, pas d'iris ni de cils ». Avec Lightning (CFG 1) la liste « à éviter » (négatif) n'a AUCUN effet : toutes les règles doivent être dans la consigne positive.
