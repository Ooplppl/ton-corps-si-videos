# Episodes 11 to 15. ('who', line) = speaking shot, image e{ep}_{who} ; ('IMG'|'ACT'|'SIL', image, seconds) = shot without voice
EPS = {
 11: ('Le minibus', 'ambiance_terrain', [
  ('SIL','e11_bus_rue',2.0), ('coach',"Montez. Le match est dans dix minutes."), ('kylian',"Coach, en vrai de vrai… qui conduit ?"),
  ('said',"Montez, montez ! C'est deux euros."), ('ilyes',"Deux euros ?! On est ton équipe !"), ('said',"Tarif équipe. Deux euros cinquante."),
  ('IMG','e11_scotch',1.6), ('ibou',"Tonton… le rétro tient avec du scotch."), ('said',"Du bon scotch."),
  ('kylian',"Coach, en vrai de vrai… il a le permis ?"), ('said',"J'ai mieux que le permis. J'ai l'habitude."),
  ('IMG','e11_peur',1.8), ('nassim',"Au bled, un bus comme ça, c'est du luxe."), ('coach',"On est où, là ?"),
  ('moussa',"Nid-de-poule de la boulangerie. Rue des Lilas."), ('IMG','e11_choc',1.6), ('ilyes',"Comment tu sais ça ?!"),
  ('moussa',"Dos-d'âne du Lidl. Encore trois minutes."), ('toni',"Il a raison… je sens le pain."),
  ('SIL','e11_arrivee',2.0), ('said',"Terminus ! Tout le monde descend."), ('ilyes_ext',"Tonton… c'est ta boucherie."),
  ('said_ext',"J'avais une livraison."), ('coach_ext',"Le match a commencé y'a une heure."),
  ('arbitre',"Vous allez au stade ? Je sais, deux euros.")]),
 12: ('Le couscous de Yemma', None, [
  ('SIL','e12_toni_rue',2.0), ('yemma',"Ilyes, t'es trop maigre. Mange."), ('ilyes',"Yemma, j'ai match dans une heure."),
  ('yemma',"Juste une petite assiette."), ('IMG','e12_montagne',1.8), ('ilyes',"Ça, c'est petit ?!"), ('IMG','e12_sonnette',1.4),
  ('toni_porte',"Salam Yemma Fatiha. Je passais par hasard."), ('ilyes',"T'habites à l'autre bout de la ville."),
  ('toni_porte',"Le hasard, il a pris le bus."), ('yemma',"Assieds-toi, mon fils."), ('ilyes',"Mon fils ?!"),
  ('toni',"Semoule roulée à la main. Ce matin."), ('yemma',"Comment tu sais ?"), ('toni',"Par une dame un peu énervée."),
  ('IMG','e12_choc',1.6), ('yemma',"C'est Ilyes qui m'a énervée."), ('kylian',"Coach, en vrai de vrai… on passait par hasard aussi."),
  ('coach',"Pareil."), ('IMG','e12_table',2.0), ('yemma',"Et votre match ?"), ('coach',"Quel match ?"),
  ('SIL','e12_sieste',2.2), ('ibou',"Coach… forfait. On a perdu trois à zéro."), ('coach',"Il reste du couscous ?"),
  ('yemma',"Prends une boîte. Tu la ramènes propre.")]),
 13: ('La préparation physique', 'ambiance_terrain', [
  ('coach',"Aujourd'hui : préparation physique."), ('toni',"Physique… comment ?"), ('coach',"Dix tours de terrain."),
  ('IMG','e13_choc',1.6), ('ibou',"Coach, j'ai une allergie."), ('coach',"À quoi ?"), ('ibou',"Au deuxième tour."),
  ('nassim',"Au bled, on court derrière les moutons."), ('ilyes',"T'as déjà rattrapé un mouton ?"), ('nassim',"Le principe, il est là."),
  ('SIL','e13_course',2.0), ('coach',"Moussa, pourquoi tu cours pas ?"), ('moussa',"Je cours dans ma tête. Neuvième tour."),
  ('kylian',"Coach, en vrai de vrai… le premier gagne quoi ?"), ('coach',"Un sandwich."), ('IMG','e13_toni_yeux',1.4),
  ('ACT','e13_toni_sprint',2.2), ('IMG','e13_chrono',1.4), ('said',"Neuf secondes. Il a battu mon bus."),
  ('ilyes',"Depuis quand tu cours comme ça ?!"), ('toni',"Depuis que coach a dit sandwich."), ('coach',"Toni, t'es mon attaquant."),
  ('toni',"Il est où, mon sandwich ?"), ('said',"Ici. C'est trois euros."), ('IMG','e13_toni_dead',2.0)]),
 14: ('La cotisation', 'ambiance_vestiaire', [
  ('coach',"Cotisation. Dix euros chacun."), ('IMG','e14_boite',1.5), ('ilyes',"Moi j'ai déjà payé."), ('coach',"En quelle année ?"),
  ('ilyes',"Une très bonne année."), ('kylian',"Coach, en vrai de vrai… je peux payer en cartes de foot ?"),
  ('toni',"J'ai cinq euros et un demi-kebab."), ('coach',"Garde le kebab."), ('toni',"Merci coach."),
  ('SIL','e14_ibou_fuite',1.8), ('coach',"Ibou, tu vas où ?"), ('ibou',"Prendre l'air. Jusqu'en septembre."),
  ('rayan',"Moi, c'est le Real qui paye."), ('coach',"Le Real de Bondy ?"), ('rayan',"Ils ont un peu de retard."),
  ('nassim',"Au bled, c'est le cousin qui paye."), ('ilyes',"Il est où, ton cousin ?"), ('nassim',"Au bled."),
  ('yemma',"Ilyes ! Ton argent. Et ton bonnet."), ('coach',"Madame, vous payez pour lui ?"), ('yemma',"Pour tout le monde. En galettes."),
  ('IMG','e14_galettes',1.6), ('coach',"On accepte."), ('said',"Je les revends deux euros pièce."),
  ('yemma',"Saïd. Touche une galette. Juste une."), ('said',"Non non non. Pardon."), ('IMG','e14_said_peur',1.6)]),
 15: ('La chaîne de Rayan', 'ambiance_terrain', [
  ('rayan',"Bienvenue sur ma chaîne ! Dix abonnés."), ('ilyes',"Dix ?"), ('rayan',"Neuf. Ma mère s'est désabonnée."),
  ('IMG','e15_telephone',1.4), ('rayan',"Coach, c'est quoi la tactique ?"), ('coach',"Ballon à Ilyes."), ('rayan',"Et après ?"),
  ('coach',"Après, on espère."), ('rayan',"Toni, tu joues à quel poste ?"), ('toni',"Libéro. Libéro du buffet."),
  ('rayan',"Ibou, un mot pour les adversaires ?"), ('ibou',"S'il vous plaît, pas trop fort."), ('IMG','e15_moussa_dort',1.4),
  ('moussa',"Rue des Lilas…"), ('kylian',"Coach, en vrai de vrai… on a déjà gagné un match ?"), ('coach',"Demande au vieux."),
  ('SIL','e15_porte',1.8), ('vieux',"Dernière victoire : douze mars. Adversaire absent."), ('ilyes',"Vous connaissez tous nos matchs ?!"),
  ('vieux',"Depuis ma fenêtre. J'ai que ça à faire."), ('IMG','e15_carnet',1.4), ('vieux',"Ta chaîne, elle paye les carreaux ?"),
  ('IMG','e15_choc',1.4), ('rayan',"Abonnez-vous ! …Courez !"), ('ACT','e15_fuite',2.2)]),
}
VOICE = {'kylian':'Charon','coach':'Orus','ilyes':'Alnilam','yemma':'Gacrux','said':'Algenib','toni':'Umbriel','ibou':'Sadachbia',
         'nassim':'Algieba','moussa':'Schedar','arbitre':'Rasalgethi','vieux':'Enceladus','rayan':'Fenrir'}
def lines():
    """[(ep, line_name, who, text)] ; image of the line = e{ep}_{who}"""
    out = []
    for ep, (_, _, L) in EPS.items():
        cnt = {}
        for it in L:
            if it[0] in ('IMG','ACT','SIL'): continue
            who, txt = it; cnt[who] = cnt.get(who, 0) + 1
            out.append((ep, f'E{ep}_{who}{cnt[who]}', who.split('_')[0], txt))
    return out
