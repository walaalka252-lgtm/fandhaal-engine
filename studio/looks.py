"""The design card: how a film is to look, drawn from the person's own voice, so that two people with the same talk do not get the same film.
run.py card films/my.json --look laydh|kor|goob|claude     two cards, one for each storyboard. The same video always draws the same cards; --again draws the next two.
Every line of a card has been proven in one of the kept films or in the studio. A card says HOW it looks, never WHAT is in it: the idea comes out of the words."""
import hashlib,random,os,subprocess
KIND=dict(laydh='2D',kor='2.5D',goob='3D')
NAME=dict(laydh='Laydh iyo qoraal (light and lettering, drawn)',kor='Shay kor laga eego (things seen from above)',goob='Goob ama dhismo (a place we go into)')
SAID=dict(laydh='laydh',kor='kor',shay='kor',goob='goob',dhismo='goob',claude='claude',claudehadoorto='claude')
# (what, where to see it, 'day' or 'night' if it needs a bright or a dark film)
L={}
L['laydh']=dict(
 ground=[('a still water with a low horizon: what stands on it stands in it a second time','T3 28-46: studio/draw.py glaze, models/2D/sea.py bow.py',''),
  ('one deep even colour with a soft light in it; one single thing hangs there, large, cut out clean','MO 32-39, T3 6-10: models/2D/ticket.py nafta_cards.py',''),
  ('a dark room of which only one slanting piece of light is seen','MO 48-53: models/2D/nafta_window.py','night'),
  ('mist in five or six layers: near ones dark and sharp, far ones pale','MO 54-57: models/2D/nafta_window.py',''),
  ('cut open from the side: a line goes through the picture, above it one world, below it another','T3 41-50: models/2D/ship.py ice.py, studio/cutaway.py',''),
  ('a flat ring, dial or track that lies in the dark and is seen from low at the side','BK 5-7, 22-26: models/2D/forty_light.py','night'),
  ('a wall of upright pictures that runs past, one of them is the one that counts','BK 41-47: models/2D/forty_film.py',''),
  ('land drawn by its height lines, one ridge behind the other, up to a far glow','BK 8-16: models/2D/forty_film.py','night'),
  ('a round body in space, lit from one side, turning','T3 15-20: models/2D/globe.py','night'),
  ('a light ground of one pale colour; the bodies on it are full colour with a light side, a shade side and one long shadow','studio/cutaway.py white_house, studio/people.py','day')],
 light=[('one small warm lamp in a cold picture','T3 53-57','night'),('the thing itself shines and lights what is round it','MO 41-42, BK 48-51','night'),('from behind: a glow at the horizon, the bodies stand dark before it','T3 27-34','night'),('hard light through a window, its bars lie on the floor','MO 48-53',''),('from above, a cone that stands still while things come into it','BK 30-34','night'),('a clear low sun from the left','','day'),('high even daylight, soft shadows straight below','','day')],
 words=[('two or three times in the film ONE word is written by a point of light, in one stroke, beside its picture','MO 7-9, 48-50: hand() in studio/props.py',''),
  ('two or three times ONE number or word stands as tall as a third of the film in the picture itself: a thing passes in front of it, light falls on it','T3 41-44: word() + the thing drawn after it',''),
  ('two sizes together, one upright and one leaning, set like the title page of a book, always in the empty quarter of the picture','T3 28-34, 57',''),
  ('only on things: a ticket, a page, a card, a side of a ship, with print, stamp and pen','T3 6-10, MO 32-39',''),
  ('one word is said by its form: it is mirrored, doubled, cut, sinks, comes apart, exactly as the sentence says','BK 16',''),
  ('short labels on thin lines that show what a part of the picture is','BK 9-14','')],
 him=[('he fills the film; the picture opens out of a round thing and closes over him again','T3',''),('an upright panel with his picture, the drawing goes on at its left and right side','MO 17-27',''),('he is below, the picture stands above him and ends in a soft edge over his head','BK 8-16',''),('his picture is one of the pictures or cards of the drawing','BK 22-26, 41-47',''),('a round window of the thing itself','T3 47-51','')],
 over=[('one line crosses the film and opens it','MO 11, 17'),('a round thing grows until it is the next picture','T3 14'),('we sink or rise past the line of the ground, the next picture lies below or above','T3 44-46, 53-57'),('the light goes down to one point; from this point the next picture is lit','BK 28-30'),('the next thing comes from far behind and the old one goes past us, out of focus','MO 38-40')],
 move=[('it draws itself along its edge, then it fills','MO 9'),('it fills up from below or is emptied','T3 47-50'),('many come together into one, or one goes apart into many','BK 48-52'),('it lights up piece by piece, and goes out piece by piece','BK 5-7'),('it is parted into two that move away from one another','MO 24-27'),('it turns slowly and shows its other side','T3 15-20')])
