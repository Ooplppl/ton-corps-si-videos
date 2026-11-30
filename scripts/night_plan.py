"""Writes prompts/hf01..hf10.json (images + Wan clips, Zelva look) and textes/hfXX.json (narration for tomorrow)."""
import json, os
STYLE = json.load(open('prompts/eureka2.json'))['style']
LOCK = (" Keep EXACTLY the art style of the input image for every frame: flat 2D European graphic novel illustration, thin fine black ink lines, "
        "stippled dot texture, salmon-pink skin, rosy cheeks and red nose, pastel periwinkle-blue shadows, coral sunlight shafts. "
        "The character's face, proportions and colors never change.")
V = {}
# each video: title, narration lines, 15 shots (image description, motion + camera)
V['hf01'] = ("Napoléon était-il vraiment petit ?", [
 "Napoléon, le petit empereur ? C'est faux !", "Il mesurait environ un mètre soixante-neuf, la taille normale d'un Français de son époque.",
 "Le problème, c'est le pouce français : plus long que le pouce anglais.", "Cinq pieds deux en France, ça faisait cinq pieds sept en Angleterre.",
 "Les caricaturistes anglais en ont profité pour le dessiner minuscule.", "Et sa garde impériale, choisie très grande, le faisait paraître encore plus petit.",
 "Résultat : deux cents ans plus tard, tout le monde croit qu'il était petit.", "Abonne-toi pour d'autres mythes de l'histoire !"], [
 ("Napoleon Bonaparte standing proudly in his grey coat and bicorne hat in a palace hall, hand in his waistcoat", "he lifts his chin proudly and adjusts his hat, slow push-in on his face"),
 ("a giant red question mark floating above a tiny silhouette of Napoleon on a parchment background", "the question mark bobs gently, slow pull-back"),
 ("Napoleon standing next to a wooden measuring scale on a wall marked in old units, a tailor measuring him", "the tailor raises the measuring tape, camera slowly tilts up"),
 ("a crowd of ordinary French soldiers and citizens of 1800 standing in a line, Napoleon among them, same height", "people shift their weight and look around, slow lateral pan"),
 ("close-up of two old rulers side by side, a French one and an English one, on a wooden desk with candles", "candle flames flicker, slow push-in on the rulers"),
 ("an English scholar in a powdered wig doing calculations with a quill, confused face", "he scratches his head with the quill, gentle push-in"),
 ("an English cartoonist in a London workshop drawing a tiny angry Napoleon on paper, laughing", "he draws quickly and laughs, slow pull-back reveals the workshop"),
 ("a London street with people laughing at caricature prints in a shop window", "people point and laugh, slow pan along the window"),
 ("the imperial guard, very tall soldiers with huge bearskin hats, standing in a row in a courtyard", "the soldiers stand still while flags wave, slow pan along the row"),
 ("Napoleon standing between two giant guards with tall bearskin hats, looking up at them, annoyed", "Napoleon looks up from one guard to the other, slow pull-back"),
 ("Napoleon sitting alone at a desk in his study at night writing letters by candlelight", "he writes and sighs, candle flickers, slow push-in"),
 ("a modern museum hall with a Napoleon bicorne hat in a glass case and visitors looking", "visitors walk slowly, gentle push-in on the hat"),
 ("a modern French teenager reading a history book on a sofa, surprised face", "he raises his eyebrows and turns a page, slow push-in"),
 ("Napoleon smiling with crossed arms in front of a tricolor flag waving in the wind", "the flag waves, he nods confidently, slow pull-back"),
 ("Napoleon pointing at the viewer with a smile in his palace hall, golden light", "he points and winks, slow push-in")])
