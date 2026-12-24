"""The brief of a film: its sentences, the questions, and a push away from habits that no other film gets. python3 run.py brief films/my.json
Each line: name | what it can say | with what"""
import os,json,random,hashlib
THREAD='''one long thread|it is spun, runs, knots, sews two things together, is cut, comes undone|drawn: spline with a soft shadow, one colour
woven mat (dermo, alindi)|bands cross each other; a pattern grows with every word, one band is missing, the hole is closed|drawn: strips over and under, colours of the footage
shadows on a wall|a hand, a lamp, simple things; their shadow is something else, larger, true|drawn blur or space: S.spot + S.cut
seeds and roots|what lies under the ground, what comes up, what was never watered|drawn section through the earth
a map of lines and stations|roads, changes, wrong direction, the stop where one gets off|drawn: thick lines, round stations, one that moves
a wave of the voice|his own voice is the line: it becomes hills, sea, a road, a heartbeat, silence|drawn from the sound of the footage
stars that are joined|scattered points, lines between them, figures, one falls|drawn: Sheet.lt, thin lines
small tiles that turn|a wall of squares; they flip and become numbers, faces, a town, darkness|drawn or space: many boxes, move=
henna|a fine pattern grows over a hand, a door, the whole picture; it stops where he stops|drawn: spirals, leaves, dots in writing order
glass and lead|coloured panes light up one after another; one is broken; the sun moves over the floor|drawn: shapes with thick dark lines, light through them
chalk on a dark wall|drawn quickly, wiped away, a trace stays, drawn again better|drawn: rough lines, dust
a cut-open house|rooms above each other; in every room something else happens at the same time|space or drawn: a doll's house, lamps
dominoes|one falls and everything after it; one that stands firm|space: Sdomino
scales|what is put on the left, what is put on the right, when does it tip|space: Sscales or drawn
a big clockwork|cogs that find each other, one that is missing, sand between the teeth|space: Sgear
wind|flags, cloth, dust, a door; what flies away, what holds|space: sheet_, Sflags or drawn
kites|on strings: hold, let go, a torn string, high above|drawn
a flock of birds|they are letters, a heart, an arrow, a storm; one flies the other way|drawn: many small wings
fire and embers|a spark, what it eats, what it warms, ash, one last ember|drawn: ember(), sparks; never over a face
ice that melts|something is locked in; it gets warm; drops, a stream|drawn or space: glass
sand|dunes, a glass that runs, footprints that the wind takes, something is uncovered|sand.py or drawn
a river from the spring to the sea|narrow, stones, a dam, wide, two rivers meet|drawn from the side
ladders and steps|one is missing, someone holds the ladder, the top was not the top|space or drawn
doors in a row|open, locked, painted on the wall, the right one is small|space: Sdoor
keys|a bunch, the wrong ones, one that is cut to fit|space: Skey, Slock
a net|holds, tears, catches the wrong thing, is mended|drawn
magnets|filings that stand up, turn, form lines; two that push each other away|drawn: many short lines
soap bubbles|in each a wish; they rise, touch, burst, one stays|drawn: rims of colour
clay|a lump, hands, a form, it collapses, again, it is burnt and holds|space: lathe that grows
puppets on strings|who pulls, a cut string, it stands alone|space or drawn
masks|a face that is held before a face; it cracks, it is put down|drawn, no real person
mirrors|what one shows and what one is; a broken one shows many|drawn or space
a tree in four seasons|leaves, storm, bare, buds; rings in the wood count the years|drawn
bread|flour, waiting, fire, sharing|space or drawn
the market|weights, piles, prices, noise, empty stall, first customer|space: Sstall, Ssack, Sscales
caravan|a line of camels at the rim of the picture, wells, distance, stars|drawn silhouettes
football|space, passes as lines, a wall of players, the goal|drawn from the side or from the seat
a radio|knob, noise, stations, one clear voice|space or drawn
an old photograph album without paper|frames on strings that turn round and are alive|space: Sframe
signs at a crossing|arrows that contradict each other, one is turned right|space: Ssign
traffic|lights, a jam, one lane free|drawn from far
a bridge that is built|from both sides, a gap, the last plank|space or drawn
bricks|one on the other, a wall between two, a window is broken into it|space: box, move=
a telescope and a magnifying glass|far becomes near, small becomes large|drawn: round pictures
bees|cells that fill one by one; one empty|drawn: hexagons
a lighthouse|dark, one beam, ships that see it|drawn or space
islands|alone, a boat between them, the water falls and they were one land|drawn or space
clouds and weather|signs of the coming, thunder, the hole through which the sun falls|drawn
a neon sign|written with one tube, one letter is dead, it is repaired|drawn: Sheet.lt, script
a train|carriages, a window with land, it leaves without him, the next one|space or drawn
running lanes|starts at different places, hurdles, somebody stops to help|drawn from the side
heartbeat|a line, a pause, two hearts in one rhythm|drawn
fingerprint|lines that become a labyrinth, a map, a tree|drawn: rings of noise
cables and plugs|connected, tangled, one that leads nowhere|drawn or space
water in glasses|full, empty, poured from one to the other, overflows|space: glass, or drawn
a garden|weeds, a fence, water, fruit|drawn or space
the moon|phases, tide, a thin edge of light|drawn
a stage|curtain, a lamp that seeks, the empty chair|space: drape, S.spot
toys|a wooden town; what is small there is large in life|space: Speg, Shouse
a jigsaw|one part is missing, it was in his hand|drawn or space
fog|what is guessed, what comes nearer, what was only a tree|space: S.fog, or drawn
colours that mix|two run into each other and become a third, one stays pure|drawn: ink
rope|pulled from two sides, frays, is plaited from three thin ones|drawn or space
a well|deep, a bucket, a rope that is too short, it is tied to another|space or drawn'''
WAY='''drawn light|Drawn(F,paint): flat, luminous, exact. For thoughts, feelings, advice, numbers
drawn light|Drawn(F,paint): flat, luminous, exact. For thoughts, feelings, advice, numbers
real space|World: only if the story has bodies, places, machines, journeys. One counted wall or front, not a wide empty place
both|drawn pictures, and one moment in real space that is the high point'''
FORM='''the thread grows|every sentence adds to it; at the end one sees what it has become
the same twice|first it fails, later the same things work
from very near to very far|each picture is a part of the next one
two sides|the picture is parted: left/right, above/below, before/after
it comes to him|he stays in the picture; the thread enters his room, his lamps, his wall
a journey|the thread leads from place to place; no cut, only the way
one picture that changes|it is never left; what it means changes four times'''
CAMERA='''stands still|the camera does not move; the world does. 3-5 set-ups
walks forward|slowly through layers, doors, trees, people: Trip with one long leg
goes along|sideways past a wall, a shelf, a street, like a long picture
rises|from the ground up over the roofs: lift, crane
sinks|from the sky down to the smallest thing
circles|around one thing: Trip leg with dict(arc=(x,y,z))
looks around|stands in the middle and turns: Eye.to moves, Eye.at stays
very near|macro: small things large, blur=.08, hardly any way
pulls away|always backwards: each moment shows more
near and far|the camera rests, the focus wanders: Eye(focus=…)
flies through|openings: windows, rings, arches, pages
hand held|at eye height, breathing: S.sway=(.03,.7)'''
HIM='''inside the thing of the film|a bulb, a drop, a cog wheel, a leaf, a letter: he speaks in it
behind it|the thing rises before him, he stands behind it like behind a counter
in its mirror|water, a pane, a polished thing shows him
in a window|of a ship, a house, a train, among other windows that show other things
beside it|the thread comes into his own room, above his head, around him; the footage stays
below or above it|the picture is parted by a line of the thread (waterline, horizon, shelf)
at its end|the thread leads to him: the last lamp, the last door, the other shore
made of it|for one moment he consists of its lines, points or tiles, then he is himself'''
LIGHT='''low sun|long shadows, gold and blue
noon|hard small shadows, white walls, colour
one lamp in the dark|a cone, dust in it, everything else is guessed
moon|cold, wet, one warm window
sunrise|it begins blue and ends warm: S.sun with dim=f(t)
lamps that go on|dark first; each word switches on one lamp
candle|small, near, it trembles
projector|the beam itself is the light
neon|two colours of cable light on wet ground
through leaves|S.spot(img=leafshade())
from behind|silhouettes, glowing edges, paper and cloth light up
storm|grey, then one flash
window bars|S.spot(img=bars()) that wander over the floor
sea light|soft, wide, mist, S.fog'''
MATTER='wood and paint|clay and cloth|brass and glass|cut paper|velvet and gold|concrete and neon|marble and shadow|ice and wool|rust and rope|threads of light|plaster and leaves|tin toys|ink-dark water|stone and moss|cardboard|enamel and steel'.split('|')
VERB='is lit when he says it|is built from parts that find each other|is uncovered: a cloth, a lid, a door|grows|fills up or runs empty|turns round: its other side tells the truth|comes past and is changed on the way|is let down on ropes|falls and pulls the next one with it|unfolds|its shadow shows something else than the thing|is only seen in the mirror|becomes many|opens like a flower|flies away|is put together wrongly, then rightly'.split('|')
TYPE='''hanken-grotesk-700,playfair-display-500i,gold
rethink-sans-700,rethink-sans-700,box
familjen-grotesk-700,familjen-grotesk-700,line
sofia-sans-condensed-600,sofia-sans-condensed-900,loud
onest-700,onest-700,plain
space-grotesk-700,space-grotesk-700,typed
urbanist-800,unbounded-600,neon
manrope-800,instrument-serif-400i,gold
outfit-700,outfit-700,box
instrument-sans-700,fraunces-400i,gold
syne-800,syne-800,line
bricolage-grotesque-800,bricolage-grotesque-800,box
archivo-600,archivo-900,loud
montserrat-600,bodoni-moda-400i,gold
hanken-grotesk-700,dm-serif-display-400i,gold
urbanist-800,urbanist-800,line'''
TURN='''the camera draws back out of him: what he was in becomes visible
something of the thread passes over the picture (water, cloth, light, leaves) and behind it is the next one
a thing rises or sinks before him
into a bright or dark point and out of it on the other side
the shape of a thing becomes the shape of the next one
the picture opens in parts: windows, slats, tiles
the light goes out and another one goes on'''.split('\n')
HABITS='''a table or desk seen from above, paper, cards, passports, maps, photos lying about|Place( , ground('leather'), planks(, sheet(, letter(, folder(
a pen that writes, stamps|penman, writing(, fountain_pen, stamping
a camera that glides over things like a drone|a Trip of long legs, always from above
an empty beautiful 3D place with him on a screen in it|a World in which nothing happens on a word
icons that fly in beside his head|the picture must BE the sentence
gold italic words, dark violet rooms, gold whatever the room|style='gold' without an accent of the footage
lamps on a wire, three waters, a coin machine, a lift with doors, the windows of a ship|films/*.py: used up'''
def rows(s): return [q.split('|') for q in s.strip().split('\n')]
INSIDE=('old stage','clockwork','box of cut paper','archive','museum hall','workshop','train','conveyor','corridor of doors','wall of televisions','observatory','room in the morning','print works','greenhouse','school room',"tailor's room",'airport hall','car workshop','sound room','sorting hall','mine','inside an instrument','giant room','ice cave','staircase')
DAY=('low sun','noon','sunrise','through leaves','from behind','window bars','sea light')
def draw(seed=None,bright=False):
    r=random.Random(seed if seed is not None else int.from_bytes(os.urandom(6),'big')); q=lambda v:r.choice(rows(v)); return dict(threads=r.sample(rows(THREAD),4),way=q(WAY),form=q(FORM),camera=q(CAMERA),him=r.sample(rows(HIM),2),light=r.choice([b for b in rows(LIGHT) if not bright or b[0] in DAY]),matter=r.sample(MATTER,2),verb=r.sample(VERB,2),type=r.choice(TYPE.split('\n')).split(','),turn=r.choice(TURN),key=r.choice(['accent','warm','cold','other2','main3','other3','accent']))
