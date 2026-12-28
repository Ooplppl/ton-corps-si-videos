# episodes 4-8 : courts, une replique par seconde ou deux, chute a la fin
EPS = {
 4: ('Le bus du match', 'bus', [
  ('coach',"Tout le monde est là ?"), ('kylian',"Oui coach ! Démarre !"), ('said',"Le billet d'abord."),
  ('coach',"Quel billet ? C'est notre bus !"), ('said',"Justement. Il est fatigué."), ('ilyes',"Coach, on est en retard !"),
  ('coach',"Saïd, roule !"), ('said',"Assis, deux euros. Debout, trois."),
  ('kylian',"Question tactique : et couché ?"), ('said',"Couché, c'est la classe affaires.")]),
 5: ('Le régime', 'boucherie', [
  ('coach',"Ilyes ! Régime jusqu'au match !"), ('ilyes',"Oui coach. Promis."), ('yemma',"Deux kilos de merguez !"),
  ('coach',"Madame ! Il est au régime !"), ('yemma',"Le régime, c'est pour toi."), ('ilyes',"Je goûte, pour vérifier."),
  ('coach',"Repose cette merguez !"), ('ilyes',"Trop tard, coach."), ('yemma',"Et toi, tu en veux combien ?"),
  ('coach',"Bon. Quatre.")]),
 6: ("L'arbitre du quartier", 'rue', [
  ('ilyes',"Monsieur l'arbitre ! Hier, y avait penalty !"), ('arbitre',"Hier, c'était hier."), ('kylian',"On a la vidéo !"),
  ('arbitre',"Moi, j'ai pas la télé."), ('ilyes',"Ce soir, ma mère fait le couscous."), ('arbitre',"Penalty !"),
  ('kylian',"Question tactique : on le tire quand ?"), ('arbitre',"Après le couscous.")]),
 7: ('Le discours du coach', 'vestiaire', [
  ('coach',"Ce soir, on joue avec le cœur !"), ('toni',"Moi, j'ai mal au genou."), ('coach',"Avec le cœur, pas le genou !"),
  ('ibou',"Moi, j'ai faim."), ('coach',"Avec le cœur !"), ('kylian',"Moi, j'ai oublié mes chaussures."),
  ('coach',"Tu vas tirer avec quoi ?"), ('kylian',"Avec le cœur, coach."), ('coach',"Rentrez tous chez vous.")]),
 8: ('La photo dans le salon', 'salon', [
  ('yemma',"La photo de l'équipe, elle est où ?"), ('ilyes',"On l'a pas faite."), ('yemma',"Alors on la fait ici."),
  ('coach',"Parfait. Tout le monde en place !"), ('yemma',"Les chaussures, dehors."), ('coach',"Mais je suis le coach !"),
  ('yemma',"Le coach a un trou à la chaussette."), ('coach',"C'est tactique."), ('ilyes',"Souriez !")]),
}
def lines():
    for n,(t,d,s) in EPS.items():
        c={}
        for who,txt in s:
            c[who]=c.get(who,0)+1; yield n,who,f'N{n}_{who}{c[who]}',txt
