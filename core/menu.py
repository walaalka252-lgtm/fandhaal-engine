"""What every machine can do: its scenes, the slots of each scene, the line under its picture on the storyboard. The page (web/) draws them; run.py menu prints them; check compares a plan with them.
One machine = ONE style, in 16:9 and in 9:16. The two storyboards of a film are the same style: other scenes, other light."""
COMMON='do w at in again note board own side set'.split()
NAMES={1:'Mashiin 1 · Kaarar',2:'Mashiin 2 · Dukumenteri',3:'Mashiin 3 · Far iyo Iftiin',4:'Mashiin 4 · Buluug',5:'Mashiin 5 · Qolka Cas'}
# the two storyboards: (name, line, paper, ink, accent)
LOOKS={
2:{'A':('Galka','Sawirro, waraaqo iyo sannado mugdi ku jira','#14211f','#ece9e1','#de4537'),'B':('Hoolka','Shay, tirooyin iyo dunida oo iftiimaysa','#0c2230','#ffffff','#f39a3c')},
3:{'A':('Far dahab ah','Erayadiisa oo farro kala duwan ku qoran','#2a1206','#ffffff','#f1d9a8'),'B':('Far cas','Erayadiisa oo farro kala duwan ku qoran','#2a0a08','#ffffff','#f0443a')},
4:{'A':('Buluug qoto dheer','Qolkiisu wuxuu isu beddelayaa iftiin buluug ah','#0b3fb8','#ffffff','#bfe0ff'),'B':('Buluug furan','Qolkiisu wuxuu isu beddelayaa cir iftiin leh','#dcefff','#0b2350','#1a66ff')},
5:{'A':('Erayada waaweyn','Erayo waaweyn oo qolka dhexdiisa taagan','#1c0708','#ffffff','#f0353a'),'B':('Meelaha madow','Qolka cas iyo sawirro gaaban oo mugdi ah','#1c0708','#ffffff','#f0353a')}}
# scene: (1 = needs him, 2 = he is seen in it but it can stand without him, 0 = he is not seen · slots · fields of an item · what it does · the line on the storyboard · seconds it needs)
SC={
2:{
'talk':(1,'tag near','','he alone, dark and sharp in teal light, the whole picture. "tag":"40|maalmood" = a small sign in the corner','Qofka oo mugdi iyo iftiin cagaaran ku jira',.9),
'photo':(2,'items back','t n art icon img w','1 to 4 photographs in white frames are laid on the dark table, a name is typed under each, a red thread runs from one to the next. "back" = wide letters far behind','Sawirro xadhig cas isku xiran',2.2),
'title':(2,'text small sub','','a name, a term or 2 to 3 words (|) in wide letters that search and find themselves; "small" = a red sign over it, "sub" = a small line at the foot','Eray xarfihiisu is raadinayaan',1.9),
'timeline':(2,'items','n t art icon img w','years on a line, the camera rides along it: 2 to 6 items {"n":"1960","t":"Xornimada"}; a picture stands over the year','Sannado xariiq ku yaal, kaamiraduna way raacaysaa',3.0),
'page':(2,'text small','','a typed page under a lamp: his own words as he says them (without "text"), or a sentence; *word* is marked red. "small" = the head of the page','Weedhiisa oo warqad lagu garaacayo',2.6),
'globe':(2,'items','t n place at w','the earth turns to 1 to 3 countries or towns, the country lights up, its name stands over the earth; "n" = a number or a year on it','Dunida oo dalka u wareegaysa',2.6),
'map':(2,'items','t place at w','a dark map: 1 to 5 places light up on their words, the way between them is drawn','Khariidad mugdi ah iyo jidka u dhexeeya',2.6),
'object':(2,'items','t n art icon img w','a thing stands in a hall: the first item with a drawing; 1 to 5 more items open as signs in the air beside it: {"n":"40","t":"maalmood"} or {"t":"Dib u dhac"}','Shay hool dhexdiis taagan iyo cabbirradiisa',2.6),
'count':(2,'items big','n t art icon img w','a number of blue glass rolls in: 1 item {"n":"$17,000","t":"kharash"}, its drawing stands under it','Tiro galaas ah oo soo rogmanaysa',2.0),
'cards':(2,'items','t sub n art icon img w','2 to 6 tall cards slide past on a light page, the one that is named comes near; "sub" = a small word under the name','Kaarar dhaadheer oo mid mid u soo dhowaanaya',2.4),
'cube':(2,'items','t w','a cube of light with 2 to 4 numbered corners, their names beside it: parts of one thing','Sanduuq iftiin ah iyo qaybihiisa',2.4),
'layers':(2,'items','t w','2 to 4 rings of enamel lift apart, each has its name: layers, levels, what lies under what','Lakabyo kala kacaya, mid walbana magac leh',2.6),
'end':(0,'big','','the last picture: "big":"MAGACA|weedh yar"','Sawirka ugu dambeeya',1.6)},
3:{
'talk':(1,'behind kind cap shot','','he speaks in his room of light. "cap" = how his words stand: word (one by one on the chest) band pill none; "behind":"eray|eray" = lines behind his head, "kind": stroke edge heavy','Qofka oo hadlaya, ereyadiisu laabtiisa ku jiraan',.9),
'chest':(1,'text behind kind','','his words as a block of letters of different kinds on his chest','Weedha oo farro kala duwan ku dhisan',1.4),
'side':(1,'text','','the block stands beside his head, partly behind his hair','Weedha oo madaxiisa dhinaciisa taagan',1.6),
'behind':(1,'text kind cap','','2 to 4 lines behind his head. "kind": stroke (long strokes run behind him) edge heavy (as wide as the picture)','Erayo madaxiisa gadaashiisa maraya',1.6),
'tall':(1,'big cap','','ONE word (at most 9 letters) as a very high wall of thick letters behind him','Eray aad u dheer oo gadaashiisa taagan',1.4),
'upright':(1,'big small text','','"big" = one word upright at the edge, his words as a block at the other side','Eray taagan iyo weedha oo dhinaca kale jirta',1.6),
'focus':(1,'big','','he goes out of focus, one word is sharp','Isagu wuu mugdoobayaa, erayguna wuu cad yahay',1.3),
'dim':(1,'text','','the light goes down until he is hardly seen: one word after the other, each with a long stroke','Iftiinka ayaa damaya, erayaduna mid mid ayay u soo baxayaan',1.6),
'mono':(1,'cap','','the picture loses its colour, he goes on speaking','Muuqaalku wuxuu noqonayaa madow iyo caddaan',1.2),
'close':(1,'text','','very near, black and white, a line of light along his outline, his words beside him','Weji dhow oo khad iftiin ahi ku wareegsan yahay',1.6),
'neon':(1,'big small','','all dark: he sits small under ONE number or word that begins to glow','Tiro mugdiga ka ifaysa',1.6),
'ring':(1,'text','','all dark, a ring of light behind his head, his words on the chest','Giraan iftiin ah oo madaxiisa gadaashiisa jirta',1.6),
'panes':(1,'text','','panes of coloured light open behind him, the block stands in them','Daaqado midab leh oo furmaya',1.8),
'flat':(0,'text ground','','an empty page ("ground":"black" or white): one word after the other, very clean','Bog maran iyo hal eray',1.2),
'page':(1,'text things','','he is cut out on a white page, 1 to 4 things (names of drawings) stand behind him','Isaga oo la gooyay iyo waxyaabo gadaashiisa taagan',1.8),
'rain':(0,'text things','','a white page: the sentence as a column of large letters, things lie in fans at the edges and fall','Weedh weyn iyo waxyaabo hareeraheeda ka soo dhacaya',1.8),
'end':(0,'big','','the last picture: black, "big":"Magaca|weedh yar"','Sawirka ugu dambeeya',1.4)},
4:{
'talk':(1,'','','he speaks in his own room, nothing else','Qofka oo qolkiisa ka hadlaya',.9),
'say':(2,'text ground','','the room melts into blue light, one sentence in large letters stands beside him; *word* in the light colour (without "text": his words)','Weedh weyn oo dhinaciisa taagan',1.4),
'question':(2,'text items ground','t n art icon img w','an app sign (1 to 3 items) and a question under it','Calaamad iyo su’aal ka hooseeya',1.8),
'cards':(2,'items ground','t n art icon img w','1 to 4 white cards come to him, one for each thing he names','Kaarar cad oo mid mid ugu soo dhacaya',1.8),
'card':(2,'title small items ground','n','one large card in perspective with a name on it; "small" = a line, one item {"n":"250$"} = what stands in its corner','Hal kaar oo weyn oo magac ku qoran yahay',1.6),
'steps':(2,'items ground','t art icon img w','2 to 5 numbered steps on a line that grows downwards, he is in a window','Tallaabooyin tiro leh oo mid mid u soo baxaya',2.4),
'pair':(2,'title items ground','t art icon img w','two pictures left and right of him, waves of light run from the first to the second','Laba sawir oo mawjado isku xirayaan',2.0),
'list':(2,'title items','t art icon img w','a title in fine letters and 2 to 5 small pictures; a hand ticks one after the other','Liis gacani calaamadinayso',2.6),
'progress':(2,'value items ground','t art icon img ok w','1 or 2 tall pictures (right and wrong) and a bar of glass that fills to "value" per cent','Xariiq galaas ah oo buuxsamaysa',2.2),
'trio':(0,'items','t art icon img w','three tall pictures in a half circle, he is not seen','Saddex sawir oo wareeg u taagan',2.0),
'wall':(2,'items','t n art icon img w','a wall of pictures all round him (3 to 13 items, the engine fills it)','Darbi sawirro ah oo hareerihiisa ah',1.8),
'panel':(2,'items ground','t n art icon img w','a pane of glass: one picture and up to 4 facts {"t":"Qiimo","n":"40"}','Galaas sawir iyo xog leh',2.2),
'version':(2,'items ground','n t art icon img w','two app signs: the thing, and a number that counts {"n":"40","t":"maalmood"}','Laba calaamadood: shayga iyo tirada',1.8),
'story':(2,'text items rain','art icon img w','a night picture: two lines in fine letters (|), the thing under them; "rain":false = no rain','Habeen, laba saf oo qoraal ah iyo hal shay',2.0),
'behind':(2,'title items ground','t art icon img','ONE thing, very large, behind his head','Shay weyn oo madaxiisa gadaashiisa jira',1.4),
'number':(2,'title items ground','n t w','a very large number counts, its name under it, a line rises','Tiro weyn oo tirinaysa',1.8),
'versus':(2,'items','t art icon img ok w','two tall pictures beside him in his own room, each with a tick or a cross ("ok":true / false)','Labo shay: mid sax ah iyo mid khalad ah',2.0),
'end':(0,'big items','art icon img','the last picture: a sign and "big":"Magaca|weedh yar"','Sawirka ugu dambeeya',1.4)},
5:{
'talk':(1,'shot','','he speaks in the red room, thin single words on his chest','Qofka oo qolka cas ka hadlaya',.8),
'giant':(1,'big over front small white grow light','','ONE word, or 2 to 3 after another ("A|B"), as very large solid letters behind him. "over" = small handwriting over it, "front" = a solid word before him','Eray aad u weyn oo gadaashiisa taagan',1.1),
'arc':(1,'text shot','','his words run on a ring around his head','Ereyadiisa oo madaxiisa ku wareegsan',1.4),
'front':(1,'big small white','','one solid word stands before his chest, "small" = handwriting over it','Eray laabtiisa hortiisa taagan',1.1),
'shape':(1,'big ground grow','','a white page ("ground":"grey"), he is only a black outline, the words run around his head','Hooskiisa madow iyo erayo ku wareegsan',1.4),
'studio':(1,'small big','','a white studio: he is very large at the edge and small behind "big"','Istuudiyo cad iyo hal eray',1.3),
'calendar':(0,'big small month days from to key text cap','','a calendar on a dark table: the days "from" to "to" are ringed one after the other, "big" = a solid number at its edge, "month" = its name','Maalmo mid mid loo calaamadinayo',1.8),
'phone':(0,'name kind message text','','a telephone in the dark: a call ("name", "kind":"mobile") or a "message"; his words stand beside it','Taleefan mugdiga ka soo dhacaya',1.8),
'cinema':(2,'text','','a dark cinema: he is a black outline on the red screen, the words are written beside him','Shineemo mugdi ah, isaguna shaashadda ku jira',1.8),
'poster':(2,'text ground things','','one flat colour ("ground":"paper"): white words, a black outline of him or of one thing','Bog hal midab ah iyo hoos madow',1.3),
'walls':(2,'text','','a room built of letters: "back|left|right|ceiling", he sits in the middle','Qol erayo ka dhisan',1.8),
'cards':(2,'items ring','t art icon img w','2 to 5 cards fan out beside him; "ring":true = they turn around him','Kaarar dhinaciisa ka furmaya',1.8),
'dark':(0,'big cap white','','black: a small white word, under it ONE giant word under an arch: "yar|WEYN"','Mugdi iyo hal eray oo weyn',1.3),
'stage':(0,'big items floor cap','t art icon img w','a red stage: a tall thin word, 1 to 5 round lights with signs, "floor":"eray eray" = words that lie on the floor','Masrax cas iyo nalal calaamado leh',1.8),
'signs':(1,'big items white','t art icon w','2 to 5 round glossy signs in an arch over his head, a giant word behind','Calaamado wareegsan oo madaxiisa dul yaal',1.8),
'end':(0,'big','','the last picture: black, dots of light meet: "big":"MAGACA|weedh yar"','Sawirka ugu dambeeya',1.6)}}
HELP={
2:"""a PLACE is one item: {"t":"Muqdisho"}. The engine knows countries and large towns by their Somali and English names. Another name on the map, or a place it does not know: {"t":"Dekedda","place":"Berbera"}, {"t":"Tuulada","at":[45.3,2.0]} ([longitude, latitude])
"window":false in a scene = he is not in its corner. "ground": dossier hall space light floor (every scene has its own; leave it out)""",
3:"""TEXTS follow the voice by themselves: without "text" the scene sets his own words. With "text": | = new line, *word* handwriting, **word** heavy, ~word~ outline, _word_ small, ^word^ fine
"line":"Sanadka cusub|40 maalmood" in the plan (beside "world") = two tiny lines that stand at the foot of the whole film. "things":["hourglass-done","alarm-clock"] = solid drawings. "set":0 to 7 = another way of setting the same words (chest, side, ring, panes)""",
4:""""ground": deep night soft sky (the light behind him; every scene has its own, leave it out). Every item takes a picture: "art":"trophy", or "img":"/full/path.jpg" = what the person sent
He glides from place to place by himself: beside the text, in a window, in the middle. Never two scenes of one kind after another""",
5:"""Words are things here: keep them short. "big" words of at most 8 letters stand best. He goes on speaking under every picture: a new one every 1.2 to 3 seconds, fast"""}
# ---- machine 1 in 16:9 with a speaker: another way of building, one camera on him that never cuts
WIDE_NAMES={'A':('Kaarar sabbaynaya','Qofku shaashadda oo dhan, waxyaabuhu hareerihiisa ayay ka soo baxaan','#0b0f18','#ffffff','#2f6bff'),'B':('Daaqad iyo bog iftiin ah','Qofku daaqad ayuu ku jiraa, bogga iftiinka lehna wuu sharxayaa','#2f7dd2','#ffffff','#2f6bff')}
ITW='t s kind list no big bars art icon me n bw img clip from days to good dark w'
WIDE={
'A':{
'talk':(1,'','','the speaker full screen, what he says small below him','Qofka oo hadlaya, qoraal yar ayaa hoostiisa ka soo baxaya'),
'float':(1,'items',ITW,'1 to 4 cards come out of the depth around him, each on its word, and float','Kaararka ayaa hareerihiisa ka soo sabbaynaya'),
'side':(1,'title big small','','he moves to one side, the sentence stands on the other; "*word*" (one, the word that counts) gets a field of colour; "big" = a number that counts up','Isagu dhinac ayuu u dhaqaaqayaa, weedhuna dhinaca kale ayay ka soo baxaysaa'),
'screen':(1,'title items small full',ITW,'he moves to one side, ONE item on a screen of glass beside him; "full":1 = the screen grows until it fills the picture and leaves again (best with kind map, img, clip; needs 5 s)','Shaashad galaas ah ayaa dhinaciisa ka soo baxaysa'),
'tiles':(1,'title items','t n icon art no w','2 to 5 small tiles in a row before him, a word or a number on each','Labo ama ka badan oo sanduuqyo yaryar ah ayaa hortiisa ku soo baxaya'),
'link':(1,'items',ITW,'exactly 2 cards left and right, a dotted way runs over his head from the first to the second','Labo kaar oo khad dhibco ahi isku xirayo')},
'B':{
'talk':(1,'','','the speaker full screen, what he says small below him','Qofka oo shaashadda oo dhan ku jira'),
'row':(1,'title items',ITW,'he goes into a window, 2 to 6 cards glide by, each in the middle on its word','Kaararka ayaa hal saf si deggan u socda'),
'list':(1,'title items n','t s icon art no w','he in a window, 2 to 5 lines come on their words; "n":1 = numbered; "no":1 gets a cross','Liis mid mid u soo baxaya'),
'count':(1,'title big small','','he in a window, a very large number or ONE word on the page','Tiro weyn oo tirinaysa'),
'pair':(1,'title items keep',ITW,'he in a window, exactly 2 cards; "keep":1 or 2 = in the end this one stays and grows, the other flies away','Labo shay: mid baa baxaya, kan kalena wuu weynaanayaa'),
'whole':(1,'title items',ITW,'the page is the picture, ONE large item on it (map, chart, img, clip, list), he in a small round window','Bogga oo dhan hal shay ayaa buuxiya'),
'side':(1,'title big small','','he moves to one side in his room, the sentence on the other; "*word*" gets a field of colour','Weedha ayaa dhinaciisa ka soo baxaysa')}}
CARDSW='''an ITEM is a card that looks like a real screen. "t" = its name. "kind" chooses what is on it (without it: what fits the fields):
  goal (reached: a ring closes) · wallet (money) · lesson (learning: a player with him in it) · profile (work, experience) · map (a way; "good":1 = the right one, without it the wrong one, dead end)
  list + "list":["…"] (ticks; "no":1 crosses) · chat + "list":["…","…"] (messages, left, right) · note + "list":["…"] (typed lines) · search + "s":"…" (typed) · chart + "bars":[2,4,9] or [{"t":"2024","v":3}]
  number + "big":"40" · calendar + "days":30,"from":3,"to":12 · art + "art":"name" or "icon":"name" · me (he himself; "n":2 = a photograph)
  "img":"/path/picture.jpg" or "clip":"/path/film.mp4" ("from": second) = what the person sent. ALWAYS better than a drawn card: use every one that fits a sentence
  Do not use goal, wallet, lesson, profile in every film; a card must fit what is said there.'''
