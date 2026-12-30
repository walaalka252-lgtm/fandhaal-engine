# film.py: the plan of the film

`film.py` in the project folder holds one dictionary, `FILM`. All times are **seconds of the whole film** (= seconds of the voice), never seconds of a part. `make.py when DIR "words"` tells at which second something is spoken.

```python
FILM=dict(
 title='Muqdisho 1331',   # also gives the seed, so another title = another film
 tag='1331',              # short word on the little index cards that lie about (<= 12 letters)
 srt='voice.srt', voice='voice.m4a',
 end=67.,                 # length of the voice + about 1 s
 look='teal',             # colours of the 3D parts: film teal seventies bluenight amber dust bw (one part may have its own look=, one shot s.look=)
 skin='brown',            # skin of the people: brown (Somali, African), olive (Arab, Asian, southern), light, white (porcelain statues)
 # optional: seed=41 (another number = other clouds, papers, props), kbit=2600 (largest data rate; 1700 = smaller file), samples=10 (table noise), text='...' (only when there is no srt),
 #           fast=True|False (3D pictures in two thirds of the time, a touch softer; by itself on for films over 150 s)
 parts=[ table, film, table, film, ... ])
```

Parts always alternate `table` and `film`. The film may begin and end with either; begin with a table unless the first sentences are a strong scene.

## A table part

```python
dict(kind='table', start=0,
  surface='leather', light='lamp', line='gold', frame='white', props=['compass','rope'],   # all optional: left out = chosen, never twice in one film
  map=dict(box=(35,-5,78,27), pal='desert', names=[...], borders=False, w=19),             # only when a stop is a map
  stops=[ ... 1 to 3 places where the camera goes ... ])
```

* `surface`: wood walnut oak ebony leather oxblood greenleather felt bluefelt redfelt linen canvas cloth slate concrete stone marble steel, and three walls: cork plaster oldwall (on a wall nothing stands about and threads run between the pins).
* `light`: lamp morning dusk moon study storm. `line` (shining lines): amber red gold blue green white. `frame` (border of the pictures): white cream black grey.
* `props` (3-5 of them): compass magnifier ruler books coins key candle cup hourglass glasses rope opener stampblock envelope.
* `picture`: how the picture into the next film comes: `pin` (brought and pinned) `turn` (lies face down, is turned over) `pull` (an envelope or sheet is drawn off it) `push` (pushed in from below) `pile` (two other photographs are taken off it) `tap` (it falls, the arrow taps on it). Leave it out and every way comes once before one comes again.
* `arrange`: leave it out; the engine tries several layouts and keeps the calmest. Give a number only to force another one.

Choose surface, light and props from the story (a courtroom file: oxblood or walnut, study light; a sea story: linen or slate, rope and compass; a modern crime: steel, concrete or cork, moon light).

### Stops
Every stop has `kind` and `at` (when the camera should be there, about 0.2 s before its first word). Every kind is used **once** in a film (only `map` and, in films over 5 minutes, one or two others may come again, then with another design and tone).

Any stop may have `arrow=`: `pull` (a sheet is drawn off the paper) `turn` (the paper is turned over) `slide` (it is pushed in) before it is read; `tap` `along` `ring` show the last word or mark; `none`. Left out, the engine chooses, never the same twice running. The first three need a paper that does not begin with the feather and is not the first after a film; pointing needs a stop without feather and about 2.5 s after its last word. `plan` prints what the arrow does.

**map** (needs `map=` in the part)
```python
dict(kind='map', at=2.5,
  route=[(45.0,12.75,3.4),(43.47,11.35,5.4),(47.5,11.9),(45.34,2.04,8.5)],     # lon,lat[,second the light is there]; points without a time shape the way (round a cape)
  marks=[('Cadan',45.0,12.75,3.6,'gold'),('Muqdisho',45.34,2.04,8.0,'red')],   # name,lon,lat,second[,colour] red gold blue green white black
  cross=[(-50,41.7,12.,'14 Abriil')],                                          # a red 3D cross where something ended [,written label]
  fill=[('Somalia',6.,'gold')],                                                # a country takes colour: red gold blue green white (English names; a wrong name lists the right ones)
  near=1.)                                                                     # .8 = lower and nearer, 1.3 = higher
```
`box`=(west,south,east,north) of the paper map: 12 to 45 degrees wide, a third wider than what must be seen; at least 4 degrees round every mark, because the papers lie at its edge. `pal`: teal sepia night olive desert ink blueprint atlas rose. `names`=(TEXT,lon,lat,size,'big' ocean or continent | 'land' | 'sea' | 'town'). 4 marks at most, 1.5 s or more apart. Modern borders are off unless `borders=True`; leave them off for old stories and for disputed areas.

