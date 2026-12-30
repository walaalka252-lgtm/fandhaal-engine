# A small shop that grew: a story of today, with the speaker on camera in turns. 9:16
FILM = dict(aspect='9:16', footage='footage.mp4')

def small_shop():
    light('evening'); table('kraft'); wall('newspapers', 9.5); shore(None, 14, 12, seed=60)
    house(0, .9, 1.7, 1.0, 1.15, 0); door(0, .2, say('furay'), say('furay') + 2.2, .42); a_crate(-1.1, -.1, 1.1, 12); a_sack(.95, -.15, 1.3); a_sack(1.2, .05, 1.1); a_barrel(-1.35, .5)
    someone(-.35, -.75, 10, 1.7, 'man', 'stand', clothes=('darkwood', 'red')); someone(.75, -.6, -20, 1.5, 'woman'); tree(-1.9, 1.9, 1.5); tree(2.0, 2.2, 1.3); clouds(5.5, (-2.4, .6, 3), 1.1, 1.3); hang('sun', 1.0, 4.2, 3.5, .42, 'gold')
    label('Dukaan', 0, -.2, 2.35, say('dukaan'), 1.35); edge(-.9, -3.6, .55, 2.4, 2, 'news1')
    camera([(3.5, (-1.0, -5.0, 1.2), (-.1, .2, 1.0), (0, -.4, .8)), (7, (.3, -5.6, 1.5), (.1, .3, 1.25), (0, -.4, .8)), (11, (1.3, -4.9, 1.7), (.1, .4, 1.1), (0, -.3, .7))])

def money_grows():
    light('left'); table('newspaper'); wall('photos', 9.5); shore(None, 14, 12, seed=61)
    bars([200, 600, 1400], 0, .3, say('Laba', 15), .62, .16, 2.0, names=('200', '600', '1400')); coins(-1.0, -1.0, 9); coins(-.62, -1.15, 5); coins(1.1, -.95, 12); banknotes(.25, -1.35, 5, turn=12); clock(0, 2.6, 1.5, 15.5, 23, 24)
    for i, x in enumerate((-2.1, 2.2)): pop(modern_block(x, 3.4, 1.2, 1, 3.0 + .5 * i), 16.2 + .5 * i)
    glide(car(-1.7, -2.0, 0, .85), 16, 23.4, 2.9); arrow(0, -.1, 2.75, say('korodhay'), 1.1, 30); edge(1.0, -4.2, .5, 2.2, 5, 'news2')
    camera([(15.4, (1.2, -5.4, 1.3), (.1, 0, .95), (0, -.6, .7)), (19, (-.4, -6.4, 1.7), (0, .2, 1.25), (0, 0, 1)), (23.8, (-1.3, -5.6, 2.1), (.1, .2, 1.3), (0, 0, 1.2))])

person(0, 4)
paper(4, 10.5, small_shop)
person(10.5, 16)
paper(16, 23.5, money_grows)
person(23.5, 27)
