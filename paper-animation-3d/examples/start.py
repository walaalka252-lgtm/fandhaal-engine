# The film. Times are seconds of the voice; say("words") gives the second when they are said.
FILM = dict(aspect='16:9', voice='voice.m4a', footage=None, sounds=True, subtitles=True)   # a talking video: footage='footage.mp4'

def first_scene():
    light('left')
    table(); wall('letters')
    shore([(-5, -3), (0, -1.5), (6, 0)])
    title('1331', 0, -1.2, say('1331'))
    camera([(0, (-2, -4.5, .9), (0, -1, .5)), (4, (0, -5.5, 1.7), (.2, -.5, .8)), (8, (2, -5.2, 2), (.8, .3, .8))])

paper(0, 8, first_scene)          # person(8, 14) = the speaker with subtitles (only with footage)
