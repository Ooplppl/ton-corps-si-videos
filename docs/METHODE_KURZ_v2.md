# Méthode « explainer animé » v2 : reproduire les 10 shorts de référence

Remplace les parties « décors », « personnages », « mise en scène », « infographies », « mouvements » et « couleurs » de METHODE_KURZ.md.
On garde de l'ancienne méthode : la voix, le son halal, les sous-titres mot par mot (whisper) et le cut-out rig (puppet.py) avec ses contrôles.

Base : 10 références (48544-46, 48559-62, 48585-87) comparées à 5 vidéos « tcs » (48633-37) :
- 24 images par vidéo pour la composition ;
- analyse à 15 images/s pour le mouvement, la caméra et les transitions ;
- palette plan par plan (275 plans) ;
- transcription mot par mot pour le son.

---

## 1. Diagnostic chiffré

| | Références | tcs (méthode actuelle) |
|---|---|---|
| Durée | 52 à 72 s | 37 à 48 s |
| Écran rempli par le sujet (médiane par plan) | **52 %** | **25 %** |
| Fonds détaillés (lieu, décor, motif) | 80 % des plans | 62 % |
| Teintes vives par plan | 3 | 2 |
| Caméra en mouvement | 27 à 52 % du temps | 54 à 73 % (push-in permanent) |
| Sens des zooms | moitié avant, moitié arrière | 65 à 82 % vers l'avant |
| Images totalement fixes | 11 à 32 % (médiane ≈ 22 %) | 12 à 15 % |
| Calques qui bougent dans un plan | 3 à 10 (perso, objets, particules, jauge, effets) | 1 ou 2 (texte qui poppe, léger zoom) |
| Débit de voix | 2,7 à 3,8 mots/s (anglais) | 3,3 à 4,2 mots/s (trop rapide en français) |
| Coupures dans la voix (> 0,35 s) | ≈ 11 par minute | 14 à 19 par minute (haché) |
| Bruitages / attaques sonores | ≈ 40 par minute | 72 à 83 par minute (un « pop » sur tout) |
| Fond sonore dans les blancs | 5 à 10 dB sous la voix (jamais de vrai silence) | 11 à 15 dB sous la voix (trous) |

**Ce que montre l'analyse image par image (15 i/s) :**
- **Références** : dans un passage de 1,2 s, TOUT bouge. Le canard marche avec de vraies poses de jambes, ses yeux changent de forme et une goutte de sueur apparaît. Les os tournent autour du crâne, les cubes tombent un par un avec un rebond, la jauge se vide, le chat donne un coup de patte, le liquide cyan grandit comme une matière vivante, la flèche se dessine, l'explosion pulse avec des rayons et des particules.
- **tcs** : dans un passage de 1,2 s, l'image des poumons est **parfaitement immobile**, le perso-autocollant est figé dans un coin et seul le texte apparaît. Les images IA sont des tableaux plats en un seul morceau, donc rien ne peut bouger dedans.

**Les 6 vraies causes :**
1. Le décor est une seule image IA plate : impossible d'animer ce qu'il y a dedans.
2. Les objets sont collés sur un dégradé, comme des autocollants : l'écran est vide à 75 %.
3. Il n'y a aucune bible de style verrouillée : on mélange réalisme lumineux, clip-art chibi et autocollants.
4. Le héros fait de la décoration, il n'agit pas.
5. La caméra bouge en permanence alors que les objets ne bougent pas. Les références font l'inverse.
6. Pas de structure visible et vidéos trop courtes.

---

## 2. Principe n°1 : « une phrase = un tableau composé ET découpé en calques »

Chaque plan est une illustration complète en 9:16, construite en **calques séparés** pour que chaque élément puisse bouger :

| Calque | Contenu | Qui le fait |
|---|---|---|
| 0. Fond | aplat, dégradé ou lieu plat, motif léger | code (aplat/dégradé/motif) ou IA (lieu SANS personnage ni objet principal) |
| 1. Décor arrière | meubles, collines, étoiles, grille | IA ou code |
| 2. Sujet principal | l'objet ou l'organe expliqué, **35 à 60 % de l'écran** | IA sur fond transparent, ou dessin vectoriel en code |
| 3. Persos | mascotte, héros, objets-personnages | cut-out rig (puppet.py) ou poses dessinées A/B/C |
| 4. Effets | particules, rayons, lueurs, lignes de vitesse, éclats | code |
| 5. Infos | étiquettes reliées, jauges, compteurs, chapitres, bulles | code |
| 6. Premier plan | objet coupé par le bord, main géante, vitre | IA ou code |