# ---- machine 1 in 9:16 with a speaker: his words, a page of light that comes down from above, one camera over that page. Both looks have the same scenes: A on silk in the colour of the film, B on light paper
TALL_NAMES={'A':('Bog midab leh','Bog iftiin ah ayaa kor ka soo degaya, isaguna hoos buu u dhaqaaqayaa','#2f7dd2','#ffffff','#ffffff'),'B':('Bog cad','Bog warqad ah oo cad, tallaabooyin iyo tirooyin','#f1efea','#101a33','#2f67a8')}
ITT='t s kind list no big bars art icon icons me live n v bw img clip from to days good dark w lab tag card who post hue lab'
UND='price tiles ring write num card row pair chat who film mute stay pen zoom'
TALL_={
'talk':(1,UND,ITT,'he alone, his words one by one: at most two lines, one word heavy or in the italic. Under his words stands at most ONE thing (see UNDER HIS WORDS)','Qofka oo hadlaya, ereyadiisu mid mid ayay u soo baxayaan',.9),
'mark':(1,'n over title small '+UND,ITT,'a chapter begins: a number in a diamond, "over" = a small word, "title" = its name (instead of his words)','Tallaabo cusub: tiro iyo magaceeda',1.7),
'behind':(1,'items '+UND,ITT,'cards pass slowly BEHIND his head, 1 to 6 items (the engine fills the row); his words go on under it','Kaararku madaxiisa gadaashiisa ayay maraan',1.9),
'back':(1,'big small '+UND,ITT,'"big" = ONE word of at most 8 letters, very large BEHIND his head, "small" = a little word over it; "w2" = the word on which it comes','Eray weyn oo gadaashiisa ka soo baxaya',1.4),
'half':(1,'title small items list big from pen',ITT,'the page covers the upper half, he goes on speaking under it. ONE of: 1 item (a wide card), 2 items (an arrow from the first to the second, "lab" = the word under each), 3 items (upright cards) · "list":["…"] · "big" a number · "from":"Magac" + 2 or 3 items = one name that branches','Bogga ayaa kor ka soo degaya, isaguna hoostiisa ayuu ka hadlayaa',2.4),
'stack':(1,'big small items',ITT,'the page covers the upper half: a stack of sheets and how many they are','Warqado is dul saaran iyo tiradooda',2.2),
'wall':(0,'title big items',ITT,'the sentence stands in the middle, cards open round it and drift outwards (2 to 6 items, the engine fills the wall)','Kaarar badan ayaa weedha hareeraheeda ka furmaya',2.3),
'deck':(0,'title items',ITT,'2 to 5 things, he pages through them with a click: an upright picture ("card":{…}, without it he himself) and under it a poster with the name "t"','Mid mid ayuu u rogayaa',2.8),
'steps':(0,'title items','t s icons card tag n w','2 to 5 steps on a line, the page moves up from one to the next; under a step 1 to 3 "icons" or one "card"','Tallaabo tallaabo, bogguna kor buu u socdaa',3.0),
'zig':(0,'over title items','t n w','the plan of what comes: 2 to 4 numbers in a zigzag','Qorshaha: tirooyin isku xiran',2.4),
'write':(0,'over title items icon','t icon w','a box in which the wish "title" is typed as it is said, the camera goes close to the line; up to 3 files are dropped in first','Weedha ayaa sanduuqa lagu qorayaa',3.0),
'orbit':(0,'title items icon','t icon art w','he in the middle in a round picture, 2 to 5 things light up round him','Isaga oo dhexda jira, waxyaabuhuna ku wareegsan yihiin',2.6),
'graph':(0,'title big bars items','t w','a line that rises, the camera follows its tip; "bars":[1,2,4,8] = its values (without real ones: only the way it goes)','Xariiq kor u kacaysa',2.4),
'compare':(0,'title items','t lab big icons card img v w','the same thing in two places: first one, then the page moves to the other. "lab" = the words beside it, "big" = its number','Labo meelood ayaa la is barbar dhigayaa',3.0),
'say':(0,'title icon art pen','','only the sentence, 1 to 3 lines (|)','Weedha oo keligeed ah',1.4),
'giant':(0,'over big small nophone','','ONE word as wide as the picture, a small line over it and one under it','Hal eray oo aad u weyn',1.4),
'posts':(0,'title big small items','t s who icon w','many voices: small posts float round one number or sentence. Only words that are said; never invented people','Fariimo badan oo tiro ku wareegsan',2.4),
'self':(1,'title items',ITT,'his picture shrinks to a card, many others stand round it (a crowd he stands out from, or belongs to)','Isaga ayaa kaar noqonaya, kuwo kalena way hareereeyaan',2.6),
'sheet':(0,'title lines items icon','t icon art card w','a white sheet, "lines":["…"] are written; what follows from it hangs under it: up to 3 items','Warqad la qorayo iyo waxa ka dhasha',2.8),
'tick':(0,'title items icon art','t w','a round picture (he, or a sign), a sentence, then 2 to 5 points one by one','Dhibcuhu mid mid ayay u soo baxayaan',2.4),
'lesson':(0,'over title items card icon','t w','a film of his in a player, 1 to 4 points under it','Cashar uu bixinayo iyo waxa laga barto',2.6)}
UNDERT='''UNDER HIS WORDS (one of them, in talk, mark, behind, back; every one takes "w" = the word on which it comes):
  "num":{"t":"$250","w":4} a number that counts up and glows · "ring":{"n":60,"s":"ilbiriqsi"} a round clock, or {"pct":76} a share that fills
  "card":{ITEM,"tag":"CUSUB"} one wide card · "tiles":[{"icon":"clock","w":3},…] 1 to 4 white signs · "row":[ITEM,…] cards he pages through · "pair":[ITEM,ITEM] before and after ("lab" = the words over them)
  "price":{"t":"name","from":"$1,200","to":"$299","b":"button","s":"small line"} a price that falls · "chat":{"who":"name","list":["…","…"]} messages (then no words of his)
  "write":{"t":"Haa","hint":"Faallo ku dar…"} a comment is typed and sent (for the end of the film) · "film":{"t":"title"} a film on a platform · "who":{"t":"name","icon":"user"} a round picture with a name
  "pen":"shalay" = this word gets a red circle (also in half, say) · "mute":1 = no words of his here'''
