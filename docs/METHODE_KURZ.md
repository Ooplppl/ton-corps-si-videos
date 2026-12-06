# Méthode « explainer animé » (prompt Kurzgesagt + analyse de 3 shorts de référence)

Base : le prompt envoyé par l'utilisateur (personnages et décors générés séparément, animés dans le code, pas d'IA vidéo).
Ajouts tirés de l'analyse de 3 shorts de référence (~71 s, vertical, ~35 visuels chacun).

## Ce qui manquait et qu'on ajoute

1. **Beaucoup de personnages différents.** Tout ce qui compte dans l'histoire a des yeux et une personnalité : soleil, thermomètre, molécules, neurones, organes, objets du quotidien, animaux. Un seul humain récurrent (le héros), plus 6 à 10 « personnages-objets » par vidéo. Même famille de dessin pour tous (mêmes yeux ovales blancs à pupille sombre, petites bouches, petits bras).
2. **Carte-titre d'ouverture** : grosse question en lettres rondes à contour épais (« Et si tu arrêtais de boire ? »), avec le héros dans la scène. Elle sert aussi de miniature. Faite dans le code.
3. **Étiquettes « pastille »** : petites bulles arrondies colorées avec un mot blanc qui nomment ce qu'on voit (« Reins », « Sang », « 2 % »), avec flèches. Faites dans le code, jamais dans l'image IA.
4. **Loupes / coupes** : un cercle qui zoome à l'intérieur de quelque chose (dans le corps, dans une goutte) pendant que le reste est sombre.
5. **Mini-graphiques et cartes chiffres** : petite courbe, jauge, carte « 60 % d'eau ». Faits dans le code, animés (la courbe se trace, le chiffre compte).
6. **Bulles de dialogue** pour les personnages-objets (un mot ou deux).
7. **Rythme** : un nouveau visuel toutes les ~2 secondes, ~30 à 35 visuels pour 60-70 s.
8. **Fonds simples** : souvent un aplat ou un dégradé d'une couleur dominante derrière un sujet centré ; les grands décors détaillés sont réservés aux moments forts.
9. **Sous-titres** : petits, blancs, 1 à 3 mots, au tiers inférieur (pas les gros jaunes du format Zelva).
10. **Fin avec un clin d'œil** qui reprend l'ouverture (le héros boit enfin, le soleil boude…).

## Contraintes de production

- Images : Agnes gratuit, limité en nombre de demandes → générateur avec pause entre images et nouvelle tentative automatique en cas de limite (jamais de passage payant).
- Animation : rebonds, clignements (image « yeux fermés »), écrasement/étirement, caméra virtuelle, transitions balayage / zoom à travers / aplat de couleur.
- Son : voix 2, chœur vocal sans instrument (baisse sous la voix), bruitages (pops, souffles, gouttes, battements).

## Ajouts après l'analyse de 4 shorts de plus (7 au total)

11. **Rythme** : il se passe quelque chose toutes les ~1 à 2 secondes. Chaque nouveau plan démarre **sur un mot clé** de la voix (timing mot par mot avec faster-whisper), les étiquettes et bulles sortent sur le mot qu'elles illustrent. Sous-titres synchronisés mot par mot, 1 à 3 mots.
12. **Fonds flashy et variés, faits dans le code** : aplats très saturés (rose vif, jaune, cyan, vert lime, orange, violet) avec motifs animés — rayons qui tournent, vagues, pois, zigzags, grille en perspective, blobs ondulants, coupe en diagonale, ciel étoilé. **Une palette différente à chaque plan**, jamais deux plans de suite pareils. Les grands décors IA sombres sont réservés à 4-6 moments (voyage dans le corps).
13. **Gros sujet centré** sur fond simple, qui entre avec un rebond (ressort), puis respire / se dandine.
14. **Effets d'impact** : flash blanc sur les révélations, tremblement d'écran sur les alarmes, zoom brusque, lumière rouge qui clignote, compteurs qui défilent.
15. **Personnages** : une mascotte récurrente qui réagit à tout (notre goutte), un héros humain, et des objets-personnages avec des répliques drôles dans des bulles (« On garde tout ! », « zzz… », « euh… »). Plusieurs copies d'un personnage pour montrer une foule.
16. **Textes à l'écran** : titres d'option (« Option 1 »), gros chiffres dans des cartes (« 180 000 »), flèches avec pourcentages, cartes géographiques avec étiquettes de lieux, coche verte — toujours ajoutés dans le code.
17. **À venir** (pas encore fait) : objets en fausse 3D isométrique, explosions / particules lumineuses, cartes du monde, plans en écran partagé plus fréquents.

## Analyse détaillée de 10 shorts de référence (mesures)

**Rythme mesuré** (images analysées 10 fois par seconde) :
- Vrais changements de plan : **toutes les 3,5 à 6 s** (≈ une phrase / une idée).
- Petits événements à l'écran (un objet entre, se transforme, un chiffre change, la caméra bouge) : **toutes les ~1 à 1,3 s**.
- 25 à 45 % du temps, l'image est presque immobile : des **pauses** qui laissent lire. Les fonds bougent peu, le mouvement est sur le sujet.
- La voix va vite : **≈ 3,2 mots/s** (en anglais). En français on vise 2,9-3,1 mots/s, presque sans blanc entre les phrases.
→ Règle : **un décor par phrase**, et dans la phrase les éléments arrivent/changent **sur les mots clés**, au lieu de couper tout le temps.

