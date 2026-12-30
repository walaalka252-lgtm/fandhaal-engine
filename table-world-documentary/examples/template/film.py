# The plan of the film. Everything here is only a skeleton: replace ALL of it by the new story (references/film-spec.md).
# Write the design down first:
#   story in one sentence:
#   main person, known by (dress, hair, glasses or a red cloth):          place and year:
#   parts: table 0-?  film ?-?  table ?-?  film ?-? ...
#   papers used (each once):               surfaces, lights, map colours:
FILM=dict(
 title='TITLE OF THE STORY',        # decides the clouds, layouts and small things: always a new one
 tag='YEAR',                        # one short word
 srt='voice.srt', voice='voice.m4a',
 end=60.,                           # length of the voice + 1
 look='film',                       # colours of the 3D parts: film teal seventies bluenight amber dust bw
 skin='brown',                      # skin of the people: brown olive light, or white for porcelain statues
 parts=[
  dict(kind='table', start=0,       # surface=, light=, line=, props= are chosen by themselves when left out
   map=dict(box=(20,-10,60,25), names=[('NAME OF THE SEA',52,2,.8,'sea')]),
   stops=[
    dict(kind='map', at=2.5, route=[(45.3,2.0,3.6),(50.5,6.5),(44.0,11.5,8.)], marks=[('First place',45.3,2.0,3.8,'gold'),('Second place',44.0,11.5,8.,'red')]),
    dict(kind='note', at=11.4, lines=[dict(text='Name',at=11.6), dict(text='1900',at=12.8,by='pen',mark='under',size=1.2)])]),
  dict(kind='film', start=24., shots=[('scene_a',24.), ('scene_b',28.5), ('scene_c',32.)]),
  dict(kind='table', start=40.,
   stops=[dict(kind='letter', at=43.8, place='Place, year', lines=[dict(text='two or three words',at=44.2)], sign='Name', sign_at=46.)]),
  dict(kind='film', start=54., shots=[('scene_d',54.)])])