V['hf02'] = ("Les Parisiens détestaient la tour Eiffel", [
 "En 1887, Paris construit une tour de fer de trois cents mètres. Et les Parisiens la détestent !",
 "Des artistes célèbres signent une lettre : un monstre, une cheminée d'usine, une honte.",
 "Gustave Eiffel répond : elle aura sa beauté à elle.", "Deux ans de chantier, dix-huit mille pièces, deux millions et demi de rivets.",
 "Elle devait être démontée après vingt ans.", "Elle a été sauvée grâce à la radio : son antenne était trop utile.",
 "Aujourd'hui, c'est le monument le plus visité au monde.", "Abonne-toi pour plus d'histoire de France !"], [
 ("Paris rooftops in 1887 with the unfinished base of the Eiffel tower rising, workers on iron beams", "slow crane-up from the rooftops to the iron structure"),
 ("angry Parisians in top hats and long dresses pointing at the iron construction, shocked faces", "they shake their fists and gasp, slow push-in"),
 ("a group of 19th-century artists in a café writing an angry letter with quills", "they argue and write, slow pan across the table"),
 ("close-up of an angry painter with a big beard holding the letter, frowning", "he waves the letter, slow push-in on his face"),
 ("Gustave Eiffel, man with a beard and a bowler hat, calmly reading the letter in his office with blueprints", "he lowers the letter and smiles calmly, gentle push-in"),
 ("Gustave Eiffel pointing at large blueprints of the tower on his desk", "his finger follows the lines, slow top-down push-in"),
 ("workers in caps riveting red-hot rivets on iron beams high above Paris", "sparks fly as they hammer, slow pull-back reveals the height"),
 ("a huge pile of iron pieces and rivets in a workshop yard", "workers carry beams past, slow pan"),
 ("the finished Eiffel tower in 1889 with a crowd at its base during the World's Fair", "flags wave, slow tilt up the tower"),
 ("a city official holding a calendar and a big wrench, thinking about dismantling the tower", "he scratches his chin, slow push-in"),
 ("a radio antenna at the top of the Eiffel tower sending glowing radio waves across the sky", "waves pulse outward, slow pull-back"),
 ("a radio operator with headphones in a small room listening to signals, happy face", "he adjusts the headphones and smiles, gentle push-in"),
 ("modern tourists taking photos in front of the Eiffel tower at golden hour", "tourists walk and take photos, slow pull-back"),
 ("the Eiffel tower at night sparkling with lights over the Seine", "lights twinkle, boats glide on the river, slow push-in"),
 ("Gustave Eiffel proudly standing at the top of his tower looking over Paris", "wind in his coat, he smiles, slow orbit around him")])
V['hf03'] = ("Le jour où la Joconde a disparu", [
 "Le 21 août 1911, la Joconde disparaît du Louvre.", "Le voleur ? Un vitrier italien, Vincenzo Peruggia, qui avait travaillé au musée.",
 "Il s'est caché dans un placard, puis il est sorti avec le tableau sous sa blouse.", "Pendant deux ans, personne ne la retrouve.",
 "Les gens font la queue… pour regarder le mur vide !", "En 1913, il essaie de la vendre à Florence et se fait arrêter.",
 "Grâce à ce vol, la Joconde est devenue le tableau le plus célèbre du monde.", "Abonne-toi pour d'autres histoires incroyables !"], [
 ("the grand gallery of the Louvre museum in 1911, empty in the early morning, golden light", "slow push-in down the long gallery"),
 ("an empty wall in the Louvre with four iron hooks where a painting used to hang", "dust floats in the light, slow push-in on the hooks"),
 ("a shocked museum guard in a uniform and kepi staring at the empty wall", "his mouth drops open, slow push-in on his face"),
 ("an italian glazier with a thick moustache wearing a white work smock, sneaking in a museum corridor", "he looks left and right nervously, slow lateral track"),
 ("a man hiding inside a dark wooden storage closet, peeking through a crack", "his eye moves behind the crack, slow push-in"),
 ("the man in a white smock walking out of the museum with a flat package hidden under his smock", "he walks quickly, slow track following him"),
 ("French policemen with kepis searching a Paris street with magnifying glasses", "they search and look around, slow pan"),
 ("newspapers flying in the air above a Paris kiosk with crowds reading", "papers flutter down, slow tilt down"),
 ("a long queue of Parisians in hats in the Louvre looking at an empty wall", "people lean forward to look, slow pull-back reveals the queue"),
 ("a small attic room with the man looking at a painting of a woman hidden in a trunk", "he lifts the lid slowly, gentle push-in"),
 ("the man in a suit in an art dealer's shop in Florence showing a wrapped painting", "the dealer leans in curiously, slow push-in"),
 ("two Italian policemen with feathered hats arresting the man politely in the shop", "the man raises his hands, slow pull-back"),
 ("museum workers carefully hanging a framed painting back on the Louvre wall, crowds cheering", "they lift the frame into place, slow push-in"),
 ("a modern crowd with phones raised in front of a famous painting behind glass", "phones flash, slow pull-back"),
 ("the museum guard from 1911 smiling with relief in front of the wall", "he wipes his forehead and smiles, slow push-in")])
