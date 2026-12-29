---
name: fandhaal-taariikh-3d
description: "Films in real places at dusk: harbours, streets, ships, camels, flags, books, a door with a name. For history, true stories, countries, journeys, disasters."
---
# Taariikh 3D (skill 4 of Fandhaal Editor 2, `taariikh-3d`)

**We are there.** The night of the story is a place with one warm light in it, and small people who live it.

**Use it for:** A true story, the history of a town, a journey, a ship, a treaty, a country and its flag, a person of long ago.  
**Not for:** Tips, products, a mood without a place.

Look at `refs.jpg` (9:16) or `refs-wide.jpg` (16:9) before you choose: every picture stands there twice, in the middle and at its end. The grey figure is where the speaker will be; the line "halkan waa sadarka" is where the subtitle stands. A finished plan is in `plan.json`.

## The look: fixed, the engine keeps it

- **Ground:** wet stone, wooden quays, sea, brass; far away houses with lit windows.
- **Light:** deep blue air and ONE warm light: lamps, windows, a lantern; it goes on and out with the story.
- **Colours:** blue night, amber, brass. Storyboard 2 (an even seed): the light is of copper.
- **Letters:** Playfair, engraved in stone or cast in brass, or on paper.
- **Subtitles:** a thin amber line under the key word.
- **Camera:** goes in, slowly: it passes something near and arrives at the thing; one picture is one place; the next opens through a round window of brass.
- **The speaker:** looks out of a round brass window in the ship's side or the wall (`isaga`).
- **People:** small, without faces, in the clothes of the place: "people": soomaali, carab, yurub.
- **What the person's own colours change:** the warm light takes your first colour if it is warm; the night stays blue.

## The pictures

| picture | for sentences about | what is seen | seconds | its words (default, longest) |
|---|---|---|---|---|
| **sannad** | a year, a number the story is about; the beginning of the story, a date | the round windows in the side of a great ship light up one after another and write the number (at most 4 figures) | 3.2 | `year` "1912" (4); `word` none (22) |
| **dekedda** | somebody goes away, leaves, travels, flees; the harbour, a ship is boarded | a night quay of wet stone: people go up to the lit door of a ship; one stands with his suitcase (his name on it), takes it and goes | 3.6 | `name` none (18); `from_` none (14); `people` "soomaali" (9) |
| **markab** | a ship, a journey over the sea, something great and famous, pride | a great steamer with a thousand lit windows on the calm night sea, its name in gold at the bow | 2.8 | `name` "TITANIC" (12) |
| **dowladda** | a government, a ministry, a country, a king or a president, an order from above, an office | a great old building of brick and stone at dusk: lamps go on in the windows, the flag of the country waves, people go up the steps | 3.2 | `flag` "soomaaliya" (30); `word` none (22); `people` "soomaali" (9) |
| **safar** | a journey between countries, where somebody went, came from, far away, abroad | a globe on a desk by the lamp turns; a line of light travels from place to place, somebody stands behind it | 3.4 | `places` Berbera · London (2 to 4, 40 letters); `who` "gent" (8); `people` "soomaali" (9) |
| **iridda** | a town, a harbour, a place somebody comes to; its name; the day something began | a wooden pier in the sun of early morning: a high gate with the name of the place, a plate with the date, flags; people wave, a ship goes by | 3.2 | `name` "BERBERA" (14); `date` none (20); `ship` none (12); `people` "soomaali" (9) |
| **magaalo** | a town or a village, long ago, how people lived, evening; the news goes round | a small town by the sea at dusk: one lamp after another goes on, boats lie on the water; with a ship behind it if there is one in the story | 2.8 | `ship` none (12); `name` none (16); `people` "soomaali" (9) |
| **dhalo** | what people believed, a promise, a proud claim, a dream, a famous thing everybody talks about | a small ship in a glass bottle on a round table in a lamplit saloon, its name on a brass plate; people stand round it | 3.0 | `name` "TITANIC" (14); `people` "soomaali" (9) |
| **baraf** | a hidden danger, a warning, the moment it strikes, an accident at sea | a ship glides through the night into a mountain of ice; on the word ice breaks off and falls | 3.2 | `hit` "ku dhacay" (16); `name` "TITANIC" (12) |
| **gudaha** | inside something: rich above and poor below, a danger that grows, water comes in, nobody notices | a ship cut open like a doll house: above they dance under lamps, below cases and barrels; on the word the water comes in and rises | 4.4 | `water` "biyaha" (16); `people` "soomaali" (9) |
| **degid** | it sinks, it ends, the last hours, the lights go out, a call for help | the ship leans, her windows go dark one part after another, a white rocket rises over the bridge | 3.0 | `name` "TITANIC" (12) |
| **doonyo** | rescue, those who were saved, women and children first, who had to stay, goodbye | a lifeboat full of people comes down the side of a ship on its ropes by the light of one lantern | 4.0 | `people` "soomaali" (9) |
| **kitaab** | the story begins, its name; a true story, a chapter, something written in history | an old book lies open on a desk by the lamp; a leaf turns: right the name and the year of the story, left a drawing | 3.0 | `title` "Habeenkii Berbera" (34); `year` none (14); `art` "markab" (9); `where` none (20) |
| **wargeys** | news, the whole world heard it, the papers wrote, a scandal, a headline | an old newspaper lands on the desk under the lamp: its name, the date, a headline in heavy letters | 2.8 | `head` "Markabkii wuu degay" (34); `name` "WARGEYSKA" (16); `date` none (24); `art` "markab" (9); `where` none (20) |
| **saacad** | an exact time, an hour of the night, waiting, how long it took | the lit clock of a stone tower at night, birds fly up; the hands run and stop at the time of the story | 2.8 | `time` "2:20" (7); `word` none (22) |
| **qof** | the person of the story: who he or she was, a name, somebody alone | somebody stands under a street lamp in the night, wet stones shine, a plate of brass says the name | 2.8 | `name` "Cabdi" (20); `role` none (28); `who` "gent" (8); `people` "soomaali" (9) |
| **geel** | a long way on foot, a caravan, nomads, trade long ago, flight, the desert | camels with loads go one behind another over the sand at dusk, men with lamps beside them, dunes and the last light behind | 3.0 | `name` none (16) |
| **heshiis** | an agreement, a law, a treaty, they signed, a decision, independence on paper | a document with a red seal on the green desk; people stand behind it; on the word a name is signed in ink | 3.2 | `title` "HESHIIS" (16); `name` "Cabdi" (16); `date` none (22); `flags` soomaaliya (0 to 2, 30 letters); `people` "soomaali" (9) |
| **tirada** | how many people, the dead, the survivors, a large number, remembrance | small lamps float on a dark still sea, more and more of them; the number stands in brass letters on a stone | 2.8 | `number` "1500" (9); `word` none (22) |
| **calan** | independence, a country is born, victory, pride, a new beginning, a people | a flag goes up a high mast at sunrise; a crowd below lifts its arms | 3.2 | `flag` "soomaaliya" (30); `word` none (14); `people` "soomaali" (9) |
| **isaga** (speaker) | the speaker says something himself: who he is, what he thinks, a question to those who watch | he goes on speaking in the large round window of brass in the side of a ship at night; under it a plate with his name or the subject | 2.4 | `name` none (26); `sub` none (30) |
| **raac** (speaker) | call to action: follow, share, write to us, watch the next part | he speaks in the round window; plates of brass hang under it on chains and come down on their words | 2.6 | `lines` RAAC · LA WADAAG (1 to 3, 18 letters) |