L['kor']=dict(
 ground=[('leather with a fine grain','WR3D: ground("leather",…)',''),('dark old wood','T2: ground("wood",…)','night'),('light oak in slats, sun on it','DK: studio/shop.py slats()','day'),('rough woven cloth','ground("linen",…)',''),('worn stone','ground("stone",…)',''),('rippled sand in which one can write','C Q: studio/sand.py','' ),('the open sea from high above','T2 31-57: Water()',''),('snow with tracks','ground("snow",…)','day'),('the wet edge of a beach, the wave comes and goes','studio/shore.py','day'),('a large printed sheet: the whole ground is a chart, a plan or a form','T2 17-30: studio/shore.py Chart','')],
 light=[('a lamp from the upper left, the corners go dark','T2, WR3D','night'),('sun through leaves, their shadows breathe over the things','DK: Palms()','day'),('low moon: every small thing throws a shadow longer than itself','C Q','night'),('evening sun, warm and flat, from the right','studio/strand.py',''),('window light with the shadow of its bars','',''),('one candle or lantern that stands on the ground itself and is moved','T2 53-57','night')],
 words=[('written by a pen that we see, ink that is wet for a moment','WR3D 9-16, 26-32, T2 5-8: Ink, held(fountain_pen())',''),('pressed or carved into the ground itself','C Q: carved(), strand.pressed()',''),('stamped, a little crooked, with a light knock','T2 8, WR3D 16: stamp_art()',''),('cast letters of metal that lie on the ground','WR3D 6: letters()',''),('on a brass or enamel plate, a door sign, a tag on a string','DK 3-8, T2 9: DoorSign tag nameplate',''),('printed: a list, a form, a calendar leaf, a label with small lines','T2 5-12, WR3D 4: Print','')],
 him=[('on a phone that lies there','WR3D 8-24, C Q',''),('in a frame of wood or brass','T2 15, 47-51',''),('as the living photograph on a paper, a card or a pass','C Q 36',''),('as a postage stamp or a sticker with a cut edge, alive','Thing + footage',''),('in the round lid of a tin, a mirror, a watch','Thing + footage','')],
 over=[('the camera slides to the next thing on the same ground, quick in the middle and very soft at both ends (1.0 to 1.4 s)','DK 8, WR3D 7'),('the camera goes down into the thing until it is the ground','T2 30-31'),('something is laid over the picture and becomes the next one','T2 27'),('the camera rises and one sees how much more lies there','WR3D 41-46'),('wind, water or a hand clears the ground for the next thing','C Q 19, 38')],
 move=[('it is written, line after line, and then ticked or crossed out','WR3D 9-16, 48-52'),('it is opened: a lid, a seal, a fold, a cover','studio/more.py'),('it is sorted: what was mixed lies apart','C Q 19-28'),('it finds its way: a ball, a thread, a pen line, a boat','DK 9-10, T2 17-20'),('it grows or fills in front of us','DK 16-17'),('it is torn off, taken away, blown away, and what lay under it is seen','WR3D 5, C Q 38')])