V['hf04'] = ("Versailles : le palais où on ne se lavait presque pas", [
 "Versailles, le palais le plus luxueux d'Europe. Mais l'hygiène ? C'était spécial.",
 "À l'époque, on pensait que l'eau chaude ouvrait la peau aux maladies.", "Alors on se lavait… avec des linges secs et du parfum !",
 "Louis XIV changeait de chemise plusieurs fois par jour pour rester propre.", "Les toilettes ? Très rares pour des milliers de personnes.",
 "Les parfumeurs devenaient les rois de la cour.", "Et pourtant, Louis XIV avait une salle de bain en marbre… surtout pour impressionner.",
 "Abonne-toi pour d'autres secrets de l'histoire !"], [
 ("the palace of Versailles with its golden gates at sunrise, gardens and fountains", "fountains spray, slow push-in towards the palace"),
 ("the Hall of Mirrors filled with nobles in wigs and long coats chatting, chandeliers", "nobles bow and fan themselves, slow track along the hall"),
 ("a 17th-century doctor with a big black hat and a long robe warning a noble about a bathtub", "he wags his finger, slow push-in"),
 ("a noble nervously looking at a bowl of hot steaming water", "steam rises, he leans back worried, gentle push-in"),
 ("a servant rubbing a noble's arm with a dry white linen cloth in a bedroom", "the cloth moves, the noble looks satisfied, slow push-in"),
 ("a noble spraying perfume from a crystal bottle on his wig", "perfume mist sparkles, slow push-in"),
 ("King Louis XIV with a huge curly wig being dressed in a fresh white shirt by servants", "servants hold up the shirt, the king raises his arms, slow pull-back"),
 ("a wardrobe room full of white shirts and lace in Versailles", "shirts sway slightly, slow pan"),
 ("a crowded palace corridor with many courtiers waiting in line in front of a small door", "they tap their feet impatiently, slow pull-back"),
 ("a perfumer's shop with hundreds of glass bottles and a proud perfumer", "he holds up a bottle proudly, slow push-in"),
 ("courtiers sniffing perfumed handkerchiefs in the gardens, funny faces", "they sniff and smile, slow pan"),
 ("a luxurious marble bathroom with an octagonal marble bath and golden decorations, empty", "light shafts move, slow push-in"),
 ("King Louis XIV showing the marble bathroom to impressed foreign ambassadors", "ambassadors gasp, the king smiles, slow pull-back"),
 ("Louis XIV fully dressed and smiling with his cane in the gardens of Versailles", "he walks a few steps, slow track"),
 ("sunset over the gardens of Versailles with the palace in the background", "birds fly, slow pull-back")])
V['hf05'] = ("Pourquoi Paris s'appelle Paris ?", [
 "Il y a plus de deux mille ans, Paris n'existait pas.", "Sur une petite île de la Seine vivait un peuple gaulois : les Parisii.",
 "Ils étaient pêcheurs, commerçants, et frappaient de magnifiques pièces en or.", "Les Romains arrivent et appellent la ville Lutèce.",
 "Mais au quatrième siècle, la ville prend le nom de son peuple : Paris.", "Cette petite île existe toujours : c'est l'île de la Cité.",
 "Alors la prochaine fois que tu dis Paris, tu dis bonjour aux Parisii !", "Abonne-toi pour d'autres origines de noms !"], [
 ("a wild green river valley with forests and a winding river, no buildings, sunrise", "mist drifts, slow aerial push-in"),
 ("a small island in a river with a Gaulish village of round thatched huts", "smoke rises from the huts, slow aerial pull-back"),
 ("Gaulish fishermen with long moustaches pulling a net from the river on a wooden boat", "they pull the net, water drips, slow push-in"),
 ("a Gaulish market with traders selling pottery, fish and cloth", "people trade and talk, slow pan"),
 ("close-up of shiny ancient golden coins with a horse design on a wooden table", "the coins glint, slow push-in"),
 ("a Gaulish craftsman hammering a golden coin in his workshop", "the hammer strikes and sparks fly, gentle push-in"),
 ("Roman officials in togas arriving by boat at the island", "the boat glides, slow lateral track"),
 ("a Roman stone town with a forum and baths on the river bank, sunny", "people walk in the forum, slow aerial push-in"),
 ("a Roman engraver carving the word LUTETIA on a stone sign", "chips fly from the chisel, slow push-in"),
 ("a 4th-century town council meeting in a stone hall, people raising hands", "they raise hands one by one, slow pull-back"),
 ("the medieval Ile de la Cite with stone houses and bridges, aerial view", "clouds drift, slow push-in"),
 ("the modern Ile de la Cite in Paris seen from above with the Seine and bridges", "boats move on the river, slow aerial orbit"),
 ("a modern French girl in a hoodie waving at a ghostly smiling Gaulish fisherman", "they both wave, slow push-in"),
 ("a Gaulish chief with a winged helmet smiling proudly at the viewer", "he crosses his arms and nods, slow push-in"),
 ("Paris rooftops at golden hour", "slow pull-back over the city")])