Règles :
- **Au moins 3 calques qui bougent indépendamment** dans chaque plan, plus l'animation d'entrée.
- **Sujet ≥ 35 % de l'écran** (médiane de la vidéo ≥ 50 %).
- Interdit : une carte chiffre seule sur un fond vide, le même plan répété avec juste le sous-titre qui change, ou une image IA « tout-en-un » qui ne bouge pas.

**Les formes simples se dessinent en code, pas en IA** : cubes, sphères, atomes, molécules, jauges, flèches, explosions, blobs, rayons, particules, cercles-loupes, vagues, bulles, graphiques. C'est 60 % de ce qu'on voit dans les références, et en code chaque morceau s'anime. L'IA sert seulement pour les persos, les lieux et les objets complexes (banane, cerveau, frigo).

---

## 3. Bible de style (à coller dans CHAQUE prompt d'image)

**Style** : illustration vectorielle plate façon motion design, formes géométriques arrondies, **aucun contour noir**, une ombre franche plate et au maximum un léger dégradé, reflets en formes pleines, **pas de 3D, pas de photoréalisme, pas d'effet « IA lumineuse et détaillée »**, sur fond transparent (sauf les lieux).

**Palette mesurée sur les références** (part des pixels) :
- Sombres : nuit **#0F071E** (16 %), indigo **#1E0B46** (12 %), violet **#381787** (12 %), violet vif **#653BD6** (5 %)
- Bleus : ciel **#45C0EF** (11 %), cyan pâle **#A6EFF0** (10 %), bleu **#4988D2** (6 %), ardoise **#494D7C** (6 %)
- Accents chauds : **orange #F59E20**, **jaune #F7E477**, **saumon #F39C97**, **rouge #CF4949**, **vert #54B55D**, **magenta #E15FC3** (2 à 4 % chacun)

Ce qui manque aux tcs : des **noirs-violets plus profonds** (54 % des plans des références ont un fond sombre) et surtout des **accents chauds** (orange, jaune, rouge, vert), qui sont les couleurs complémentaires du bleu-violet. Les tcs restent en cyan / violet / magenta, d'où leur côté « tout pareil ».

Règles :
- **3 teintes vives par plan** : un fond froid, un sujet d'une autre famille, et un accent chaud complémentaire.
- Contraste fort entre le sujet et le fond.
- Pas de blanc pur (utiliser #E7E7F5) ni de noir pur.
- Alterner : scènes « science » sur fond sombre avec des objets néon, scènes « quotidien » sur aplat clair saturé (cyan, jaune, orange, rose) avec un lieu plat détaillé.

**Humains** : proportions d'ado ou d'adulte (tête ≈ 1/6 du corps), petits yeux, nez en bouton, cheveux en un seul bloc, vêtements unis. **Jamais de chibi ni de gros yeux ronds de clip-art.**

**Objets-personnages** : l'objet garde sa forme exacte, avec juste 2 yeux et parfois une bouche. Pas de corps humain.

**Pour tenir le style gratuitement** :
- générer une fois une planche de style (3 objets, 1 lieu, la mascotte, sans texte) ;
- la donner en image de référence à chaque génération (Gemini / Nano Banana avec Google AI Plus, ou Agnes) avec le bloc « Style » ;
- jamais de texte dans les images IA.

---

## 4. Casting

- **Une mascotte de chaîne permanente** : un animal original, dans le style de la section 3. Elle est présente dans toutes les vidéos, change de tenue selon le sujet, et sert à **démontrer** chaque phénomène : on l'écrase, la congèle, la rétrécit ou l'envoie dans l'espace. Elle est riggée une fois et réutilisée partout.
- **Un humain « cobaye » par sujet** si besoin, avec les proportions adultes.
- **2 à 4 personnages-objets** acteurs de l'explication, chacun sur 1 à 3 plans d'affilée.
- Les persos ont plusieurs **dessins de visage** : yeux normaux, fermés, mi-clos, écarquillés, en spirale ; goutte de sueur, « ? », étoiles. Ils changent selon la réplique.

---

## 5. Script (≈ 65 s)

- **180 à 200 mots en français, à 3,0-3,2 mots/s** (les tcs allaient à 3,3-4,2 : trop rapide).
- **Environ 10 vraies pauses par minute** (0,4 à 0,6 s), placées après une révélation ou une blague. Le reste de la phrase est fluide, sans coupure entre les mots.
- **0-3 s : le hook**. Mascotte ou héros en gros plan dans une situation bizarre, avec un titre énorme.
- **Structure visible** (une seule par vidéo) : chapitres numérotés, options, chronologie (chaque étape dans une NOUVELLE scène) ou voyage dans un lieu.
- **Un fil rouge visuel** qui revient et évolue (une jauge, un compteur, le même organe qui change).
- Une démonstration avec la mascotte toutes les 15 s environ, avec une blague sèche.
- **Fin** : un retournement + le retour de l'image du début.

Format du découpage à produire AVANT les images :

```
P07 | 0:21.4-0:25.0 | « Ton diaphragme se contracte d'un coup. »
FOND : violet profond #1E0B46, halo rose derrière le sujet
SUJET (calque 2) : diaphragme-personnage, 55 % de l'écran
PERSOS (calque 3) : mascotte en bas à droite, se tient le ventre, yeux écarquillés sur « coup »
EFFETS (calque 4) : 3 traits de choc + mini-tremblement de 3 images sur « coup »
INFO (calque 5) : étiquette « Diaphragme » reliée par un trait, qui se dessine
ANIM : diaphragme écrasé Y 1 → 0,82 puis rebond (back.out) sur « coup » ; idle des autres calques
CAMÉRA : fixe (l'action suffit)
TRANSITION SORTIE : zoom dans la bouche de la mascotte
```

---

## 6. Animation : le niveau des références (règles chiffrées à 30 i/s)

### 6.1 Rien n'est jamais immobile (sauf pendant les pauses voulues)
- Chaque élément visible a une **animation de fond** : flottement de ±2 à 4 px sur 1,5 à 3 s (sinus), rotation de ±1 à 2°, respiration d'échelle de ±1,5 %, avec **des phases décalées** d'un élément à l'autre (jamais tous en même temps).
- Les particules et étoiles dérivent lentement, les lueurs pulsent (opacité ±15 % sur 1 à 2 s).
- **Pauses de lecture** : 20 à 25 % du temps, seule l'animation de fond tourne (pas d'entrée, pas de caméra).