L['goob']=dict(
 ground=[('one house front, seen straight, with life behind the windows','T1 14: models/titanic_full.py ministry',''),('the side of something huge that fills the film','T1 2-9, 28-30, 56',''),('a machine or cupboard with many small parts on a wall','DK3D: models/dukaan_full.py',''),('a shelf or table at the height of the eye, the things on it large like buildings','D vio 3-30: models/weelka.py',''),('a bright stage of waves and steps in one colour','MOR: models/morla.py','day'),('the open water, its line crosses the film','T1 34-46, D vio 35-41',''),('a room at night with one desk or one window','T1 15-20','night'),('a street, a quay or a market with people of the story','T1 5-8, 21-25',''),('a small model of the place, one could lift it with two hands','DK3D 6-10',''),('open country: hills, a road, a tree, wide sky','studio/sets.py land palm','')],
 light=[('night, and only lamps that belong to the place','T1 2-20','night'),('blue hour: cold sky, warm windows','T1 28-30','night'),('clear morning sun, long shadows','T1 21-25','day'),('a photographer\'s soft light, bright and clean','MOR, DK3D','day'),('one spot from above, the rest nearly black','D vio 9-13','night'),('two coloured lamps, one warm and one cold, from the sides','D vio 3-30','night'),('under water: light in rays from above','D vio 36-39','night')],
 matter=[('painted wood, oak, brass','DK3D',''),('glazed porcelain with a painted pattern and gold','D vio: studio/clay.py',''),('riveted painted steel, brass rings','T1',''),('brick, stone, plaster','T1 12-14',''),('smooth sweet paint like a new toy','MOR','day'),('dark polished wood, cloth, glass','T1 15-20, 35-40',''),('white plaster and blue shade','studio/skins.py plaster','day')],
 words=[('on gates, hanging signs and house fronts','T1 21-25, DK3D',''),('on the thing that a person carries: a case, a box, a sack','T1 5-8',''),('on counters, gauges and clocks that run','DK3D 3-18',''),('as bodies that stand or fall in the place, once or twice','MOR 4',''),('on a card or plate as high as the film','MOR 5-16',''),('as lit windows or lamps that form a number or a word','T1 4','night')],
 him=[('in a round window of the thing','T1 11, 47-57',''),('in a window of the house','T1 12-14',''),('behind the thing, on his own wall','DK3D 2-5, 16-20',''),('in a frame or on a plate that stands among the things','D vio 2-8, 24-30, 41',''),('the thing stands beside him on his own table','D vio 14-20, 31-34','')],
 over=[('the camera goes on in the same place, to the right, below, behind it','DK3D 6-10'),('the camera goes through an opening: a window, a door, a ring','T1 10-12'),('a round shape opens the next place','MOR 2, 33'),('a thing falls or sinks and the camera goes with it','D vio 9-13, 35-39'),('the thing turns and shows another front','DK3D 17-19')],
 move=[('a machine runs, all its parts one after the other','DK3D 16-18'),('lamps go on or off, window by window','T1 4, 53'),('it breaks, and it is joined again','D vio 9-22'),('a lift, a crane, a stair or a rope brings it up or down','DK3D 6-9, T1 54'),('it opens: a shutter, a door, a lid','DK3D 18-20'),('a crowd comes, waits, waves, goes','T1 24-25'),('water or light climbs in it','T1 47-50')])
# what goes together: for each ground (in the order above) the numbers of the lines that stand well on it. Nothing is thrown together blindly
FIT=dict(
 laydh=['light 0125 words 0124 him 014 over 0123 move 02345','light 01456 words 01235 him 0123 over 01234 move 012345','light 034 words 024 him 01 over 013 move 0234','light 01256 words 012 him 012 over 0134 move 234','light 01256 words 1245 him 04 over 02 move 1234','light 014 words 125 him 023 over 134 move 1235','light 0146 words 123 him 31 over 04 move 235','light 12 words 125 him 02 over 023 move 023','light 012 words 25 him 02 over 134 move 0345','light 56 words 1234 him 0123 over 0124 move 012345'],
 kor=['light 0345 words 02345 him 01234 over 0123 move 012345','light 045 words 02345 him 01234 over 0123 move 012345','light 134 words 0245 him 01234 over 0123 move 012345','light 0134 words 02345 him 01234 over 0123 move 012345','light 2345 words 1345 him 0124 over 0134 move 01235','light 123 words 1 him 024 over 0134 move 0235','light 023 words 345 him 14 over 0134 move 2345','light 13 words 14 him 024 over 0134 move 0135','light 13 words 14 him 024 over 0134 move 01235','light 0345 words 025 him 0123 over 0123 move 0123'],
 goob=['light 0125 matter 036 words 05 him 14 over 0124 move 145','light 0124 matter 023 words 015 him 01 over 013 move 1356','light 2345 matter 024 words 234 him 024 over 0124 move 0346','light 0345 matter 0156 words 34 him 34 over 0234 move 1246','light 23 matter 146 words 234 him 034 over 0234 move 0234','light 0126 matter 012 words 15 him 03 over 0123 move 1356','light 045 matter 35 words 124 him 123 over 013 move 0146','light 012 matter 036 words 015 him 14 over 013 move 1345','light 1345 matter 046 words 024 him 234 over 0124 move 0134','light 012 matter 036 words 013 him 34 over 0123 move 1356'])
