# 6 videos test : titre géant dès l'image 1, action d'abord, 25-35 s, chute qui boucle.
# ('IMG'|'ACT', image, secondes) = plan muet ; (perso, texte) = réplique, image p_{perso}_{decor}
T = {
 1: ('Le pote qui dit « je suis à 2 minutes »', 'rue', [
  ('IMG','t1a',1.6), ('kylian',"Je suis à deux minutes !"), ('ilyes',"Ton oreiller, je l'entends."), ('kylian',"C'est le bus."),
  ('ilyes',"Le bus ronfle ?"), ('kylian',"Je mets mes chaussures."), ('ilyes',"Il y a une heure, tu les mettais."),
  ('kylian',"C'est des grandes chaussures."), ('IMG','t1b',1.4), ('ilyes',"Le match est fini, Kylian."), ('kylian',"Parfait. Je suis à deux minutes.")]),
 2: ('Le pote qui a « pas faim »', 'vestiaire', [
  ('IMG','t2a',1.6), ('ilyes',"Tu veux des frites ?"), ('toni',"Non non. Pas faim."), ('ilyes',"Sûr ?"), ('toni',"Juste une."),
  ('IMG','t2b',1.4), ('ilyes',"Toni, c'était la barquette."), ('toni',"Une barquette."), ('ilyes',"Et mon sandwich ?"),
  ('toni',"Il avait l'air seul."), ('ilyes',"T'avais pas faim !"), ('toni',"Imagine si j'avais faim.")]),
 3: ('Ta mère quand tu dis « je m\'ennuie »', 'salon', [
  ('IMG','t3a',1.6), ('ilyes',"Je m'ennuie."), ('yemma',"Qui a dit ça ?"), ('ilyes',"Personne."), ('yemma',"La vitre. Le tapis. Le balcon."),
  ('ilyes',"J'ai un match !"), ('yemma',"Tu t'ennuyais."), ('IMG','t3b',1.6), ('ilyes',"Yemma, je m'amuse beaucoup."), ('yemma',"Bien. Amuse-toi avec le four.")]),
 4: ('Le pote qui te doit 5 €', 'rue', [
  ('IMG','t4a',1.6), ('ilyes',"Mes cinq euros."), ('kylian',"Techniquement, c'est les miens."), ('ilyes',"Comment ça ?"),
  ('kylian',"Tu me les as donnés."), ('ilyes',"Prêtés !"), ('kylian',"J'ai pas entendu la différence."), ('ilyes',"T'as un billet dans la main."),
  ('kylian',"C'est pour quelqu'un."), ('ilyes',"Qui ?"), ('kylian',"Moi. Il me doit rien.")]),
 5: ('Le pote qu\'on a mis gardien de force', 'terrain', [
  ('IMG','t5a',1.6), ('ibou',"Je veux pas être gardien !"), ('coach',"Juste cinq minutes."), ('ibou',"Le ballon va vite."), ('coach',"C'est un ballon."),
  ('ibou',"Il me regarde."), ('IMG','t5b',1.6), ('ilyes',"Ibou, t'as arrêté le tir !"), ('ibou',"J'ai pas fait exprès."),
  ('coach',"Parfait. Tu restes toute la saison."), ('ibou',"Je veux pas être gardien !")]),
 6: ('Le pote qui fait le pro à l\'échauffement', 'terrain', [
  ('IMG','t6a',1.6), ('kylian',"Regarde la technique."), ('coach',"On a pas commencé."), ('kylian',"Étirement de champion."),
  ('coach',"Lève-toi."), ('kylian',"Je peux plus."), ('coach',"T'as quoi ?"), ('kylian',"La technique est coincée."),
  ('IMG','t6b',1.4), ('coach',"Une ambulance ?"), ('kylian',"Une caméra d'abord.")]),
}