**note**: a page with 1-3 short lines. `paper`: ruled squared plain legal air.
```python
dict(kind='note', at=11.2, paper='plain', lines=[dict(text='Ibn Battuta',at=11.3), dict(text='1331',at=13.2,by='pen',mark='under',size=1.2)])
```
A *line* is a string (already written) or `dict(text, at, by='self'|'pen', mark='under'|'ring', mark_at, size, col='red'|'blue'|'green'|'brown')`. `by='self'`: the letters write themselves (about 0.11 s a letter). `by='pen'`: the feather flies in and writes them (0.14 s a letter). A mark is always drawn by the feather.

**letter**: `place`, `lines` (<=2 that matter, written large), `sign`, `sign_at`.
**front**: an invented newspaper with the living picture in it: `name` (invented, in the language of the voice), `date`, `over` (small line above), `headline` (<= 26 letters), `sub`, `heads` (3 small headings), `mark_at` (feather underlines the headline), `design` 0|1|2.
**telegram**: a printed form on which strips are typed: `head`, `fields` (<=3 small words), `lines` (<=4, each with `at`), a line may have `mark_at`. The head says what it is: a telegram, a ticket, a passport, a receipt, a permit.
**ledger**: `head`, `rows=[(label,value,at)]` (<=5), `total=(label,value,at)` (the feather writes the total in red).
**plan**: a blueprint: `head`, `tone` blue|green|grey|brown, `rooms=[(u,v,w,h,label)]` (0..1; left out = invented), `pawns=[(u,v,at,colour)]`, `path=[(u,v),(u,v),..]`, `path_at`, `path_end` (a light walks through it).
**calendar**: `month`, `day`, `week`, `year`, `tone` red|blue|black|green, `mark_at` (ring round the day).
**dossier**: a file: `tab`, `head`, `rows=[(label,value,at)]` (<=6), `stamp=(text,at)`, `mark_at` (feather underlines the head).
**timeline**: a long strip the camera runs along: `items=[(year,words,at,colour)]` (3-5, 2.5 s or more apart), `tone` cream|grey|blue|black, `go_on=True` (the light runs on at the end).
**graph**: `head`, `points=[(label,value,at,text)]` (3-6; `text` only at the ones that matter).
**slate**: chalk that writes itself: `lines` (<=3), `tone` black|green|grey. For questions and turning points.
**book**: an open book with the living picture: `head`, `key` (a sentence of the page, <= 26 letters), `mark_at`, `cap` (line under the picture), `page`, `side` r|l.
**album**: a page with the living picture and two small ones: `lines` (<=2, white ink), `tone` black|brown|green.
**poster**: big wood type: `lines=[(text,size)]` (<=6 short lines), `tone` cream|yellow|red|blue, `mark_at` (ring round the biggest line, or round line number `mark_line`).
**cards**: big numbers that are dealt one after the other: `items=[(big,words,at)]` (2-4). Not directly after a film part.

`front`, `book` and `album` have a **place for a picture**. As the first stop after a film they show the living picture the camera has just left; as the last stop before a film the arrow lays the next picture into that place; anywhere else they show a still. Use them often in these two positions, never the same kind twice. On all other papers the pictures lie at the side.

The pen and the print know Latin letters with their accents, digits and usual signs; other scripts (Arabic, Amharic, Cyrillic ...) must be written in Latin letters.

Text on papers is what the narration says at that moment, shortened: 1-4 words or a number per line, in the language of the narration, checked letter by letter. Not whole sentences, no facts that the narration does not have. The small print of letters, newspapers and books is filled by itself with the words of the srt.

### Times that must be kept (`plan` checks them)
| what | when |
|---|---|
| way out of a picture at the start of a part | the first paper can be read after **3.6 s**: no word before that |
| way from paper to paper | **4.7 s** or more between the last word on one and the first word on the next |
| last map mark -> next paper | about **3 s** before the camera must be over the paper (its name is written in that time); put the mark at the beginning of the sentence that names the place |
| last stroke of the feather -> next film | **8.0 s** or more (it leaves, then the arrow comes for the picture) |
| last self-written word -> next film | **5.2 s** or more |
| opening on a paper without a map | first word not before 6.5 s; with a map first mark from about 3.4 s |
| length of a table part | one paper 13-17 s, two papers 19-23 s, map + paper 20-25 s |

The last stop before a film must be a paper: the picture is laid on it. So the words that lead into the next scene are spoken while the picture comes and the camera dives.

## A film part

```python
dict(kind='film', start=24.6, shots=[('dhow_day',24.6),('on_deck',29.0),('dhow_night',33.0)])
```
`(name, second it begins)`; the first one begins with the part. Names are functions in `shots.py`. 18-30 s long, 6-9 shots of 2.4-5 s, cut where a new sentence or thought begins, or where the words name a thing. The first shot is seen in the picture on the table before the camera dives into it, the last one shrinks back into a picture: both should read well when small (one clear subject, no text).

## Reading `make.py plan`
It prints when the camera arrives and leaves, when the last word comes, when the picture comes, and the speed of the camera in pixels a frame. Good: 8-15. Change times until it says "the plan is good"; move the borders between the parts before you cut words. One or two pixels too much in one place are no harm.
