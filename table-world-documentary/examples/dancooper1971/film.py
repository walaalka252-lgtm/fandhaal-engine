# A finished example: the man who called himself Dan Cooper, 1971. Table - film - table - film, 78 seconds, modern world.
FILM=dict(
 title='Dan Cooper 1971', tag='FAYL 305', srt='voice.srt', voice='voice.m4a', end=78.6,
 look='seventies', skin='white',   # yellow and rust inside the aeroplane; the shots at night and in the wood say their own look; the people are porcelain statues
 parts=[
  dict(kind='table', start=0, surface='steel', light='moon', line='red', props=['key','cup','glasses','envelope'],
   map=dict(box=(-130,42.2,-114,50.2), pal='night', names=[('OREGON',-120.4,43.9,.9,'land'),('WASHINGTON',-119.6,47.6,.8,'land'),('BADWEYNTA BASIFIGGA',-127.3,45.6,.62,'sea')]),
   stops=[dict(kind='map', at=5.6, route=[(-122.68,45.52,9.6),(-123.1,46.6),(-122.33,47.6,13.3)], marks=[('Portland',-122.68,45.52,9.4,'gold'),('Seattle',-122.33,47.6,13.1,'red')]),
          dict(kind='telegram', at=17.6, head='TIGIDH', fields=['Portland','Seattle','1971'], lines=[dict(text='DAN COOPER',at=18.)])]),
  dict(kind='film', start=24.4, shots=[('cabin_note',24.4),('words',26.9),('window_face',30.5),('ransom',32.9),('runway',37.2),('set_free',39.8),('over_clouds',43.1),('jump',47.4)]),
  dict(kind='table', start=51.6, surface='concrete', light='study', props=['magnifier','stampblock','coins'],
   stops=[dict(kind='dossier', at=55.2, tab='FAYL 305', head='DAN COOPER', mark_at=55.4, rows=[('MAGAC','ma jiro',55.7),('RAAD','ma jiro',57.3),('MEYD','ma jiro',58.7)])]),
  dict(kind='film', start=65.2, shots=[('wood',65.2),('river',67.0),('found',70.0),('empty_seat',73.3),('gone',75.7)])])
