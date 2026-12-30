---
name: fandhaal-flat-vector
description: "The speaker stays in the picture, beside him drawn Somali people who live what is said: a mother at her board, two under an acacia, a trader, a teacher, a farmer, a family, a climber. Blue and sand. For stories, family, society, school, work, everyday life."
---
# Flat Vector Story (`flat-vector`, one of the six skills in which the speaker stays beside the drawing)

**Somebody lives it.** Every sentence has a person who does it, with hands that point, carry, give, plant.

**Use it for:** Stories from life, family, character, school, work, health, helping each other, advice for young and old.  
**Not for:** Pure numbers, products without people.

Look at `refs.jpg` (9:16) or `refs-wide.jpg` (16:9) before you choose: every picture stands there twice, in the middle and at its end. The grey figure is where the speaker will be; the line "halkan waa sadarka" is where the subtitle stands. A finished plan is in `plan.json`.

## The look: fixed, the engine keeps it

- **Ground:** a room in sand colours, the land with hills and a low sun, the sea, a blue sky with waves of colour.
- **People:** Somali: women in jilbab, men with koofiyad, children, elders; drawn flat, without features in the face.
- **Colours:** blue and sand. Storyboard 2 (an even seed): a deeper blue.
- **Letters:** Bricolage Grotesque, heavy; one word in sand: put it in [ ].
- **Subtitles:** white on a blue pill, the key word sand.
- **Camera:** comes a little nearer; people breathe and walk; without a speaker waves of colour run over the page.
- **The speaker:** stays beside the drawing: he goes from the whole film into a window (a panel, a rounded box, a circle), moves on from window to window without a cut and comes back; the engine chooses the window. Without a speaker the same pictures take the whole sheet.
- **What the person's own colours change:** the blue takes your first colour, the sand your second (if it is warm); skin and white stay.

## The pictures

| picture | for sentences about | what is seen | seconds | its words (default, longest) |
|---|---|---|---|---|
| **qorshe** | plans, what somebody wants to do, reminders, a list that hangs on the wall, a thought | a woman in her room points at the board; note after note is pinned to it, a thought rises above her | 2.9 | `word` none (22); `items` Qorshe · Hadafyo (1 to 4, 14 letters); `icons` clipboard-list · target · calendar · coin (0 to 4, 18 letters); `thought` "mountain" (18) |
| **miis** | work, study, writing, computer, effort until late, a task that is done | somebody sits at a table with a laptop and works; papers pile up beside, a tick stands above | 2.6 | `word` "Dadaal" (18); `kind` "nin" (10) |
| **fasal** | teaching, a lesson, school, knowledge, an explanation, the word everybody should know | a teacher at the board writes the word; pupils look on and one after another lifts a hand | 2.7 | `word` "AQOON" (14); `label` none (22) |
| **habeen** | worry, no sleep, loneliness, a hard night, thinking too much | a room at night: somebody sits under the window, thoughts circle over the head, the clock runs | 2.7 | `word` none (20); `items` deyn · shaqo · berri (2 to 4, 12 letters) |
| **wadahadal** | two people talk, agreement, advice, a question and its answer, neighbours | a woman and a man under an acacia; their words stand in bubbles above them | 2.8 | `a` "Maxaad qabtaa?" (28); `b` "Waan bilaabay!" (28); `word` none (20); `who` gabadh · nin (2 to 2, 12 letters) |
| **safar** | a long way, patience, going on, life as a journey, the days pass | somebody walks through the land, acacias, milestones and the sun pass by; the words stand above | 2.6 | `word` "Socdaal [dheer]" (22); `stops` 2024 · 2025 · 2026 (0 to 3, 12 letters); `kind` "nin" (12) |
| **dabaqad** | stages of life, generations, growing older, steps up | stairs in the land; a girl, a woman and an old woman (or men) stand on them, each comes on its word | 2.9 | `items` Carruur · Dhallin · Waayeel (3 to 3, 14 letters); `who` "dumar" (6); `word` none (22) |
| **suuq** | buying and selling, price, profit, a customer, trust, a small business | a market table with a striped roof; the customer comes, gives money and takes the goods, a tag shows the price | 2.8 | `price` "$5" (10); `word` "Ganacsi" (18) |
| **qoys** | family, love, home, being together, responsibility for children | father, mother, children and grandmother come together, a heart rises over them | 2.6 | `word` "Qoyska" (18); `label` none (22) |
| **beer** | planting and waiting, investing, what you do today for tomorrow, results take time | a farmer sets a seed and waters it; the sun goes over, a tree grows and stands over him | 2.8 | `word` "Dulqaad" (18); `label` none (20) |
| **caawi** | help, a burden carried together, friends, somebody who cannot go on alone | a man bends under a large stone with the word; another comes, takes the other end, both stand up straight | 2.8 | `load` "Deyn" (12); `word` "Isku tiirsi" (18) |
| **badda** | courage, risk, travel over water, trade, storms of life, going on in spite of waves | a dhow goes over high waves, a person at its mast; gulls, sun, the word above | 2.6 | `word` "Geesinimo" (18) |
| **buur** | a high goal, effort, almost there, reaching the top (value 0 to 100 = how high) | a mountain; somebody climbs its side to the value and sets a flag at the top when it is 100 | 2.8 | `value` "100%" (5); `word` "Guusha" (18) |
| **laba** | a choice, two ways, doubt, what should I do, right or left | somebody stands before a signpost with two arms; a question mark, then the head turns to the one that counts | 2.7 | `a` "Raaxo" (14); `b` "Hadaf" (14) |
| **taleefan** | social media, videos, phone, followers, likes, being seen | a phone as tall as a person; its pages run, hearts and thumbs fly out, somebody points at it | 2.6 | `word` "Baraha bulshada" (20); `count` "12K" (6) |
| **guul** | success, winning, joy, a prize, congratulations, the result of work | somebody lifts a cup, others clap on both sides, paper falls | 2.5 | `word` "Hambalyo" (18) |
| **isaga** (speaker) | he says something himself that counts: his promise, his advice, his opinion (only with the speaker) | he is large in the picture, waves of blue and sand run behind him; the words above him | 2.6 | `word` "waa [masuuliyad]" (28) |

- "kind" and "who": nin, gabadh, hooyo, oday, ayeeyo, wiil, gabadh_yar (gabadh a woman, hooyo a mother, ayeeyo an old woman, nin a man, oday an old man, wiil a boy, gabadh_yar a girl). In dabaqad "who" is dumar or rag

## How a film is built with it

1. Begin with `qorshe`, `wadahadal`, `laba` (a choice) or `habeen` (worry).
2. Life: `safar`, `dabaqad`, `miis`, `fasal`, `suuq`, `taleefan`.
3. The turn: `caawi`, `badda`, `beer`.
4. End with `guul`, `buur`, `qoys` or, with the speaker, `isaga`.

This is a stock, not an order: the talk decides. Two storyboards from the same talk take different pictures for at least half of the sentences.

## Never here

- prophets, companions or people who pray.
- a real person as a drawing.
- the same kind of person in every picture: use "kind" and "who".
- anything that the README forbids (section 3): invented facts, worship as a picture, the same kind twice in a row.

## Before you send it

`run.py check` says OK · `run.py motion` says MOTION OK and you have looked at its sheet · one `strip` for each event: it happens on its word · one moment at full size: letters are not cut, nothing covers a face.
