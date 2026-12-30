# A small trade that lost and won: a story of today, no map, 9:16, with the speaker on camera in turns
FILM = dict(aspect='9:16', footage='footage.mp4', hud='Kiis 014', red=['khasaaray', 'xisaab', 'faa\'iido', '2024'])

def where_the_money_went():
    dark_table()
    shop = flat_house(0, 1.0, 1.5); place('Dukaan', 0, 1.0, 4.7, shop, .3, .8)
    photo('street', -1.1, 2.5, 6.6, 'suuqa', 1.45, 10); lost = photo('model:coins(n=12)', 1.15, 2.6, 8.2, 'lacagta', 1.35, -10); stamp(lost, 'Khasaaray', say('khasaaray') + .3)
    rise(coins(-.95, -.35, 1.1, 8), 7.2); rise(coins(1.0, -.3, 1, 4), 9.0)
    dots(100, 0, 4.4, 9.6, 11.2, lost=70, t2=11.8, cols=10, wide=2.6, z=.9)
    camera([(3, (1.0, -3.9, 3.1), (0, .9, .1)), (6.2, (.5, -4.2, 3.4), (0, 1.0, .3)), (9.5, (-.5, -4.7, 3.9), (0, 1.5, .55)), (12, (-.3, -5.2, 4.3), (0, 1.9, .85)), (15, (.2, -5.6, 4.5), (0, 2.0, .9))])

def the_book():
    dark_table()
    b = book(0, -.2, 1.2); rise(b, 17.3); note(['iibsi', 'iib', "faa'iido"], -.85, 1.2, 19.0, 1.15, 10, head='Xisaab'); c = clock(1.05, 1.0, 1.0, -8, 18.3, 25, 6); rise(c, 18.6)
    bars([2, 5, 9], 0, 3.0, 21, ('2022', '2023', '2024'), .72, 2.4)
    crowd([(-1.5 + i * .42, -1.2 - (i % 2) * .3) for i in range(8)], 22.6, .62)
    camera([(17, (-1.1, -4.6, 3.4), (0, .2, .0)), (20, (-.2, -4.7, 3.8), (0, .6, .2)), (23, (.7, -5.3, 4.3), (0, .9, .4)), (27, (.2, -6.0, 4.9), (0, .9, .4))])

person(0, 4)
scene(4, 14, where_the_money_went)
person(14, 18)
scene(18, 26, the_book)
person(26, 28)