def fit(f,i): q=FIT[f][i].split(); return {k:[int(c) for c in v] for k,v in zip(q[::2],q[1::2])}
FONT=[('hanken-grotesk-700','instrument-serif-400i','gold','a clean voice, one leaning word in warm light'),('onest-700','onest-700','line','a stroke is drawn under the word'),('montserrat-700-normal','playfair-display-500i','gold','broad and calm, one book letter'),('sofia-sans-condensed-900','sofia-sans-condensed-900','box','narrow and strong, the word in a filled box'),('young-serif-400','young-serif-400','line','an old printed letter, underlined'),('urbanist-800','urbanist-800','loud','round and loud, single large words'),('bricolage-grotesque-700-normal','fraunces-400i','gold','lively, with a soft book letter'),('syne-700-normal','syne-700-normal','box','wide, the word in a box'),('manrope-700-normal','newsreader-400i','gold','quiet, for a serious talk'),('familjen-grotesk-700','familjen-grotesk-700','plain','quite plain, only brighter')]
DOOR=['a thing that people of this talk have really held in their hands','something in it that can be counted, measured or used up','a way that somebody goes, with a beginning and an end','how something is made, repaired or prepared, step by step','one day or one night from its beginning to its end','what lies under, behind or inside of what everybody sees','two that belong together and are kept apart (or the other way round)','a game, a rule or an old custom that everybody here knows','something that arrives, is waited for or is sent','what the speaker has round him in his own room']
WORN='a house cut open with floors | a tree with roots | stairs or steps up to a goal | a mountain top | a vault, a safe, a treasure chest | a key and a lock | a door with light behind it | a light bulb | scales | chess, domino, puzzle | a brain, cogs in a head | a maze | an ice mountain | a road that forks | an hour glass | a mask | a mirror with another face | a chain that breaks'
def voice_print(D):
    """a number that belongs to this recording: its sound, its words, its seconds, its colours"""
    h=hashlib.sha256(repr(D['words']).encode()+repr([(round(q['h'],1),round(q['L'],3)) for q in D['look'].get('fam',[])]).encode()); v=D.get('video') or ''
    if os.path.exists(v):
        from vpf.media import FFMPEG
        h.update(subprocess.run([FFMPEG,'-v','error','-i',v,'-t','20','-ac','1','-ar','8000','-f','u8','-'],stdout=subprocess.PIPE).stdout)
    return h.hexdigest()
def cards(seed,look,bright=False,again=0,faceless=False):
    """two cards that share no line"""
    r=random.Random('%s/%d'%(seed,again)); fam=look.split('+') if '+' in look else [look,look] if look!='claude' else r.sample(list(KIND),2); used=set(); o=[]; no='night' if bright else 'day'
    fo=r.sample(FONT,2); do=r.sample(DOOR,2)
    for n in (0,1):
        c=dict(look=fam[n],kind=KIND[fam[n]])
        f=fam[n]; ok=lambda x:len(x)<3 or x[2]!=no; free=lambda ax,x:(f,ax,x[0]) not in used
        gs=[i for i,x in enumerate(L[f]['ground']) if ok(x) and free('ground',x) and any(ok(L[f]['light'][j]) and free('light',L[f]['light'][j]) for j in fit(f,i)['light'])]; g=r.choice(gs); F_=fit(f,g); dark=True
        for ax,L_ in L[f].items():
            if ax=='him' and faceless: continue
            q=[L_[g]] if ax=='ground' else [L_[j] for j in F_[ax] if ok(L_[j])]
            if f=='goob' and not dark: q=[x for x in q if 'lamps' not in x[0]] or q
            x=r.choice([x for x in q if free(ax,x)] or q); used.add((f,ax,x[0])); c[ax]=x[:2]
            if ax=='light': dark=len(x)<3 or x[2]!='day'
        c['font'],c['door']=fo[n],do[n]; o.append(c)
    return o
HEAD=dict(ground='GROUND ',light='LIGHT  ',matter='MATTER ',words='WORDS  ',him='SPEAKER',over='WAYS   ',move='EVENTS ')
def show(C):
    for i,c in enumerate(C):
        print('\nCARD %d = storyboard %d: %s, kind %s. LOOK at refs/look-%s.jpg'%(i+1,i+1,NAME[c['look']],c['kind'],c['look']))
        for k,h in HEAD.items():
            if k in c: print('  %s  %s%s'%(h,c[k][0],'   (see '+c[k][1]+')' if c[k][1] else ''))
        print("  LETTERS  font=('%s','%s'), style='%s': %s"%c['font']); print('  IDEA     come to it by this door: '+c['door'])
    print("""
A card is the look, the words give the idea. Keep all lines of a card but one: ONE line you may change when the talk really speaks against it (write the reason into NOTES.md).
Ground and light must serve the idea; if no idea stands on this ground after three honest tries, change the ground, that was your one line.
WORN OUT, somebody else has it already: """+WORN+""".
The first idea that comes is the one that everybody gets. Write down five, cross out the first two, and those above.""")