- "people": soomaali (also for everybody of today), carab or yurub: people look like where the story happens. "who" (qof, safar): gent, gent2 (old man), worker, dame, dame2, girl, boy, officer. "art" (kitaab, wargeys): markab, doon, magaalo, khariidad, qof (khariidad needs "where"). Flags: soomaaliya jabuuti itoobiya turkiga ingiriiska talyaaniga faransiiska jarmalka maraykanka ruushka jabaan shiinaha hindiya yaman falastiin imaaraadka holland isbayn, or stripes "#C8452F,#F4EBD8". markab, dhalo, baraf, gudaha, degid, doonyo are for stories with a ship.

## How a film is built with it

1. Begin with `sannad` (the year stands in the sea), `iridda` (a gate with the name) or `kitaab` (a book opens).
2. Where and who: `dekedda`, `magaalo`, `geel`, `qof`, `dowladda`, `safar`.
3. What happened, only for stories with a ship: `markab`, `dhalo`, `baraf`, `gudaha`, `degid`, `doonyo`.
4. What was written and decided: `heshiis`, `wargeys`, `calan`, `saacad`, `tirada`.
5. End with `kitaab`, `calan`, `tirada` or, with a speaker, `isaga`.

This is a stock, not an order: the talk decides. Two storyboards from the same talk take different pictures for at least half of the sentences.

## Never here

- a flag, a year, a number of dead or a name that was not said.
- the ship pictures in a story without a ship.
- the face of a real person.
- anything that the README forbids (section 3): invented facts, worship as a picture, the same kind twice in a row.

## Before you send it

`run.py check` says OK · `run.py motion` says MOTION OK and you have looked at its sheet · one `strip` for each event: it happens on its word · one moment at full size: letters are not cut, nothing covers a face.
