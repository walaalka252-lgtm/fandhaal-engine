# A theft of 1911: real map, one flight without a cut, 16:9, only a voice
FILM = dict(aspect='16:9', voice='voice.m4a', hud='Faylka kiiska 001', red=['1911', 'xaday', 'qarsoonaa', 'Florence', 'helay', 'xidhay'])

def the_theft():
    P = world_map(-1, 41.5, 17, 52)
    year(1911, 3.7, x=P(2.35, 48.86)[0], y=-3.2, z=4.3, start=1835, until=7.4)
    px, py = P(2.35, 48.86); fx, fy = P(11.25, 43.77)
    place('Paris 1911', px, py, 5.7, museum())
    louvre = photo('palace', px - 2.0, py + .75, 6.6, 'Louvre, Paris', 1.35, 13)
    wall = photo('empty_wall', px + 1.7, py + .65, 8.2, 'derbi madhan', 1.5, -12); stamp(wall, 'La xaday', say('xaday') + .3)
    front = route([(px + .92, py - .12), (px + 1.8, py - .62), (px + 2.9, py - 2.0), (fx - 2.6, fy + 1.5), (fx - .95, fy + .62)], 13, 21.2, train(2), track=True)
    photo('corridor', px + 4.0, py - 1.35, 15.2, 'tuugga', 1.35, -3)
    photo('platform', fx - .6, fy + 2.5, 17.2, 'tareen, 1913', 1.12, -12)
    box_ = trunk(fx, fy); place('Florence 1913', fx, fy, 20.9, box_, .32, .8); open_(box_, 22)
    found = photo('trunk', fx + 1.7, fy + .95, 21.4, 'sanduuq', 1.35, -14); stamp(found, 'La helay', say('helay') + 1.6)
    camera([(-1, (px - 2.5, -11.6, 4.9), (px - .15, -3.2, 4.2)), (2.2, (px - .9, -10.4, 4.6), (px, -3.2, 4.22)), (4.3, (px, -8.6, 3.8), (px, -2.2, 3.5)), (6.3, (px - .8, py - 8.0, 2.35), (px - .1, py - .4, 1.0)), (8.6, (px - 1.3, py - 6.3, 1.95), (px - .1, py, .98)),
            (10.6, (px, py - 5.9, 2.0), (px + .7, py, 1.02)), (12.6, (px + 1.2, py - 5.9, 1.95), (px + 1.4, py - .6, .9)), (14.8, (px + 2.2, py - 6.6, 1.9), (px + 2.8, py - 1.8, .84)), (17, (px + 3.5, py - 7.8, 1.95), (px + 4.1, py - 2.7, .88)), (19.2, (fx - 1.2, fy - 4.6, 2.15), (fx - 1.0, fy + 1.3, .9)),
            (21.4, (fx - .7, fy - 6.0, 2.2), (fx + .1, fy + .3, .75)), (24, (fx + .8, fy - 5.7, 2.2), (fx + .4, fy + .3, .78)), (26, (fx, fy - 7.0, 3.8), (fx - .4, fy + 1.0, .75)), (28.6, (-.4, -11.9, 7.2), (-.6, .2, .2)), (31, (-1.0, -12.7, 8.2), (-.7, .4, .1))])

scene(0, 30, the_theft)
