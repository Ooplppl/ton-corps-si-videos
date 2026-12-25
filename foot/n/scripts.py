# 3 episodes (recette : probleme immediat, personne qui gagne toujours, "question tactique", chute)
EPS = {
 1: ('Yemma vient au match', 'terrain', [
  ('coach',"Personne ne mange avant le match !"), ('yemma',"Qui a dit ça ?"), ('coach',"Moi, madame. Le coach."),
  ('yemma',"Le coach de quoi ? Il est tout maigre."), ('ilyes',"Yemma, rentre à la maison !"), ('yemma',"Mange d'abord."),
  ('ilyes',"Juste une cuillère."), ('coach',"Ilyes ! Sur le terrain !"), ('yemma',"Il a pas fini."),
  ('coach',"Madame, le match commence !"), ('yemma',"Toi aussi, assieds-toi."), ('coach',"Bon. Juste une cuillère."),
  ('kylian',"Coach, question tactique : on joue quand ?"), ('coach',"Après le dessert.")]),
 2: ('Les nouveaux maillots', 'vestiaire', [
  ('said',"Les nouveaux maillots sont arrivés !"), ('kylian',"Enfin ! Montre !"), ('said',"Voilà. Un maillot."),
  ('ilyes',"Un seul ?"), ('said',"Vous le mettez chacun votre tour."), ('kylian',"On est onze !"),
  ('said',"Alors cinq minutes chacun."), ('ilyes',"Et les dix autres ?"), ('said',"Ils attendent au chaud."),
  ('kylian',"Il sent bizarre."), ('said',"Il a déjà servi. En quatre-vingt-dix-huit."),
  ('ilyes',"Question tactique : il a été lavé depuis ?"), ('said',"Pourquoi ? On avait gagné.")]),
 3: ('La chambre avant le match', 'salon', [
  ('ilyes',"Yemma, je vais au match."), ('yemma',"Ta chambre est rangée ?"), ('ilyes',"Oui. Nickel."),
  ('yemma',"Une chaussette m'a dit bonjour."), ('ilyes',"Je la range ce soir."), ('yemma',"Ce soir, elle aura des enfants."),
  ('ilyes',"L'équipe m'attend !"), ('yemma',"Elle va t'attendre."), ('ilyes',"Sans moi, ils perdent !"),
  ('yemma',"Avec toi aussi."), ('coach',"Madame, on a besoin d'Ilyes."), ('yemma',"Tu sais passer l'aspirateur ?"),
  ('coach',"Question tactique : elle est où, la prise ?")]),
}
def lines():
    for n,(t,d,s) in EPS.items():
        c={}
        for who,txt in s:
            c[who]=c.get(who,0)+1; yield n,who,f'N{n}_{who}{c[who]}',txt