def sentences(words,pause=.38):
    """the words as they are spoken, parted where the speaker stops: [(from, to, text)]. words = the list of the plan"""
    o=[]
    for q in words:
        x,a,b=(q['w'],q['a'],q['b']) if isinstance(q,dict) else q
        if o and (a-o[-1][1]<pause and not o[-1][2].rstrip().endswith(('.','?','!')) and len(o[-1][2])<90): o[-1][1]=b; o[-1][2]+=' '+x
        else: o.append([a,b,x])
    return [tuple(q) for q in o]
def show(h,L=(),h2=None):
    t='\n'.join('  %6.2f - %6.2f  %s'%(a,b,x) for a,b,x in L)
    f=lambda h:'\n'.join('    %-8s %s'%(a,b) for a,b in [('LIGHT','%s: %s'%tuple(h['light'])),('MATTER','%s, a little %s'%tuple(h['matter'])),('THINGS','%s;  or: %s'%tuple(h['verb'])),('HE IS','%s: %s'%tuple(h['him'][0])),('WORDS',"font=('%s','%s'), style='%s', accent='%s'"%(*h['type'],h.get('key','accent'))),('TURN',h['turn'])])
    return '''THE SENTENCES (seconds). Fill in for each one, for yourself:
  what is meant | the picture | what happens in it on which word | where is the speaker
%s

QUESTIONS (for yourself)
  1. What is it about, in one sentence? Where does it turn?
  2. Is it a story (people look like their origin and time) or advice, product, motivation (people look Somali, women covered)?
  3. Which picture will people tell others about? What only this story allows?
  4. What is in the room of the speaker (lamps, wall, colours) that can go on in the picture?

A PUSH for two designs that nobody else gets (kept in the json). Take what helps, leave what does not fit the words.
  STORYBOARD 1
%s
  STORYBOARD 2
%s'''%(t,f(h),f(h2 or h))
def look_for(src):
    """habits in the text of a film"""
    import re; T={'a table or desk seen from above':r"\bPlace\(|planks\(|ground\('(leather|wood)'",'a pen or handwriting':r'penman|writing\(|fountain_pen|stamping\(','papers lying about':r'\b(sheet|letter|passport|idcard|folder|register)\(|\bChart\(','his picture on a phone that lies there':r'\bphone\(','gold italic words':r"playfair-display-500i(?!.*accent)"}; code='\n'.join(l.split('#')[0] for l in src.split('\n')); return [k for k,v in T.items() if re.search(v,code)]
