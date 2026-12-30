"""builds ONE paper scene of film.py and draws pictures of it. Called by run.py: python3 -m engine.stage <scene no> <stills|frames> ..."""
import sys, os, json, time
from . import film
def main():
    no = int(sys.argv[1]); mode = sys.argv[2]; w, h, spp = (int(x) for x in sys.argv[3:6]); F = film.load(); sc = F.scenes[no]
    from . import paper as P
    P.rnd.seed(no + 4); F.run_scene(sc, P); P.finish(sc.t0, sc.t1, sc.cut_in, sc.cut_out, h > w); W = os.path.join(film.PROJECT, 'work'); json.dump(P.EVENTS, open(f'{W}/events_{no}.json', 'w'))
    if mode == 'stills':
        for t in sys.argv[6].split(','): P.shot(float(t), f'{W}/{sys.argv[7]}/{float(t):07.2f}.jpg', w, h, spp)
        for n, t, q in P.cut_words(sc.t1): print(f'!  scene {no + 1}: the word "{n}" (from {t} s) is {q}% outside the picture while it has to be read: move the camera back or the word', flush=True)
    else:
        a, b, folder, end = int(sys.argv[6]), int(sys.argv[7]), sys.argv[8], float(sys.argv[9]); step = int(sys.argv[10]) if len(sys.argv) > 10 else 1
        for i in range(a, b, step):
            p = f'{W}/{folder}/{i:05d}.jpg'
            if os.path.exists(p): continue
            if time.time() > end: print('TIME', flush=True); return
            q = time.time(); P.shot(i / 24, p, w, h, spp)
            if i % 24 == 0: print(f'{i / 24:.0f} s ({time.time() - q:.1f} s a picture)', flush=True)
main()