V['hf06'] = ("Les premiers passagers d'une montgolfière", [
 "1783 : les frères Montgolfier inventent le ballon à air chaud.", "Mais personne ne sait si on peut respirer là-haut.",
 "Alors les premiers passagers sont… un mouton, un canard et un coq !", "Devant le roi Louis XVI, à Versailles, le ballon s'envole.",
 "Huit minutes de vol, trois kilomètres. Les trois animaux atterrissent vivants.", "Deux mois plus tard, deux hommes osent enfin monter à bord.",
 "C'était le premier vol humain de l'histoire, depuis Paris.", "Abonne-toi pour d'autres inventions françaises !"], [
 ("two brothers in 18th-century clothes watching smoke rise from a fire into a paper bag in their workshop", "the bag inflates and rises, slow push-in"),
 ("a giant blue and gold decorated hot air balloon being inflated in a courtyard", "the balloon swells, slow tilt up"),
 ("worried scientists in powdered wigs looking up at the sky with a telescope", "they point upward, slow push-in"),
 ("a sheep, a duck and a rooster standing in a wicker basket looking confused", "the animals look around, the duck flaps its wings, slow push-in"),
 ("King Louis XVI and a crowd of nobles watching in the courtyard of Versailles", "the crowd leans forward, slow pan"),
 ("the hot air balloon lifting off above the crowd at Versailles", "the balloon rises, slow tilt up following it"),
 ("the sheep, duck and rooster in the basket high in the sky above clouds", "the rooster crows, clouds pass, slow orbit"),
 ("the balloon flying over fields and a small village, aerial view", "the balloon drifts, slow track"),
 ("the basket landing in a field and farmers running towards it", "farmers run and wave, slow pull-back"),
 ("the sheep happily eating grass next to the landed basket", "the sheep chews, slow push-in"),
 ("two brave men in 18th-century coats stepping into a balloon basket", "they wave goodbye, slow push-in"),
 ("the balloon with two men flying over the rooftops of Paris in 1783", "they wave at people below, slow aerial track"),
 ("Parisians on the rooftops cheering and throwing hats", "hats fly, slow pan"),
 ("the Montgolfier brothers shaking hands proudly in front of their balloon", "they shake hands and smile, slow pull-back"),
 ("a colorful hot air balloon drifting in a pastel sunset sky", "slow pull-back")])
V['hf07'] = ("Charlemagne ne savait presque pas écrire", [
 "Charlemagne, le grand empereur… qui avait du mal à écrire !", "Il savait lire, parlait plusieurs langues, mais écrire, c'était dur pour lui.",
 "Il gardait des tablettes sous son oreiller pour s'entraîner la nuit.", "Mais il avait commencé trop tard, et ses lettres restaient maladroites.",
 "Alors il a décidé que les autres apprendraient mieux que lui.", "Il crée des écoles et invente même une nouvelle écriture plus lisible.",
 "Nos lettres minuscules viennent en partie de cette écriture !", "Abonne-toi pour d'autres secrets de l'histoire !"], [
 ("Emperor Charlemagne with a long white beard and a golden crown on a throne in a stone palace", "he strokes his beard, slow push-in"),
 ("Charlemagne frowning at a wax tablet, holding a stylus clumsily", "he tries to write and frowns, slow push-in"),
 ("Charlemagne talking with foreign messengers in a great hall", "he gestures while speaking, slow pan"),
 ("Charlemagne in bed at night pulling a wax tablet from under his pillow, candle light", "he sneaks the tablet out, slow push-in"),
 ("close-up of wobbly clumsy letters written on a wax tablet", "the candle light flickers, slow push-in"),
 ("Charlemagne sighing and throwing the stylus on the bed", "he sighs, slow pull-back"),
 ("Charlemagne standing up with determination pointing at a map", "he points firmly, slow push-in"),
 ("a medieval classroom with children sitting on benches writing on tablets with a teacher", "children write, the teacher walks, slow pan"),
 ("a scriptorium workshop with scribes copying books at wooden desks", "quills move, slow track"),
 ("close-up of beautiful round small letters being written with a quill on parchment", "the quill writes, slow push-in"),
 ("a library with shelves of medieval books in a stone room", "dust floats, slow push-in"),
 ("a modern French student writing in a notebook at school", "he writes, slow push-in"),
 ("Charlemagne looking over the shoulder of a child writing, proud", "he smiles and nods, slow push-in"),
 ("Charlemagne smiling on his throne holding a book", "he raises the book, slow pull-back"),
 ("a stone palace at sunset", "slow pull-back")])
