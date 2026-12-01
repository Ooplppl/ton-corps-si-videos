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