CARDST='''an ITEM is a card. "t" = its name (| = new line). Without "kind" it is a poster: black, light at its foot, the name, "icons":["target","flag"] = two tiles of glass in its corners, "v":0..5 = its colour
  kind: reel (he himself in another light; "live":1 = moving, "bw":1) · post (somebody wrote it; "who","s") · tile (one sign) · goal · list + "list":["…"] ("no":1 crosses) · chart + "bars":[…] · calendar + "days","from","to"
  note + "list":["…"] · chat + "list" · search + "s" · number + "big" · map ("good":1 or the wrong way) · wallet · profile · lesson
  "img":"/path/picture.jpg" or "clip":"/path/film.mp4" = what the person sent: ALWAYS better than a drawn card. Signs: python3 run.py art WORD (names with icon:, write them without "icon:")'''
def TALL(k): return {q:v[:5] for q,v in TALL_.items()}
def wide_(D): return D['W']>D['H']
def least(D,k):
    if D['machine']==1: return TALL_[k][5] if not D.get('wide') and k in TALL_ else None
    v=SC[D['machine']].get(k); return v[5] if v else None
def look(D,k):
    """the scenes this film may use"""
    if k not in ('A','B'): return None
    if D['machine']==1 and D.get('wide') and not D.get('face'): return {q:(0,)+WIDE['B'][q][1:] for q in('row','list','count','pair','whole','side')}      # only a voice: the page of light is the whole picture
    if D['machine']==1: C=WIDE[k] if D.get('wide') else TALL(k)
    else: C={q:((0,)+v[1:5] if D['machine']==2 and wide_(D) and q in('globe','cards','layers') else v[:5]) for q,v in SC[D['machine']].items()}
    return C if D.get('face') else {q:v for q,v in C.items() if v[0]!=1}