V['hf08'] = ("La statue de la Liberté est française", [
 "La statue de la Liberté, symbole de l'Amérique… a été fabriquée à Paris !",
 "Son sculpteur, Auguste Bartholdi, est français.", "Et sa structure intérieure ? C'est Gustave Eiffel, encore lui !",
 "Elle a été construite dans un atelier parisien, puis démontée en trois cent cinquante morceaux.", "Elle a traversé l'Atlantique en bateau, dans deux cent quatorze caisses.",
 "C'était un cadeau de la France aux États-Unis, en 1886.", "Et Paris en garde plusieurs petites sœurs, comme sur l'île aux Cygnes.",
 "Abonne-toi pour plus d'histoire !"], [
 ("the Statue of Liberty in New York harbour at sunrise", "seagulls fly, slow push-in"),
 ("a Paris workshop in 1880 with a giant copper head of the statue and workers around it", "workers hammer copper, slow pull-back reveals the head"),
 ("Auguste Bartholdi, a man with a moustache and a bowler hat, sculpting a small clay model", "he shapes the clay, slow push-in"),
 ("Gustave Eiffel with a beard studying an iron skeleton drawing", "he traces the drawing, slow push-in"),
 ("the iron skeleton of the statue standing in a Paris street above the rooftops", "workers climb it, slow tilt up"),
 ("Parisians in hats amazed in front of the giant statue in the street", "they point and gasp, slow pull-back"),
 ("workers taking apart copper pieces and putting them into wooden crates", "they lift pieces into crates, slow pan"),
 ("a pile of wooden numbered crates on a harbour dock in France", "a crane lifts a crate, slow tilt up"),
 ("a steam ship crossing the Atlantic ocean with waves", "the ship rocks on waves, slow track"),
 ("workers in New York assembling copper pieces on the pedestal", "they bolt the pieces, slow tilt up"),
 ("a ceremony in 1886 with French and American flags and fireworks", "flags wave, slow pull-back"),
 ("a small Statue of Liberty on an island in the Seine in Paris with the Eiffel tower behind", "boats pass, slow push-in"),
 ("Bartholdi and Eiffel shaking hands proudly", "they shake hands, slow push-in"),
 ("the face of the Statue of Liberty close-up in golden light", "clouds pass behind, slow pull-back"),
 ("New York harbour at sunset with the statue", "slow pull-back")])
V['hf09'] = ("Quatre ados ont trouvé Lascaux grâce à un chien", [
 "Septembre 1940. Un chien, Robot, disparaît dans un trou en Dordogne.", "Son maître, Marcel, dix-huit ans, revient avec trois copains pour l'explorer.",
 "Ils descendent avec une lampe… et découvrent des centaines de peintures d'animaux.", "Des chevaux, des taureaux, des cerfs, peints il y a très longtemps.",
 "Les garçons gardent le secret quelques jours, puis préviennent leur instituteur.", "La grotte devient si célèbre qu'on la ferme pour la protéger.",
 "Aujourd'hui, on visite une copie parfaite : Lascaux IV.", "Abonne-toi pour d'autres découvertes incroyables !"], [
 ("a forest in the French countryside in autumn 1940 with a small dog running", "the dog runs through leaves, slow track"),
 ("a small dog sniffing at a dark hole under a fallen tree", "the dog sniffs and wiggles its tail, slow push-in"),
 ("four teenage boys in 1940s clothes and caps looking down a hole in the forest", "they lean forward curiously, slow push-in"),
 ("a teenage boy holding an oil lamp sliding down into a dark cave", "the lamp swings, slow tilt down"),
 ("four boys in a cave holding lamps looking up amazed", "lamp light flickers on their faces, slow push-in"),
 ("prehistoric cave paintings of horses and bulls on a cave wall lit by a lamp", "light moves across the wall, slow pan"),
 ("close-up of a painted red and black horse on a rock wall", "flickering light, slow push-in"),
 ("the boys whispering together in the forest putting a finger on their lips", "they whisper and nod, slow push-in"),
 ("an old village teacher with glasses and a moustache following the boys into the forest", "they walk together, slow track"),
 ("the teacher in the cave with his mouth open looking at the paintings", "he raises his lamp, slow push-in"),
 ("a line of visitors in 1950s clothes waiting at a cave entrance", "people move forward, slow pull-back"),
 ("a heavy door being closed at the cave entrance by guards", "the door swings shut, slow push-in"),
 ("a modern museum building in the countryside with visitors looking at a replica cave wall", "visitors walk, slow pan"),
 ("the small dog sitting proudly next to the four boys", "the dog wags its tail, slow push-in"),
 ("Dordogne valley at sunset with the forest", "slow aerial pull-back")])
