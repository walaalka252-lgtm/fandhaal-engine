"""What every machine can do: its two looks, their scenes, the slots of each scene. The page (web/) draws them; run.py menu prints them; check compares a plan with them."""
COMMON='do w at in again note board own side'.split()
# name of the machine, then the two looks: (name, line for the storyboard, paper, ink, accent)
MACHINES={
1:('Mashiin 1 · Kaarar',{'A':('Kaararka gadaasha','Qofka dhexda, kaararku gadaashiisa ayay maraan','#f3ead9','#2a1a0c','#b5661c'),'B':('Darbiga kaararka','Wax walba waxay ku dhacaan kaarar iyo bog cad','#e6eef8','#0c2a5c','#1f66cf')}),
2:('Mashiin 2 · Far Weyn',{'A':('Erayga weyn','Eray aad u weyn oo qofka gadaashiisa ku jira','#15100a','#f5ead9','#dcab63'),'B':('Xariiqyo iyo daaqado','Qoraalku waa qaab-dhismeedka shaashadda','#1c0608','#ffffff','#f0323a')}),
3:('Mashiin 3 · Masrax',{'A':('Masraxa mugdiga','Erayo iyo kaarar qofka ku wareegaya','#1a0507','#ffffff','#f0323a'),'B':('Istuudiyo cad','Sawir la gooyay, hal qof oo dhowr jeer muuqda','#ecebe8','#1a1414','#c8141d')}),
4:('Mashiin 4 · Khariidad',{'A':('Waraaqo la gooyay','Khariidad, koollo iyo calaamadee jaale ah','#e9dcc0','#22160c','#a32018'),'B':('Khariidad 3D oo ifaysa','Habeen, dalal kor u soo kaca iyo khadad iftiin ah','#071c28','#ffffff','#36f0c0')}),
5:('Mashiin 5 · Adduun 3D',{'A':('Adduun 3D ah','Kaamiradu dhacdada dhexdeeda ayay duushaa','#2a1a10','#ffffff','#ffb347'),'B':('Miiska baaritaanka','Isla qisada, miis, khariidad iyo waxyaabo yaryar','#1a100a','#ffffff','#ffcf7d')})}
CARDS='''a CARD is one item. Its kind follows from what it holds:
  {"t":"Oktoobar","days":31,"from":22,"to":30} a month, those days light up · {"t":"Qorshe","list":["","",""],"done":1} a list · {"t":"maalmood","big":"40"} a number
  {"t":"Koboc","bars":[3,5,9]} bars · {"t":"Guul","art":"trophy"} a drawing · {"t":"Yool","icon":"target"} a thin drawing · {"me":1} a photograph of the speaker · {"t":"...","s":"..."} text'''
PLACES='''a PLACE is one item: {"t":"Muqdisho"}. "t" is what stands on the map; the engine knows countries and large towns by their Somali and English names.
  Is the name on the map another one, or is the place not known: {"t":"Dekedda","place":"Berbera"} or {"t":"Tuulada","at":[45.3,2.0]} ([longitude, latitude]). "s" = a small second line'''
THINGS='''a THING is a name: ship boat car truck plane house tower tree person phone coins cash clock book laptop box oil are built in 3D; every other name of a drawing
  (python3 run.py art WORD) becomes a solid thing of it. "land" (where it stands): sea desert city green village snow night'''
