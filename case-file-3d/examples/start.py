# The film. Times are seconds of the voice; say("words") gives the second when they are said.
FILM = dict(aspect='16:9', voice='voice.m4a', footage=None, hud='Faylka kiiska 001', red=[], sounds=True)   # a talking video: footage='footage.mp4'

def first_scene():
    P = world_map(38, -3, 56, 16); x, y = P(45.01, 10.44)
    place('Berbera', x, y, say('Berbera'), tower()); photo('harbour', x - 2.2, y + 1.2, say('dekedda'), 'dekedda', 1.4, 12)
    camera([(-1, (x - 1.2, y - 7, 3.2), (x, y, .6)), (5, (x, y - 5.6, 2.1), (x - .4, y + .3, .9)), (11, (x + 1, y - 6.4, 2.6), (x - .4, y + .4, .9))])

scene(0, 10, first_scene)          # person(10, 16) = the speaker (only with footage)
