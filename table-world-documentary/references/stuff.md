# Stuffs and colours

Every thing, wall, floor and piece of clothing takes a **stuff by its name**; it is made the moment you use it and lies on the surface in its real size (threads, bricks, boards). Write it where a colour is asked for: `desk(g,0,0,mat='mahogany_gloss')`, `walls(g,6,5,3,'paper_damask:green','parquet')`, `dress=dict(top='tweed:brown,black,camel')`.

**Colours** (after a colon): red wine orange rust mustard yellow olive green teal blue navy sky violet brown camel beige cream white grey charcoal black pink mint aqua stone brick plum, or your own as `r-g-b` from 0 to 255: `'gloss:176-62-40'`.

| for | names |
|---|---|
| **wood** | oak walnut mahogany pine teak ebony cherry grey; each also as `_gloss` (polished) `_boards` (floor, ceiling, planks) `_panel` (wall panels, counters) |
| **floors** | parquet parquet_dark parquet_block · tile_white tile_grey tile_check tile_star tile_cross tile_bloom, `tile:c1,c2` (chess board) · terrazzo terrazzo_dark · marble marble_dark marble_green · concrete_floor · carpet_red carpet_grey carpet_blue carpet_oval carpet_diamond carpet_damask |
| **walls** | `wash:colour` (clean paint, slightly uneven) · `lime:colour[,patch]` (old wall, stains, places where the coat has gone) · lime lime_white lime_blue lime_green lime_ochre lime_rose mudplaster · tile_metro · brick brick_brown brick_yellow brick_white stonewall coralwall · concrete_t concrete_panel |
| **wallpaper** | `paper_damask:` `paper_fan:` `paper_oval:` `paper_star:` `paper_bloom:` `paper_stripe:` `paper_flock:` `paper_plain:` + green red orange blue teal ochre cream brown rose grey mustard, or two own colours `paper_oval:210-150-60,120-70-30`. oval and bloom = sixties and seventies, damask and flock = old rich houses, fan = twenties |
| **ceilings** | tile_ceil, `paint:cream`, a `_boards` |
| **cloth** | plain linen canvas twill denim herringbone tweed plaid check tartan windowpane pinstripe stripe corduroy knit velvet towel knitrib; `kind:colour`, two or three colours for patterns: `'plaid:red,navy,yellow'`, `'stripe:cream,wine'`, `'tartan:rust,teal,mustard'` |
| **leather** | leather_brown leather_black leather_tan leather_green leather_red, `leather:r-g-b` |
| **paint, metal** | `paint:` dull · `satin:` half dull (steel furniture) · `gloss:` lacquer, porcelain, cars · `plastic:` · `metal:` · `glow:` shines · steel_brushed brass_brushed rust paint_green |
| **models** (vehicles, statues, bases, never people) | `enamel:green,.7` chipped model paint (number = chips) · `toy:red` · `card:cream` · plywood · pewter lead iron bronze brass_cast gold_cast copper_cast silver_cast iron_rusty · table tops seen by small people: table_walnut table_oak table_mahogany table_teak table_grey table_ebony |
| **ground** | sand_t grass_t grass_dry forest_t earth_t gravel_t snow_t asphalt_t asphalt_wet (puddles that mirror) cobble cobble_wet; `ground(g,'sand2')`, `'earth'`, `'grass'`, `'dry'`, `'snow'` use them by themselves |

* Name the same thing the same way in all shots of one place.
* **A room of its time** is made of 5 stuffs: wall, lower wall (`dado`), floor, wood of the furniture, one colour that comes again (curtain, telephone, tie). Decide them once for each place, and let two of them be quiet.
* Pure strong colours look like toys. `wash:green` is fine because it is dark and uneven; take `rust` for orange, `mustard` for yellow, `wine` for red, except for the one thing that must be seen.
* `s.color('mine',(r,g,b),rough)` (0..1, light and not screen values: white .6, black .01) still makes a plain colour. `picmat(g,picture,em=0)` makes a colour out of any picture array (RGB, uint8): maps, photos, signs; `em=1.2` lets it shine like a screen.
* Change how a stuff takes the light: `s.M.make('mysilk','plain:wine',rough=.35,sheen=1.2)`, then use `'mysilk'`.