V['hf10'] = ("Le canal construit par un homme têtu", [
 "Au dix-septième siècle, pour aller de l'Atlantique à la Méditerranée, il fallait faire le tour de l'Espagne.",
 "Un homme, Pierre-Paul Riquet, a une idée folle : creuser un canal à travers la France.", "Le problème : comment amener l'eau en haut des collines ?",
 "Riquet trouve la solution : des réservoirs dans la Montagne Noire.", "Douze mille ouvriers creusent pendant quatorze ans.",
 "Riquet y met toute sa fortune, et meurt quelques mois avant la fin.", "Le canal du Midi ouvre en 1681, et il fonctionne encore aujourd'hui.",
 "Abonne-toi pour d'autres héros oubliés !"], [
 ("a map of France and Spain on old parchment with a ship route going around Spain", "a small ship moves along the route, slow push-in"),
 ("a wooden sailing ship struggling in big waves", "the ship rocks, slow track"),
 ("Pierre-Paul Riquet, a man with long curly hair and a moustache, drawing a line on a map with a quill", "he draws a line, slow push-in"),
 ("Riquet presenting his plans to King Louis XIV and ministers in a palace", "ministers frown, the king listens, slow pan"),
 ("rolling green hills with a small river, Riquet scratching his head", "wind in the grass, slow pull-back"),
 ("Riquet in the Black Mountain forest pointing at springs and streams", "water flows, slow push-in"),
 ("a large stone reservoir lake surrounded by forest", "ripples move, slow aerial push-in"),
 ("hundreds of workers with shovels and wheelbarrows digging a long canal", "they dig, slow pull-back reveals the length"),
 ("workers building stone locks with gates", "a gate swings, slow push-in"),
 ("Riquet counting gold coins sadly at his desk", "he stacks coins and sighs, slow push-in"),
 ("Riquet as an older tired man looking at the canal from a hill", "wind in his hair, slow pull-back"),
 ("the opening of the canal in 1681 with boats and a cheering crowd", "boats glide, flags wave, slow pan"),
 ("the modern Canal du Midi lined with tall plane trees and a small boat", "the boat glides, light through leaves, slow track"),
 ("a family on a modern rental boat waving on the canal", "they wave, slow push-in"),
 ("Riquet smiling at the viewer with his map rolled under his arm", "he nods, slow push-in")])

os.makedirs('textes', exist_ok=True)
for k, (title, lines, shots) in V.items():
    assert len(shots) == 15, k
    J = {'engine': 'agnes', 'try': 1, 'size': [768, 1344], 'style': STYLE, 'upscale': 'lanczos',
         'model': 'Wan-AI/Wan2.2-TI2V-5B-Diffusers', 'steps': 12, 'cfg': 3.0, 'images': {}, 'videos': {}}
    for i, (img, mot) in enumerate(shots, 1):
        n = f's{i:02d}'
        J['images'][n] = img
        J['videos'][n] = {'image': f'images/{k}/{n}.jpg', 'prompt': mot + '. Subtle, natural movement.' + LOCK + ' No text.'}
    json.dump(J, open(f'prompts/{k}.json', 'w'), ensure_ascii=False, indent=1)
    json.dump({'title': title, 'lines': lines}, open(f'textes/{k}.json', 'w'), ensure_ascii=False, indent=1)
print('ok', len(V))