### 6.2 Entrées et sorties (tout entre et tout sort, rien n'apparaît d'un coup)
| Effet | Durée | Courbe |
|---|---|---|
| Pop (objet, étiquette, bulle) | 8 à 10 images | échelle 0 → 1,12 → 0,96 → 1 (back.out 1,7) |
| Sortie | 5 à 6 images | échelle → 0 (ease-in) ou glissé hors champ |
| Arrivée d'un perso par le bord | 10 à 14 images | ease-out + léger dépassement |
| Chute avec rebond (cubes, objets) | 10 à 15 images | gravité + 1 rebond de 10 % |
| Trait ou flèche qui se dessine | 10 à 15 images | ease-in-out |
| Jauge ou compteur | 15 à 30 images | ease-in-out, chiffre qui défile |

- **Décalage de 2 à 4 images** entre les éléments d'un même groupe : les cubes arrivent un par un, les étiquettes l'une après l'autre.
- L'entrée principale tombe **pile sur le mot clé** (temps whisper).

### 6.3 Personnages
- **Cycle de marche** : 4 à 6 poses de jambes, environ 2 pas/s, le corps monte et descend de 3 à 4 %. Pas un autocollant qui glisse.
- **Gestes** avec le cut-out rig (anticipation, chevauchement, rebond) ; pour les poses extrêmes, un dessin séparé (swap).
- **Expressions** changées sur les mots : clignement de 2 à 3 images toutes les 2 à 5 s, yeux mi-clos, écarquillés, goutte de sueur qui poppe, « ? ».
- **Écrasement/étirement** de 10 à 20 % sur les chocs, sauts et réceptions.
- Le perso **agit avec un objet** de la scène : il tient, pousse, boit, se fait aspirer.

### 6.4 Objets et matière
- **Transformation** : un objet se change en un autre sur place (la carte devient un casque, le cube devient une sphère) en 6 à 10 images.
- **Matière vivante** : liquides et gaz en blobs qui grandissent et ondulent (metaballs), fibres élastiques qui s'étirent et reviennent.
- **Effets d'impact** : explosion = boule qui pulse + rayons qui tournent + 20 à 40 particules + tremblement d'écran de 2 à 4 images ; compression = flèches qui convergent et pulsent.
- **Interface animée** : curseur qui glisse sur un slider, bouton qu'on clique, barre qui se vide.

### 6.5 Caméra
- **Caméra fixe 50 à 70 % du temps** : c'est l'action dans l'image qui donne la vie (les tcs font l'inverse).
- Quand elle bouge, c'est pour une raison :
  - suivre un perso qui marche (panoramique) ;
  - reculer pour révéler (« la Terre est un cube ») ;
  - s'approcher lentement pendant une explication (2 à 5 %/s).