# scene: (needs the speaker, slots, fields of an item or '', what it does, the line under its picture on the storyboard)
S={
'1A':{
'talk':(1,'','','the speaker, his words as lettering: small, the word that counts large, the rest in the italic','Qofka oo hadlaya, ereyga muhiimka ah ayaa weynaada'),
'behind':(1,'items','t s days from to month list done big bars art icon me kind w n bw zoom','2 to 7 cards pass slowly BEHIND his head, one for each thing he names','Kaararka ayaa gadaashiisa si tartiib ah u socda'),
'panel':(0,'title big small kind n on left pct bars art icon cap','t v w','a panel of light with one measure, he stays beside it. One of: "n":365,"on":40 dots ("left":1 = the last ones) · "pct":89 a ring · "bars":[{"t":"2024","v":3},…] · "art":"…". "big" counts up','Dhibcuhu mid mid ayay u shidmaan'),
'list':(0,'title sub items count','t s r done no art icon w','a cream page, up to 5 cards; "done":1 is ticked, "no":1 gets a cross, neither stays open, "r" = small word at the right. "count":"…" = how many are ticked, with this line','Kaar kasta wuxuu la soo baxaa eraygiisa'),
'path':(0,'title items here','t s y here w','a road that falls and rises, 3 to 6 stops; "y":0..1 = how high, "here":1 = the stop that counts','Jidku wuu dhacayaa, kaddibna wuu kacayaa'),
'say':(0,'title art icon size','','one sentence alone on the page, a drawing beside it','Hal weedh oo keligeed bogga taagan'),
'versus':(0,'title items','t s art icon w','exactly 2 things: the first is struck out, the second stays','Labo shay ayaa la is barbar dhigayaa'),
'around':(1,'title items','t art icon w','he, cut out on a warm light, up to 5 things come up around him','Waxyaabaha uu sheegayo ayaa hareerihiisa ka soo baxaya')},
'1B':{
'talk':(1,'','','the speaker, his words as lettering','Qofka oo hadlaya, ereyadiisuna way soo baxayaan'),
'glass':(1,'title sub big small bars','t v w','a card of glass rises before his chest and counts; "bars": 2 parts of one whole','Kaarka ayaa hoos ka soo kaca, tiraduna way tirisaa'),
'wall':(0,'title items','t s days from to list done big bars art icon me kind w n bw','the camera glides along a leaning wall of cards (2 to 5 items are enough, the engine fills it), the sentence stands in the middle','Kaamiradu waxay ka dhex baxdaa darbi kaarar ah'),
'strike':(0,'title big small no pen','','a white page: "big" = ONE word, struck out in red. "no":false = underlined instead','Eray weyn oo khad la dul mariyo'),
'steps':(0,'title items','t s art icon n w','2 to 5 steps on a line, one after the other','Tallaabooyinku mid mid ayay u shidmaan'),
'light':(0,'title big small art icon','','the whole picture is light: one word or number, one thing','Hal eray oo iftiin dhexdiisa taagan'),
'quote':(0,'who sub title me art icon','','what somebody says or writes: a message card','Fariin ayaa soo dhacaysa')},
'2A':{
'talk':(1,'','','the speaker, words in three letters: script, heavy, coloured','Qofka oo hadlaya, saddex far oo isku jira'),
'behind':(1,'title big small','','"big" = ONE word of at most 9 letters, very large BEHIND his head','Erayga ayaa gadaashiisa ka soo ifaya'),
'crop':(1,'title','','close, black and white, a thin line, stacked letters beside him ("title" with | for new lines; without it the voice is followed)','Weji dhow oo madow iyo caddaan ah'),
'outline':(1,'title big small','','the outline of a number or a word is drawn in the dark behind him','Tirada khadkeedu si tartiib ah ayuu u sawirmaa'),
'chest':(1,'title big small','','a number lands on his chest','Tiradu waxay ku soo degtaa laabta hore'),
'type':(0,'title','','only letters in the dark, 3 to 5 lines (|), every line as wide as the picture. Marks: _script ~outline~ *coloured*','Qoraal keliya, saf walba shaashadda oo dhan'),
'between':(1,'items','t s art icon n k w','he stands between exactly 2 things, left and right','Isagu laba shay ayuu u dhexeeyaa')},
'2B':{
'talk':(1,'','','the speaker, white and coloured letters','Qofka oo hadlaya, far cad iyo far midab leh'),
'panes':(1,'title small','','panes of coloured light open around him, the letters (2 to 4 lines, |) stand in them','Daaqado iftiin ah ayaa furmaya'),
'stretch':(0,'title lead items big small','t w','a word is pulled apart until its line spans the picture; "items": 1 to 3 words, "lead" and "small" = the little words before and after','Erayga ayaa laba u kala fidaya'),
'halo':(1,'title big','','a ring of light closes behind his head, "big" = a word of at most 7 letters stands upright beside him','Giraan iftiin ah iyo qoraal taagan'),
'bone':(1,'title big small','','the picture turns into a bone page: newspaper dots, a coloured band, black letters','Shaashaddu caddaan ayay isu beddeshaa'),
'grid':(1,'items','t s art icon w','a window of six panes: parts of his face and 2 or 3 words','Lix daaqadood: wejigiisa iyo ereyadiisa')},
'3A':{
'talk':(1,'','','the speaker on a dark stage','Qofka oo masraxa taagan'),
'stage':(1,'title big small','','"big" = ONE word of at most 9 letters as high as the stage comes up behind him','Erayga weyn ayaa gadaashiisa ka soo kaca'),
'ring':(1,'title items small','t s days from to list done big bars art icon me kind w n bw','3 to 6 cards travel around him: in front, and away behind his back; the title on an arc','Sawirro hortiisa ku wareegaya'),
'crowd':(0,'title big small stay','','a field of colour with shadows of people: they leave one by one, one stays white ("stay":1 = nobody leaves)','Hooska dadka, mid keliya ayaa cad'),
'fan':(0,'title big small items','t art icon n w','a hand of cards opens and one is drawn: his photograph, or an item; 2 to 4 items: card after card, each on its word','Turubka ayaa furmaya, mid baa soo baxa'),
'orbit':(1,'title big','','a ring of words turns around his head','Qoraal madaxiisa ku wareegaya'),
'beat':(1,'items','','hard cuts: every phrase its own page, coloured, black, white, his face between them. For one fast passage only','Weedh kasta bog u gaar ah')},
'3B':{
'talk':(1,'','','the speaker cut out in a white studio','Qofka oo istuudiyo cad taagan'),
'clones':(1,'title big small','','three of him before one giant word (at most 9 letters)','Saddex nuqul oo isla qofka ah'),
'face':(1,'title small','','his face large at the side, the sentence runs along it','Qoraalku wejiga ayuu raacayaa'),
'grow':(1,'title items','t s w','he grows from stage to stage: 2 or 3 items','Heer ilaa heer ayuu ku weynaanayaa'),
'eyes':(1,'title big small','','three strips of torn paper with looking eyes','Indho warqad laga jeexay'),
'poster':(1,'title big small','','a poster of one colour: he in newspaper dots, "big" = ONE word in white','Bog hal midab ah: isaga iyo hal eray'),
'thing':(0,'title big small art icon','','one thing on white, a disc of colour behind it','Hal shay oo caddaan ku taagan')},
'4A':{
'talk':(1,'items','t art icon w','the speaker; what he says is stuck on in strips of paper; "items" = up to 3 drawings, stuck on when he names them','Warqado jeexan ayaa qofka hoostiisa ku dhegaya'),
'map':(0,'title items small art me','t s place at country w','a map is taped on the table, the country (1 to 3 places) is laid on it; "art" = a drawing that is stuck on','Khariidadda ayaa miiska lagu dhejinayaa'),
'route':(0,'title items by stamp small','t s place at country w','a dotted way across the map, 2 to 5 places; "by" = ship boat plane car truck train camel horse walk; "stamp":"qarnigii|15aad"','Safarka ayaa khariidadda lagu dul sawirayaa'),
'pile':(0,'title big small items art','t v art icon w','things pile up, higher and higher: 1 to 4 items, "v" = how many','Waxyaabuhu mid mid ayay isu dul fuulayaan'),
'collage':(1,'title small art icon artw','','he, cut out of the newspaper, with a large thing and a red pen','Isaga oo wargeys laga gooyay iyo shay weyn'),
'page':(0,'title sub big art','','a page of a newspaper: "title" = the headline, "big" = the sentence the camera goes to, the yellow marker runs over it','Calaamadda jaallaha ah ayaa weedha dul maraysa'),
'dates':(0,'title items','t s art icon w','a string with dated tags, 2 to 6 items ("t":"1450")','Taariikhuhu xadhig ayay ka laalaadaan')},
'4B':{
'talk':(1,'','','the speaker in the night colours','Qofka oo hadlaya, midabbo habeen'),
'rise':(1,'title items art icon name','t s place at country art w','under the speaker a country (or a thing) rises out of the dark and turns slowly: 1 item','Dalka ayaa hoos ka soo kaca'),
'fly':(0,'title small items star','t s place at country w','the camera flies over the night map, 2 to 6 places, bows of light join them; "star":1 = all from the first place','Khad iftiin ah ayaa badda ka gudba'),
'bars':(0,'title big small items','t s v n w','blocks of light rise to what they are worth: 2 to 5 items, "v" = value, "n" = what stands on it','Tiirarku si tartiib ah ayay u kacaan'),
'globe':(0,'title items small','t s place at country w','the earth out of points of light turns to 1 to 3 places','Dunida ayaa goobta u wareegaysa'),
'holo':(0,'title items art icon big','t s art icon w','1 to 3 things of light over a disc','Waxyaabuhu iftiin ayay ka samaysan yihiin')},
'5A':{
'talk':(1,'','','the speaker','Qofka oo hadlaya'),
'screen':(1,'items','t thing art icon w','he on a large screen in a hall, up to 4 things come up before it','Isaga oo shaashad weyn ku jira, waxyaabuhuna hortiisa ka soo baxaan'),
'globe':(0,'title items small','t s place at country w','from space down to the place, 1 to 4 places one after the other','Hawada sare ilaa goobta'),
'place':(0,'title small thing n land items','t thing art w','the camera comes down out of the air to a THING in its LAND; "n" = how many of them','Kaamiradu cirka ayay ka soo degaysaa'),
'measure':(0,'title big unit small thing art land','','straight from above: how long it is, "big":"400","unit":"mitir"','Kor toos ah, cabbirkuna wuu sawirmaa'),
'queue':(0,'title big small thing art land walk','','many of one THING, the camera passes over them; "walk":1 = people walk','Kaamiradu safka ayay dul martaa'),
'days':(0,'title big small thing art items land','t s w','a THING stays where it is while the days pass: up to 12 items {"t":"23"}','Maalmuhu mid mid ayay u shidmaan'),
'object':(0,'title big small thing art icon items','t s w','one THING in a hall, the camera goes round it, up to 3 notes point at it','Kaamiradu shayga ayay ku wareegaysaa'),
'climb':(0,'title big small items land','t w','somebody climbs 3 to 5 steps to the flag','Tallaabo tallaabo ayuu u fuulayaa')},
'5B':{
'talk':(1,'','','the speaker, warm and dark','Qofka oo hadlaya, iftiin diirran'),
'desk':(0,'title items','kind t s me art icon place map w','2 to 6 papers are laid under the lamp, pins and a red string join them, the camera goes from one to the next. "kind": photo (with "me":1) print (with "art") note sticky doc; "map":1 with "place" = the map below shows this place','Nal ayaa miiska ku shidma, waraaquhuna way isku xirmayaan'),
'thing':(0,'title thing art icon place big small ruler unitstep','','a small model of the THING on the map, a ruler beside it, very near; "big","small" = a note','Kaamiradu shayga yar ayay u dhowaataa'),
'calendar':(0,'month year days start from to hot key title','','a sheet of the calendar: days "from" to "to" are crossed out, "hot" is circled; "start" = empty places before the 1st (0 to 6), "key" = the word on which it begins','Maalmaha ayaa qalin cas lagu calaamadinayaa'),
'row':(0,'title big small thing art place','','small models in a row over the map, the camera goes along them','Shaxanka yaryar ayaa safka galaya'),
'file':(0,'title small big art','','the case file opens, the sentence "big" (without it: what is said) is marked','Faylka ayaa furmaya, weedhana waa la calaamadinayaa')}}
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
def look(D,k): return (WIDE if D.get('wide') else {q:S.get('%d%s'%(D['machine'],q)) for q in 'AB'}).get(k)
def names(D): return (MACHINES[1][0],WIDE_NAMES) if D.get('wide') else MACHINES[D['machine']]
def show(m,look='',wide=False):
    n,L=MACHINES[m]; o=['MACHINE %d  "%s"%s'%(m,n,'  in 16:9' if wide else '')]; L=WIDE_NAMES if wide else L; Q=(lambda k:WIDE[k]) if wide else (lambda k:S['%d%s'%(m,k)])
    for k in 'AB':
        if look and look.upper()!=k: continue
        o.append('\nLOOK %s  "%s" (storyboard %d)'%(k,L[k][0],'AB'.index(k)+1))
        for q,(p,s,i,d,_) in Q(k).items(): o.append('  %-9s%s %s\n%s'%(q,'☺' if p else ' ',d,('            slots: '+s+(('   ·  item: '+i) if i else '')) if s else '            no slots: it follows the voice'))
    t=' '.join(x[2] for k in 'AB' for x in Q(k).values()); o.append('\n☺ = needs a person in the footage (not for a film with only a voice)')
    if wide: o.append(CARDSW)
    elif 'days' in t and m in(1,3): o.append(CARDS)
    if 'place' in t: o.append(PLACES)
    if m==5: o.append(THINGS)
    o.append('Every scene also takes: "w" (number of the spoken word on which it begins), "note" (a short Somali line for the storyboard), '+('"side":"left"|"right" (where HE stands; leave it out)' if wide else '"in" (the way it comes: cut blur fade rise fall push pull lift into iris slit; leave it out: every scene has its own)')+', "board":1 (this scene goes on the storyboard).'); return '\n'.join(o)