**Écriture des dialogues** (à adapter en français) :
- La 1re phrase = le titre posé comme une question ou un défi (« Et si tu arrêtais de boire ? », « Ton corps peut-il… »).
- On parle à « tu » et on met le spectateur dans la scène (« Tu commences à marcher. Bientôt, ça monte. Bizarre. »).
- Une **image fil rouge** tout au long (la chorale de lumière → « une chorale qui chante avec la lumière »), reprise à la fin.
- La mascotte sert d'exemple concret (« Si on écrase le canard… »).
- **Petites blagues sèches** au milieu (« Si c'est le cas, va consulter. », « C'est les bananes. Non, vraiment. », « Pardon, le laser. »).
- Chiffres concrets + comparaison drôle (« 25 milliards le gramme… 11 centimes par an »).
- Fin = retournement qui redéfinit tout (« Un frigo n'a jamais fabriqué du froid… tu viens d'inventer la clim. »), pas de « abonne-toi » dans la voix.
- Les personnages parlent par bulles courtes : « C'est parti ! », « Encore loin ? », « Bizarre… », « (rire) Je suis en danger. », « Encore ?! ».

**Types de personnages** :
- Une **mascotte animal** récurrente (un oiseau / canard aux couleurs vives), qui change de tenue selon le sujet (combinaison spatiale, capuche, blouse).
- Des **objets avec un visage** : banane, atomes, photons qui chantent, sucre, frigo, thermomètre, soleil, planète.
- Des **humains simples et variés** (enfants, scientifiques, homme d'affaires, foule), dessinés plats.
- Des **animaux secondaires** (chat, pingouin) pour les gags.
- Les foules = plusieurs copies du même personnage qui chantent / sautent ensemble.

**Décors** :
1. Ciels en dégradé + paysages simples (collines, cubes, pixels).
2. Aplat saturé + motif (vagues, pois, zigzag, triangles, hexagones).
3. Espace sombre avec étoiles / particules pour la science.
4. Pièces intérieures plates et détaillées (cuisine, labo, salle de cours).
5. Socles / plateformes en fausse 3D isométrique pour présenter un objet.
6. Lignes de vitesse / zoom radial pour les moments intenses.
7. Écran coupé en deux ou en diagonale, inserts ronds (loupes).

**Transitions** : on reste dans le même décor pendant la phrase ; entre deux idées : balayage, zoom à travers un objet, rideau, flash blanc, objet qui traverse l'écran.

**Son** (règles halal gardées) : pas d'instrument. Fond = chœurs vocaux qui **changent d'ambiance selon la partie** (mystère, curieux, tension, chaud, joyeux), pulsation vocale « dou-dou » pour les moments joyeux, ambiances naturelles (bulles d'eau, vent, battements de cœur), petits pops sur chaque apparition, souffle seulement aux changements de scène. **Fond très bas sous la voix** (≈ -30 dB par rapport à la voix), remonte légèrement dans les blancs.

## Transitions (analysées image par image sur 4 shorts, ~70 transitions)

Durées : la majorité sont des **coupes sèches** (1 image) calées sur un mot ; les transitions animées durent **0,15 à 0,35 s** (4 à 10 images) ; quelques mouvements de caméra longs (~0,8 s).

1. **Coupe sèche sur le mot** — la plus fréquente.
2. **Raccord d'objet** : le même objet reste au même endroit d'un plan à l'autre (cercle de l'atome, rayon laser, cube) et seul le décor change autour.
3. **Transformation d'objet** : un objet se change en un autre sur place (le cube de sucre devient un cube de vitamines, la goutte devient un verre).
4. **Iris** : un cercle part d'un objet et grandit pour révéler la scène suivante.
5. **Zoom dans l'objet** : on fonce dans un objet (trou noir, faisceau, bouche) jusqu'à ce qu'il remplisse l'écran, puis nouvelle scène.
6. **Flash / lumière qui envahit l'écran** (explosion, faisceau) → scène suivante.
7. **Glissement de caméra** : toute la scène glisse sur le côté ou vers le bas (panoramique) et la suivante arrive, souvent poussée par le personnage.
8. **Personnage qui traverse l'écran** et sert de rideau.
9. **Fondu avec flou** court (changement de lieu calme).
10. **Étirement vertical / horizontal** de l'image (effet élastique) pour les gags.
11. **Le fond change de couleur derrière le sujet** qui reste en place.

**Appliqué dans le moteur (render_v4)** : un décor par phrase ; entre deux phrases une transition choisie pour relier les idées — iris qui part d'un objet, plongée dans un objet (zoom à travers), glissement vers le haut, flash, personnage qui traverse l'écran comme un rideau, coupe sèche sur le mot ; souffle sonore seulement sur les transitions animées.

## Personnages et mise en scène (au plus près des vidéos de référence)

**Dessin des personnages** (à mettre dans le bloc « look » des fiches) :
- Formes très simples et rondes, **aplats sans contour noir**, une ombre franche, couleurs saturées.
- **La mascotte** : un oiseau original au **corps en forme de poire** (étroit en haut, large en bas), **long cou courbé**, petite tête avec **2-3 plumes de crête**, **bec en goutte orange**, petites ailes, **pattes orange longues et fines**, corps en **2-3 blocs de couleurs franches** (ex. rouge + aile cyan + ventre bleu), souvent **de profil ou de trois-quarts**, **grands yeux blancs ovales avec une petite pupille noire, paupières souvent mi-closes** (air blasé, malin ou paniqué). Change de tenue selon le sujet (casque d'astronaute, capuche, blouse).
- **Objets-personnages** : l'objet garde sa forme exacte (banane, atome, cube, frigo, cœur), on ajoute juste **deux petits yeux** (points noirs ou yeux blancs) et parfois une petite bouche. Pas de bras sauf si nécessaire.
- **Humains** : têtes rondes, nez en petit bouton, joues roses, traits simples, cheveux en forme pleine, vêtements unis colorés ; beaucoup de diversité.
- **Foules** : la même figure répétée en rangées (photons, gouttes, atomes), chacune avec une petite variation d'expression.

**Mise en scène** :
- Le personnage **joue la scène** : il marche, grimpe, regarde la caméra, réagit (sursaut, sueur, yeux écarquillés, « ? » au-dessus de la tête).
- **Gags visuels** courts : le personnage se fait écraser, rapetisser, éjecter, il porte un costume, il commente dans une bulle.
- **Plans « réaction »** en gros plan entre deux explications.
- **Démonstration par l'objet** : on montre le mécanisme avec l'objet-personnage (l'atome qui s'excite, la banane qui émet une particule) plutôt qu'un schéma abstrait.
- **Échelle et comparaison** : petit personnage à côté d'un objet géant, ou l'inverse.
- Chaque vidéo a **sa propre troupe** liée au sujet ; un personnage ne revient que si le sujet revient.

## Colorimétrie mesurée (10 shorts de référence, ~1,6 million de pixels)

- **Saturation très haute** : médiane 82 % ; 70 % des pixels sont très saturés. **Luminosité médiane 67 %**.
- **Presque pas de blanc pur** (2 %) : les « blancs » sont teintés lavande (#E7E7F5). **Noirs = violet-marine très foncé**, jamais noir pur.
- **Fonds dominants** : violet-marine profond **#11052E** (20 %) et violet profond **#371066** (18 %) → beaucoup de scènes sur fond sombre violet, d'où les couleurs qui « brillent ».
- **Couleurs d'accent** (par ordre d'importance) : cyan ciel **#36C2F7**, rose bonbon **#F789A8**, violet **#6513AB**, cyan pâle **#84E3EE**, jaune tournesol **#F4C50A**, lilas **#A066ED**, bleu canard foncé **#0F5675**, turquoise **#15A7A8**, framboise **#9C0F5E**, rose vif **#E53494**, citron pâle **#E1EC85**, orange-rouge **#E55325**.
- Règle : **fond sombre violet + 2-3 couleurs néon** pour les scènes « science », **aplats clairs saturés** (cyan, jaune, rose) pour les scènes du quotidien. Lueurs douces autour des objets importants.

## Langage graphique des personnages (style, pas les personnages eux-mêmes)

- Formes **en haricot / goutte**, membres **« tuyau » souples** (style rubber-hose), formes de couleur qui se superposent (aile, ventre) **sans aucun contour**.
- Ombrage **très léger en dégradé** + petit reflet brillant, légère lueur sur les bords.
- Visage minimal : **grands yeux blancs**, petite pupille, paupières lourdes ; bec / bouche simple.
- Poses exagérées et un peu ridicules (penché en arrière, bras croisés, en pleine course avec traits de vitesse).
- Nos personnages restent **originaux** : on reprend ce langage graphique et ces couleurs, pas les personnages de la chaîne de référence.

## Correction DA personnages (comparaison nuit du 2/12)

Nos premiers personnages faisaient « mascotte 3D brillante » (dégradés, reflets, grands sourires avec dents, joues roses). Ceux des références sont **totalement plats** :
aplats de couleur + une seule ombre franche, **pas de 3D, pas de brillance, pas de contour, pas de joues roses, pas de dents** ; **visage minimal** (deux petits yeux, petite bouche ou rien, souvent des yeux mi-clos) ;
silhouettes géométriques un peu allongées ; humains simplifiés (tête ronde, petites mains, vêtements unis) ; couleurs de joyau saturées un peu profondes.
→ Le bloc « look » des personnages (plans.py → SPR) impose maintenant ces règles. **Pas d'image de style avec un personnage dedans** comme référence : l'IA recopiait ce personnage partout.

## Casting et mouvements (mesuré sur les 10 shorts de référence)

### Nombre de personnages par vidéo
- **1 personnage principal** par vidéo : un humain simplifié ou la mascotte. Il porte l'histoire : intro, au moins un retour au milieu, et souvent la fin.
- **2 à 4 personnages secondaires avec visage**, uniquement les « acteurs » de l'explication (molécule, organe, thermomètre, éclair, banane…). Chacun apparaît sur 1 à 3 plans d'affilée, puis disparaît.
- **Tout le reste n'a PAS de visage** : objets, organes en coupe, schémas, loupes, graphiques, compteurs. Environ 40 à 50 % des plans ne contiennent aucun personnage.
- Erreur à éviter : mettre des yeux sur chaque objet. Ça brouille l'histoire et ce n'est pas leur DA.

### Récurrence du héros
- Le héros est présent sur environ **35 à 50 % des plans**, toujours avec le même look (mêmes vêtements, mêmes couleurs).
- Il change d'expression et de pose : **3 à 5 variantes** par vidéo (neutre, réfléchit, choqué, épuisé…).
- Il est souvent **à côté de l'objet expliqué et réagit** (le pingouin près du frigo, le canard à côté de la planète).
- Appliqué :
  - 2 poses supplémentaires générées par référence (`<hero>_think`, `<hero>_wow`), ce qui donne 3 ou 4 variantes ;
  - le héros est ajouté automatiquement (`with`) sur les plans d'objets, de chiffres et de décors jusqu'à environ 42 % des plans ;
  - prompt « objet sans visage » (SPR_OBJ) pour tout ce qui n'est pas héros ni secondaire.

### Mouvements
- Image en mouvement environ 60 à 85 % du temps, toujours de **faible amplitude**. Environ 15 à 38 % d'images totalement fixes (dans les pauses).
- **Push-in lent et continu** sur presque chaque plan (le cadre entier se rapproche d'environ 5 % en 2 s).
- Personnages : **respiration légère** (étirement d'environ 1,5 %, petite montée et descente), pas de rebond permanent. Les gros sauts ou tremblements sont réservés aux moments forts (alarme, choc, « BOING »).
- Actions simples en boucle : marche sur place, flèches qui tournent autour de l'objet, particules, dégradé de fond qui glisse doucement (ex. ciel violet → rouge).
- Entrées : objets qui « poppent » (échelle avec rebond), héros qui entre par le côté, paquets d'objets qui traversent l'écran comme transition (factures volantes), éclair en diagonale.
- Appliqué dans render_gen.py : push-in global de 5 %, respiration à la place du rebond, héros qui glisse depuis la gauche.

### Contrôle des objets générés (retour d'expérience)
- Agnes transforme souvent un objet en « humain avec une tête-objet » (lampe, bulle, savon, pneu, poumons avec un short et des jambes). C'est hors DA.
- Le prompt objet impose maintenant : objet seul, sans personne, sans corps, sans vêtements, sans bras ni jambes, personne ne le tient.
- Un perso secondaire « avec visage » reste l'objet lui-même avec juste des yeux et une bouche, jamais un corps humain habillé.
- À chaque lot : planche de contrôle et suppression des ratés avant le montage.

## Analyse comparative n°2 : 4 shorts de référence (48585, 48586, 48587, 48562) contre nos vidéos tcs02 et tcs05

### Mesures
| | Références | Nous (avant) |
|---|---|---|
| Durée | 70 à 72 s | 37 à 48 s |
| Gros changements d'image/min | 6 à 24 | 51 à 58 (trop haché) |
| Amplitude du mouvement (médiane) | 1,3 à 1,8 | 0,9 (pas assez de vie) |
| Images totalement fixes | 17 à 39 % | 6 à 12 % |
| Luminosité médiane (V) | 108 à 199, plus sombre et profond | 203 à 216, trop clair et chargé |
| Teintes | bleu/cyan et violet dominants, accents jaune, rose, vert fluo | proche, mais les motifs saturent tout |

### Hook (les 3 premières secondes)
- **Gros plan extrême du héros** : le visage remplit l'écran et le corps est coupé aux épaules. Souvent un détail bizarre (yeux qui brillent en RVB) ou un objet géant au premier plan (pilulier énorme).
- **Titre énorme** sur 3 ou 4 lignes empilées, tailles mêlées (mot-clé plus gros), remplissage vert fluo ou jaune, **contour sombre épais**, petit glitch RVB (décalage cyan/magenta), qui tremble légèrement.
- Le titre reste environ 2,5 s, puis s'efface pendant que **la caméra recule** et révèle la scène : le héros en situation (joue à la console la nuit, soulève une barre).
- Le premier plan est un héros **en action** dans un vrai décor, pas un perso seul sur un fond.

### Décors
- **Aucun fond à motifs** : pas de pois, de zigzags ni de rayons. Ce sont nos anciens fonds « flashy », hors DA.
- Trois familles seulement :
  1. **aplat ou dégradé doux** (violet profond #1E0B4B→#3B1580, indigo→violet, cyan uni #2EBEF0, noir-bleu pour le microscopique), avec un léger halo derrière le sujet ;
  2. **vraies scènes en aplats** (chambre, salle de sport, cantine, bureau, salon) où vit le héros ;
  3. **vues « à l'intérieur »** en grand format : coupe de cerveau, synapse, os en coupe, réseau de neurones.
- Le fond d'un même passage ne change pas : le contenu évolue dessus (étiquettes qui poppent, particules, flèches).

### Personnages et cadrage
- Le héros est **grand** : gros plan, plan taille ou plan large. Il est souvent **coupé par le bord du cadre**, jamais minuscule au centre.
- Il **fait quelque chose** : boit, dort, joue, soulève, tient le téléphone. Le décor et l'accessoire racontent la situation.
- **Mouvement réel des persos** : animation par poses (2 ou 3 poses alternées : barre en bas puis en haut, squelette qui danse), clignements, bouche qui parle, tête qui tourne, petits gestes. Ils ne sont jamais figés. Chez nous : seulement une légère respiration, d'où l'impression qu'ils ne bougent pas.
- Les personnages secondaires « explicatifs » sont des schémas animés : cerveau avec étiquettes, molécules qui circulent, cartes d'interface façon appli.

### Infographies
- **Étiquettes-pilules** nettes reliées à la partie concernée, courbes (ondes du sommeil), cartes façon UI (statistiques, boutons « Activate »), calendrier qui s'effeuille (2026 → 2045), compteurs.
- Un même schéma **évolue sur 3 à 8 s** au lieu d'enchaîner des images différentes : c'est ce qui donne 6 à 24 coupes/min seulement.

### Appliqué tout de suite (render_gen.py)
- Fonds à motifs remplacés par des aplats/dégradés doux avec halo et vignette légère (REFBG=1). Nouvelle palette de fonds mesurée (violet profond, indigo, cyan, nuit).
- Hook : gros plan extrême du héros, titre énorme vert fluo avec contour épais et glitch RVB, puis recul de la caméra.
- Cadrage alterné large / taille / gros plan pour les plans à un personnage.
- Persos plus vivants : respiration plus marquée, tête qui penche, petit saut à l'entrée, dérive lente, petit hochement « parole ».

### À faire à partir du prochain lot (plans + génération)
- Scripts d'environ 70 s (environ 190 à 210 mots, 14 à 16 phrases).
- Pour chaque héros : **2 ou 3 poses d'action** en boucle (A/B/C) et une version **gros plan visage** pour le hook. Alternance des poses à 3 ou 4 images/s pendant les actions.
- 2 ou 3 **scènes-décors** par vidéo (lieu de l'histoire) avec le héros dedans, plus 1 ou 2 **vues intérieures** en grand format.
- Moins de plans (12 à 16) mais chacun évolue : étiquettes, flèches, particules, compteurs.

## Analyse n°3 : les 13 shorts de référence image par image (1 image toutes les 1,5 s, et 8 images/s sur les actions)

### Personnages humains : le bon modèle
- **Proportions réalistes d'ado ou d'adulte** : tête environ 1/6 du corps, bras et jambes longs, grandes mains et grands pieds simples. **Pas chibi, pas de grosse tête, pas de mascotte mignonne.** Le style « grosse tête + gros yeux » ressemble à du dessin animé YouTube type Trash/Wankil, ce n'est PAS leur DA.
- Visage : forme ronde douce avec un menton un peu fin, peau saumon-pêche (#F3A27F) avec une seule ombre plus foncée (sous la mâchoire, sur le cou). Petits yeux en amande (petit blanc, iris coloré, pupille noire), sourcils épais de la couleur des cheveux, nez = petite forme saumon foncé, petite bouche rouge foncé.
- Cheveux : une grande forme pleine avec UNE facette plus claire, aucune mèche dessinée.
- Vêtements pastel saturés (lilas, violet, teal, menthe, corail) avec des formes d'ombre plates. Aucun contour.
- Animaux et mascottes (oiseau, pingouin) : mêmes règles, silhouettes simples, petits yeux.

### Animation des personnages (ce qui manquait le plus)
- Les persos sont **vraiment animés**, comme des marionnettes découpées en membres : sur un soulevé de terre, environ 8 poses différentes en 2 s ; le joueur bouge les mains sur la manette, la tête bouge, les yeux clignent.
- Équivalent gratuit chez nous : **animation par poses** (« limited animation ») :
  - 4 ou 5 poses de la même action générées avec le même perso en référence (ex. bâille → lève les bras → s'étire → se frotte l'œil) ;
  - enchaînées toutes les 0,3 à 0,5 s, avec un petit écrasement/étirement à chaque changement ;
  - entre deux actions : respiration et tête qui bouge.
- Le décor et la caméra bougent aussi : recul lent de la caméra, lumière qui scintille (écran de téléphone), objets qui tombent ou s'envolent.

### Mise en scène
- Chaque passage est **un monde illustré qui remplit l'écran**, jamais un perso seul sur un fond :
  - un lieu (chambre la nuit, salle de sport, cuisine, salle de classe, ville) ;
  - un « monde-schéma » (coupe d'os, synapse géante, réseau de neurones, planète en cube) ;
  - une infographie (cartes, chiffres, drapeaux, courbes).
- Les objets sont **énormes** et souvent coupés par le cadre. Le héros est dans le décor, à la bonne échelle, avec son accessoire (téléphone, manette, barre).
- Le hook : gros plan du visage + titre énorme, puis on recule et on découvre le héros dans son lieu.

### Essais réalisés (prompts/tcstest.json)
- Nouveau héros avec ces règles (ado en sweat lilas), 4 poses d'action cohérentes (bâillement et étirement), gros plan pour le hook, scène complète (au lit, la nuit, avec son téléphone), plus 2 autres humains (fille, jeune homme).
- Vidéo de comparaison côte à côte avec une référence : Essai_mouvement_vs_ref.mp4.
- Si validé, c'est ce style et cette méthode qui remplacent les héros actuels et le prompt HUMAN.

### Vrai mouvement des persos : animation « marionnette » (scripts/rig.py)
- Retour de l'utilisateur : enchaîner des images de poses ou secouer la caméra, ce n'est PAS du mouvement. Dans les références, le perso bouge vraiment (bras, tête, buste) de façon fluide et le décor grandit (vraie caméra qui avance).
- Méthode retenue (gratuite, locale) :
  1. Générer chaque héros en **pose de rig** : face caméra, bras écartés d'environ 40° du corps, jambes écartées, symétrique.
  2. Placer les articulations (tête, cou, bassin, épaules, coudes, poignets, hanches, genoux, chevilles) sur une grille.
  3. `Rig` découpe le perso en maillage triangulé (environ 2 000 triangles) et attache chaque sommet à son os (skinning 2D).
  4. Animer par **images-clés d'angles** avec ease in/out, à 30 images/s : fluide, comme After Effects.
  5. Toujours ajouter respiration (buste ±1,2°) et tête (±1,5°) en continu, une anticipation (petit accroupi) avant les grands gestes, et un écrasement/étirement du corps entier sur les sauts.
- Bibliothèque de gestes (angles en degrés, positif = sens horaire à l'écran ; le bras gauche de l'écran se lève avec +, le droit avec -) :
  - coucou : r_up -112, r_lo alterne -45 / -5 toutes les 0,3 s ;
  - étirement : l_up 122, r_up -122 avec anticipation ;
  - main sur la poitrine / réfléchit : l_up -18, l_lo -150, tête -10 ;
  - « je sais pas » : l_lo -60, r_lo 60, bassin monté de 6 px.
- Caméra : vrai travelling avant (le cadre passe du plan large au plan taille), pas de tremblement.
- Démo : Essai_animation_marionnette.mp4 (côte à côte avec une référence).

### Règles d'animation des persos (à appliquer à TOUTES les vidéos), version Python (scripts/rig.py)
Outil : Python. Le perso est un maillage de triangles accroché à un squelette 2D, déformé image par image avec NumPy/OpenCV, puis assemblé par ffmpeg à 30 i/s.

1. **Découpage et skinning**
   - Chaque triangle appartient à UN seul os, en pièce rigide : il tourne sans aucun étirement ni mise à l'échelle.
   - Les pièces sont séparées par des **lignes de coupe** (`cuts` : couture d'épaule jusque dans le creux de l'aisselle, coude, cou, hanches, genoux, séparation des jambes), puis remplies depuis le milieu de chaque os sans jamais traverser une coupe. Les morceaux isolés vont à la pièce voisine (`_clean_pieces`).
   - Les coupes doivent dépasser la silhouette, sinon le remplissage fuit (vécu : la tête avait avalé le torse).
   - Articulations : **disque d'articulation** (épaules, coudes, genoux) peint uniquement avec les pixels de la pièce enfant et dessiné sous elle. Son rayon vient de la largeur réelle du membre (distance transform), sinon il recouvre le torse.
   - Pas de skinning linéaire mélangé : il donne des triangles retournés au pli du coude (testé et rejeté).
2. **Squelette** : hanches > torse > (cou > tête) et (épaule > bras > avant-bras + main) ; hanches > cuisse > tibia + pied. Chaque pivot est placé à la main sur une grille agrandie de l'image du rig.
   - Limites : coude 0 à 150 dans un seul sens (bras gauche de l'écran +, droit -), épaule -60 à +170, genou 0 à 140, tête ±30, torse ±25.
   - IK à 2 os (`ik_arm`) avec un sens du coude fixe pour pointer ou attraper.
   - Interpolation des ANGLES par le plus court chemin.
3. **Mouvement**
   - Easing sinusoïdal ou cubique, et ease-out-back pour les gestes vifs.
   - Anticipation automatique (0,13 s, environ 4 images, à l'intérieur des limites).
   - Chevauchement : l'avant-bras suit avec 0,08 s de retard ; la tête part 0,12 s en avance (le regard précède le corps).
   - Vitesse plafonnée : la durée d'un geste s'allonge toute seule pour rester sous 16° par image au pic.
   - Idle permanent : respiration (cycle de 3,5 s), balancement du poids, bruit lissé de la tête, clignements toutes les 2 à 5 s (texture « yeux fermés »).
   - Compensation torse et hanches pour les gestes asymétriques.
   - Les gestes se calent sur des mots de la voix off.
4. **Vérification avant rendu** (`preflight`) : triangles retournés ou écrasés (< 30 %), angles hors limites, sauts de plus de 25° d'une image à l'autre. Tout doit être à 0 avant de rendre. Ensuite `control_sheet` produit 6 images avec le squelette dessiné, que je regarde avant de montrer la vidéo.
5. **Dessin du perso pour le rig** : face caméra, bras écartés d'environ 40°, jambes écartées avec un vrai espace entre elles (sinon les jambes ne peuvent pas bouger), et vêtements pas verts (sinon le détourage les mange).

### Animation des persos v3 : CUT-OUT RIG (remplace la déformation de maillage) - scripts/puppet.py
Retour de l'utilisateur sur le rig v2 : bords déchirés aux manches, aux flancs et au col ; main qui traverse la tête ; bras toujours écartés et jambes figées. Cause : une seule image déformée, donc rien n'existe derrière les bras. Solution retenue, comme chez Kurzgesagt : des morceaux rigides superposés.
1. **Calques séparés** (`build_layers`) : tête+cou, torse, bassin, bras G/D, avant-bras G/D, mains G/D, cuisses, tibias, pieds.
   - Chaque morceau est découpé par un polygone (spec par perso, ex. puppet_spec_tt.py).
   - Les traits fins sont nettoyés (ouverture morphologique 7 px) et les petits bouts isolés supprimés.
   - Le torse est découpé à l'intérieur de la vraie couture de la manche (pli sombre à x≈182 sur le rig), pour qu'aucun bout de manche ne reste collé dessus.
   - **Bouts ronds** : les pivots des coudes, poignets, genoux et chevilles sont recentrés automatiquement au milieu du membre, et leur demi-largeur est mesurée. L'enfant reçoit un disque de cette largeur, dessiné sous le parent ; le bout du parent est arrondi autour du même pivot. Résultat : aucune encoche ni aucun trou quand ça plie.
   - Vérification au repos : l'assemblage doit redonner l'image d'origine (moins de 0,1 % de pixels différents, uniquement sur les bords).
2. **Animation = rotations pures** des calques autour de leurs pivots (cv2.warpAffine sur la zone du morceau seulement, environ 30 ms par image). Aucun pixel déformé.
   - Ordre des calques par défaut (de l'arrière vers l'avant) : pieds, tibias, cuisses, bassin, torse, tête, puis main, bras, avant-bras. Les bras sont donc devant la tête. On peut donner un autre ordre pour une pose.
   - Pour se gratter la tête, la cible IK est sur le CÔTÉ de la tête (pas au milieu du visage).
3. **Règles gardées** (`Track`) : limites d'angles, easing (sinusoïdal, cubique, back), anticipation automatique, vitesse plafonnée à 14° par image au pic (jamais plus de 25), chevauchement (avant-bras +0,08 s, main +0,13 s, regard -0,12 s), idle (respiration, balancement, bruit de tête), clignements toutes les 2 à 5 s, compensation du torse.
4. **Tout le corps joue** : jambes en IK à 2 os avec les pieds plantés (genou toujours vers l'extérieur, pied à plat).
   - Le bassin bouge (canaux rx, ry), donc flexion des genoux, accroupi, poids sur une jambe et sursaut sont automatiques.
   - Marche : chaque pied se lève (lfy/rfy) et avance pendant que le bassin suit.
   - Saut : anticipation accroupie, décollage (pieds en l'air, bras levés), réception genoux pliés, retour.
   - Poses extrêmes (soulever, tomber, courir de profil) : générer une pose dessinée à part et la passer avec `swap`.
5. **Mise en scène** :
   - Décor généré SANS personnage, placé dans le même repère que le perso (le tapis sous les pieds, l'échelle se règle par rapport au lit).
   - Objets posés sur les meubles (réveil sur la table de nuit) avec lesquels le perso interagit (il le montre du doigt, sursaute quand il sonne).
   - Ombre au sol qui rétrécit pendant le saut.
   - Cadrages : plan large avec le perso qui ENTRE dans le champ en marchant, plan taille, gros plan, retour au large, et léger travelling avant dans chaque plan.
6. **Avant de montrer** :
   - Planche de 6 images aux gestes les plus amples (marche, coucou, pointer, se gratter la tête, saut, « je sais pas ») avec le squelette dessiné.
   - Contrôle des sauts d'angle (0 au-dessus de 25°/image).
   - Aucun bord déchiré, aucun trou, aucune main dans le corps.
7. **Dessin du perso pour le rig** : face caméra, bras écartés d'environ 40°, jambes séparées, vêtements pas verts. Placer à la main les pivots et les polygones des morceaux, sur une grille agrandie (environ 10 min par perso).

### Cut-out rig v4 : corrections (retours utilisateur du 2 déc., 14 h 37)
1. **Pieds** : IK des jambes EXACTE, sans décalage de repos (le pivot de la hanche gauche est corrigé pour que le genou soit dans l'axe). Les pieds ne glissent jamais, sauf pendant un vrai saut. L'ombre est calculée à partir des chevilles réelles, au niveau du sol, et rétrécit quand les pieds décollent.
2. **Genoux et hanches** :
   - jamais tendus : bassin abaissé en permanence de 4 à 8 px ;
   - transfert du poids d'une jambe à l'autre toutes les 5 s environ (le bassin bascule, le genou plié change de côté, le torse compense) ;
   - `bounce()` = petit rebond des genoux sur chaque geste fort ;
   - accroupi avant les sauts et les sursauts.
3. **Un geste par idée, calé sur le mot** : `gesture(..., on=temps_du_mot)` atteint la pose PILE sur le mot, d'après les temps de whisper sur la voix finale. Jamais deux fois le même geste à la suite. Exemples (tcs05) :
   - regarde sa main ouverte (« doigts ») ;
   - « je sais pas » (« croit ») ;
   - non du doigt + tête qui dit non (« Faux ») ;
   - sursaut mains en l'air (« nerveux ») ;
   - compte 5 doigts (« 5 minutes ») ;
   - tape sa tempe (« envoie un ordre ») ;
   - ordonne en pointant (« Rétrécissez ») ;
   - loupe sur le bout de ses doigts (« bout de tes doigts ») ;
   - montre le ballon (« comme un ballon »).
   Les mains spéciales (pointer, 5 doigts, 2 doigts…) sont des dessins séparés (`make_hand`), alignés sur l'avant-bras, qui remplacent la main pendant le geste. Les accessoires (loupe) sont attachés à la main (`props`).
4. **Montrer le sujet** :
   - on alterne plans perso et plans d'illustration (réseau de nerfs avec le nerf qui apparaît, vaisseaux qui se resserrent avec le héros en petit qui donne l'ordre, ballon qui se dégonfle à côté de lui) ;
   - le décor colle au sujet (salle de bain avec baignoire pour les doigts fripés) et il est généré SANS personnage.
5. **Cadrage auto** : pour chaque image, la tête et les deux mains (bout des doigts, poignets, coudes) doivent tenir dans le cadre avec 7 % de marge. Sinon la caméra recule et se recentre, avec un lissage sur ±0,5 s dans le plan.
6. **Expressions** (`Face`) :
   - sourcils et bouche effacés par inpainting, puis redessinés à chaque image en suréchantillonnage x4 (pas d'escalier) ;
   - émotions : neutre, curieux, surpris, inquiet, content, fâché, fier ;
   - bouche synchronisée sur l'énergie de la voix ;
   - paupières (clignements toutes les 2 à 5 s, yeux plissés) prises dans une version inpaintée de la peau, sans rectangle visible.
7. **Articulations invisibles** :
   - plus aucun disque de couleur unie : le haut de l'avant-bras (et du tibia, de la main) porte un disque de VRAIE texture de manche ou de pantalon autour du pivot, dessiné SOUS le parent ;
   - le bout du parent est arrondi autour du même pivot, centré au milieu du membre ;
   - le contour sombre venait du mélange avec le noir des pixels transparents pendant la rotation : `bleed()` recopie les couleurs du bord dans la zone transparente de chaque calque, et le trait a disparu ;
   - contrôle au zoom x2 des épaules et coudes sur les 6 poses les plus amples (Planche_controle_v4).
8. **Coude** : en vue de face, le pli peut apparaître d'un côté ou de l'autre selon la rotation de l'épaule. Les angles du coude sont donc interpolés linéairement : ils passent par le bras tendu, jamais par le « grand tour », et ne s'inversent jamais d'une image à l'autre (sauts limités à 14° par image au pic, contrôlés à 0 au-dessus de 25°).

## Analyse v5 (02/12, après le test « IA par calques » jugé insatisfaisant)
Planches à 5 i/s sur 48585, 48586, 48587, 48562, comparées au test Hoquet_test_Kurz.
1. **Rendu 100 % aplat** : zéro ombrage peint, zéro texture, zéro dégradé sur les objets (seulement le fond en dégradé vertical sombre). Nos images IA ont un ombrage doux « livre pour enfants » → à bannir dans le prompt (« flat vector, solid fills only, no shading, no gradient on objects, no texture »).
2. **Icônes simples** : petits objets plats dans des cercles cernés de couleur, reliés par des pointillés, qui apparaissent un par un autour du sujet (stagger ~0,2 s).
3. **Caméra jamais immobile** : lent zoom avant/arrière continu sur tout le plan, avec parallaxe (premier plan plus rapide que le fond).
4. **Transitions en « zoom à travers »** : la caméra plonge dans une loupe/un cercle et le contenu devient la scène suivante ; ou le sujet rétrécit en icône ; ou glissement latéral (téléphone qui sort, page qui entre). Presque jamais de coupe sèche entre deux idées.
5. **Un micro-événement toutes les ~0,5 s** : clignement, curseur qui clique, étincelles, bulle « Dope! », câbles qui arrivent, éléments qui ondulent en boucle (queues, flammes).
6. **Le perso bouge peu** : surtout expressions (yeux qui se ferment, sourire), tête qui penche, mains qui tiennent un objet. Le mouvement vient des objets, des effets et de la caméra.
7. **Personnification** : les objets reçoivent un visage simple (yeux ronds, bouche) au moment où on en parle.
8. **Cadrage** : sujet très gros, souvent coupé par le cadre (main + téléphone plein écran, buste coupé, coupe anatomique plein cadre).
9. **Textes** : étiquette en pastille arrondie au-dessus du sujet ; sous-titres petits, blancs, au milieu-bas, 1 à 3 mots.

## Analyse v6 (02/12) : personnages, ambiance, colorimétrie
Planches 1 image / 2,5 s sur les 8 vidéos de référence + palette k-means.
**Personnages**
- Souvent un animal-mascotte récurrent (oiseau noir, pingouin, petit oiseau) plutôt qu'un humain ; objets personnifiés avec gros yeux (soleil, thermomètre, molécules, trou noir).
- Humains : grosse tête (~1/3 du corps), grands yeux ronds blancs + pupille + reflet, paupière supérieure à moitié baissée, gros sourcils, joues roses, nez = forme un peu plus foncée, cheveux en gros volumes (dessous plus foncé), bras/jambes « spaghetti ».
- Ombrage : aplat + UN seul ton plus foncé du côté de l'ombre (cel-shading), jamais de dégradé.
- Toujours en action et asymétriques : boit, soulève, tombe, tient un objet ; gros plans visage plein cadre pour les émotions.
- Corps en silhouette sombre avec l'organe qui brille dedans (cerveau rose lumineux dans une tête noire).
**Ambiance / couleurs**
- Fonds : 37 % indigo/violet très sombre (#150834, #350873), puis violet #591AB8, cyans (#24C3F4, #7ADBEE), bleu #16549D.
- Accents néon : jaune pâle #F4EF91, magenta #B31853, menthe #1FB1A0, rose #E18281, mauve #B447E1, orange #F19D14, vert #5DD055.
- Sujet chaud sur fond froid. Halos lumineux autour des éléments importants, étoiles à 4 branches et points brillants sur les fonds sombres.
- Chaque vidéo alterne 2-3 ambiances (sombre violet / clair cyan / magenta).

## Leçons des vidéos YouTube envoyées (02/12)
**uFk0mgljtns, making-of Kurzgesagt :** storyboard d'abord, avec une métaphore visuelle et une transition pour chaque idée (~1 image nouvelle / 2-3 s) ; chaque scène dessinée exprès puis découpée en pièces ; personnages riggés, tout animé à la main ; musique + couche de bruitages ; relectures fréquentes.
**CsamWcEX6Ak, Claude qui imite le style :** mesurer au lieu de décrire. Cibles : noir pur < 3 %, l'image change sur ~4 images sur 5, caméra qui dérive > 50 % du temps, nouvel élément ~ toutes les 3 s, coupe sèche ~ toutes les 7 s, ~80 % d'aplats (pas 95-99 % : lueurs, dégradés doux, un peu de texture). Toujours regarder sa propre vidéo, pas seulement des images fixes.
**Outil :** scripts/mesure.py (noir pur, aplats, image qui change, caméra, coupes, saturation).
Mesures 02/12, refs (8 vidéos) : noir 0-13 %, aplats 76-84 %, image qui change 83-98 %, caméra 20-62 %, coupe toutes les 5-12 s, saturation 70-83 %. Test v5 : 0 / 76 / 99 / 38 / 5 s / 76 → déjà dans la cible sur ces chiffres. L'écart restant = dessin des personnages, métaphores visuelles, mise en scène.

## Analyse v7 de l'animation (03/12, 8 images/s sur 48334, 48585, 48587, 48335)
- **Entrées** : un élément arrive en glissant depuis le bord de l'écran, ou apparaît en « pop » (échelle 0 → 1,1 → 1), ou est révélé par un cercle (loupe) qui grandit à partir d'un point.
- **Boucles de vie** : particules qui rebondissent dans une boîte, molécules qui tournent sur place, objets qui ondulent, étoiles qui scintillent, lueurs qui pulsent.
- **Jeu des personnages** : tout le corps tourne et dérive (chute en spirale), membres qui battent, clignements, yeux qui se ferment, bras qui se lève, bulle de dialogue qui pop.
- **Changements d'état** : une couleur se répand à l'intérieur d'un objet (cerveau qui devient bleu par zones).
- **Transitions** : cercle-loupe posé sur un détail, qui grandit jusqu'à remplir l'écran et devient la scène suivante.
- **Règle** : une action principale claire par plan, mouvement souple avec un léger dépassement, caméra presque fixe pendant l'action.

## Contrôle qualité de chaque plan animé (06/12)
1. **Prévention, dès l'image-clé :** au premier plan, au plus 2 personnages principaux avec de grands visages. **La foule en arrière-plan est gardée** (l'utilisateur y tient), mais dessinée pour ne pas se déformer : silhouettes simples et plates, de taille moyenne et jamais minuscules, visage réduit à deux points pour les yeux (pas de bouche ni de nez), 2 ou 3 couleurs unies, bien séparées les unes des autres, sans objet en main. Dans la consigne d'animation, la foule fait un seul petit geste (se balancer, sautiller, faire un signe de la main) : « background figures keep their exact shape and colours ». Pas d'objet fin qui dépasse, une seule action claire pour le personnage principal, et « pas de nouvelles parties, mêmes couleurs ».
2. **Contrôle automatique :** `scripts/qa_clips.py` compare chaque clip à son image-clé : dérive de couleur (peau, vêtements), dérive de structure (membres qui partent, déformation, objets qui apparaissent), scintillement. Tout clip signalé est revu en priorité.
3. **Contrôle visuel :** planche de 6 images en grand par clip (pas des vignettes), en regardant d'abord les visages, les mains et la foule du fond (zoom ×2 sur l'arrière-plan). Si un personnage du fond se déforme, on relance avec la foule « plus simple / plus grande » plutôt que de la supprimer.
4. **Correction :** couleurs recalées image par image sur l'image-clé ; un clip raté est relancé avec une autre action (pas d'image fixe) ; s'il rate deux fois, on change le moment (nouvelle image-clé).