- **Autant de zooms arrière que de zooms avant.**
- **Parallaxe** : le premier plan bouge 1,5 fois plus vite que le fond quand la caméra se déplace.

### 6.6 Transitions (mesurées)
- **Plans de 2 à 3,5 s** en médiane.
- Environ **55 % de coupes sèches** sur un mot, **45 % de transitions animées de 0,13 à 0,4 s** (4 à 12 images, médiane 6) : zoom à travers un objet, iris qui part d'un objet, transformation d'objet, glissement poussé par un perso, flash, écran coupé en diagonale, loupe qui s'ouvre.
- **Raccords d'objet** : le même objet reste à sa place pendant que le décor change autour.

### 6.7 Moteur d'animation conseillé
Le niveau des références demande un vrai moteur à calques avec images-clés et courbes d'easing, rendu à 30 i/s :
- en Python : skia-python ou cairo (vecteurs anticrénelés), plus le puppet.py existant pour les persos ;
- ou en JS : une page avec GSAP rendue image par image par un Chrome sans écran (gratuit, ça tourne sur GitHub Actions).

Il faut au minimum : calques, images-clés, easing (back, elastic, sine, cubic), décalage de groupe (stagger), dessin progressif de traits, morph de formes, particules, tremblement de caméra, parallaxe.

---

## 7. Textes à l'écran (tous en code)

- **Titre du hook** : 2 à 4 lignes, tailles mêlées, vert fluo ou jaune, contour sombre épais, léger glitch RVB.
- **Étiquettes** : pastille colorée + **trait fin et point** reliés à l'objet, le trait se dessine puis la pastille poppe.
- **Chapitres** : pastille avec un numéro rond, qui reste pendant tout le chapitre.
- **Chiffres** dans un objet (étiquette de prix, jauge, slider, balance), pas dans une carte blanche générique.
- **Bulles** courtes (« Encore ?! », « sus »).
- **Sous-titres** : petits, blancs, 1 à 3 mots, au tiers inférieur.

---

## 8. Son (règles halal inchangées)

- Voix : 3,0 à 3,2 mots/s, environ 10 pauses par minute.
- **Fond continu** (chœurs vocaux sans instrument + ambiance : bulles, vent, battements) : bas sous la voix, mais **sans jamais de vrai silence dans les blancs**. Dans les références, le fond n'est que 5 à 10 dB sous la voix pendant les blancs ; chez nous il chute de 11 à 15 dB, ce qui fait des trous. Garder le fond bas sous la voix, mais le remonter légèrement dans les pauses.
- **Bruitages : environ 40 par minute, pas 80.** Un son seulement sur les événements importants (entrée du sujet, choc, transformation, transition animée), pas un pop sur chaque étiquette.

---

## 9. Génération et contrôle des images

1. Planche de style de la vidéo (section 3).
2. Pour chaque plan, les calques séparés (fond, sujet, persos, premier plan) sur fond transparent, avec la référence de style.
3. Contrôle automatique : pas de texte parasite, pas de contour noir, couleurs proches de la palette, pas de corps humain sur les objets.
4. Planche contact de tous les plans avant le montage : un seul style, sinon on régénère.

---

## 10. Checklist avant de publier (mesurée automatiquement)

- [ ] Durée de 60 à 72 s ; voix à 3,0-3,2 mots/s.
- [ ] Sujet ≥ 35 % de l'écran sur chaque plan (médiane ≥ 50 %).
- [ ] Au moins 3 calques qui bougent par plan ; aucune image IA « tout-en-un » immobile.
- [ ] Toutes les entrées et sorties animées, avec un décalage dans les groupes.
- [ ] Persos : vraie marche, expressions qui changent, au moins une action avec un objet par apparition.
- [ ] Caméra fixe 50 à 70 % du temps ; zooms avant et arrière équilibrés.
- [ ] 20 à 25 % de pauses de lecture.
- [ ] Plans de 2 à 3,5 s ; environ 45 % de transitions animées de 4 à 12 images.
- [ ] 3 teintes vives par plan, dont un accent chaud ; un seul style sur la planche contact ; aucun chibi ni réalisme IA.
- [ ] Mascotte sur ≥ 30 % des plans ; une structure visible et un fil rouge qui revient.
- [ ] Bruitages ≈ 40/min, fond sonore continu sans trou.
- [ ] Fin qui reprend l'image du début.
- [ ] Contrôles du rig à 0.
