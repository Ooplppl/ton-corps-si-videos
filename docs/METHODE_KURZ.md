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