def names(D): return NAMES[D['machine']],(LOOKS[D['machine']] if D['machine']>1 else WIDE_NAMES if D.get('wide') else TALL_NAMES)
def show(m,look='',wide=False):
    if m==1 and wide:
        o=['MACHINE 1  "%s"  in 16:9'%NAMES[1]]
        for k in 'AB':
            if look and look.upper()!=k: continue
            o.append('\nLOOK %s  "%s" (storyboard %d)'%(k,WIDE_NAMES[k][0],'AB'.index(k)+1))
            for q,(p,s,i,d,_) in WIDE[k].items(): o.append('  %-9s%s %s\n%s'%(q,'☺' if p else ' ',d,('            slots: '+s+(('   ·  item: '+i) if i else '')) if s else '            no slots: it follows the voice'))
        return '\n'.join(o+['\n☺ = he is seen in it',CARDSW,'Every scene also takes: "w" (number of the spoken word on which it begins), "note" (a short Somali line for the storyboard), "side":"left"|"right" (where HE stands; leave it out), "board":1 (this scene goes on the storyboard).'])
    T=TALL_ if m==1 else SC[m]; L=TALL_NAMES if m==1 else LOOKS[m]
    o=['MACHINE %d  "%s"  %s'%(m,NAMES[m],'in 9:16' if m==1 else 'in 9:16 and 16:9'),'\nSTORYBOARD 1 ("world":"A")  "%s"   ·   STORYBOARD 2 ("world":"B")  "%s": the same style and the same scenes, other light; the two plans use different scenes'%(L['A'][0],L['B'][0])]+['  %-9s%s %s\n%s   ·  %.1f s or more'%(q,'☺' if p==1 else '○' if p==2 else ' ',d,('            slots: '+s.replace(UND,'+ UNDER HIS WORDS')+(('   ·  item: '+i) if i else '')) if s else '            no slots: it follows the voice',t) for q,(p,s,i,d,_,t) in T.items()]
    o+=['\n☺ = he is in it (not for a film with only a voice)   ○ = he is in it, it also stands without him']+([UNDERT,CARDST] if m==1 else [HELP[m]])
    o.append('Every scene also takes: "w" (number of the spoken word on which it begins), "note" (a short Somali line for the storyboard), "side":"left"|"right" (leave it out), "in" (the way it comes: every scene has its own; leave it out), "board":1 (this scene goes on the storyboard).'); return '\n'.join(o)
