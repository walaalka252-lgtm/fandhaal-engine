# A finished example: Ibn Battuta comes to Mogadishu, 1331. Table - film - table - film, 67 seconds.
FILM=dict(
 title='Muqdisho 1331', tag='1331', seed=41, srt='voice.srt', voice='voice.m4a', end=67., look='film', skin='brown',
 parts=[
  dict(kind='table', start=0, surface='leather', light='lamp', line='gold',
   map=dict(box=(35,-5,78,27), pal='desert', names=[('BADWEYNTA HINDIYA',62.5,2.5,1.,'big'),('CARABTA',46.5,20.5,1.,'land'),('GEESKA AFRIKA',40.6,7.6,.62,'land'),('HINDIYA',75.4,19,.7,'land')]),
   stops=[
    dict(kind='map', at=2.5, route=[(45.0,12.75,3.4),(43.47,11.35,5.4),(47.5,11.9),(51.7,11.9),(50.2,7.6),(45.34,2.04,8.5)],
         marks=[('Cadan',45.0,12.75,3.6,'gold'),('Zeylac',43.47,11.35,5.5,'blue'),('Muqdisho',45.34,2.04,8.0,'red')]),
    dict(kind='note', at=11.2, paper='plain', lines=[dict(text='Ibn Battuta',at=11.3),dict(text='1331',at=13.2,by='pen',mark='under',size=1.2)])]),
  dict(kind='film', start=24.6, shots=[('dhow_day',24.6),('on_deck',27.8),('stars',30.2),('dhow_night',33.0)]),
  dict(kind='table', start=37.4, surface='linen', light='dusk', line='amber',
   stops=[
    dict(kind='book', at=41, head='Rixlada', key='Magaalo aad u weyn', mark_at=41.4, cap='Shiraacii Muqdisho', page=112),
    dict(kind='letter', at=47.2, place='Muqdisho, 1331', lines=[dict(text='Ganacsato taajiriin ah',at=47.8),dict(text='maro gaadha Masar',at=49.4,col='red')], sign='Ibn Battuta')]),
  dict(kind='film', start=57, shots=[('beach',57),('judge',59.5),('honour',61.7),('market',64.0)])])
