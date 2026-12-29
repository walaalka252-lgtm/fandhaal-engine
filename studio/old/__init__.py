"""Parts of the drawn film of the old steamer: ticket, sea and sky, the bow, the ship from the side, ice, boats. use(W,H) sets the size of the picture first."""
from . import vp,ticket,sea,bow,ship,ice,boats,cut
def use(W,H):
    for m in (vp,ticket,sea,bow,ship,ice,boats,cut): m.W,m.H=W,H
