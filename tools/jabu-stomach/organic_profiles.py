"""Shared, convex organic apertures for visible skin and native collision."""
import math
import numpy as np

RING_SIZE = 32


def oval(floor, rx=50, ry=60):
    # Cut the bottom eight units off the ellipse to make a stable walking chord.
    height = ry - 8
    angle = math.asin(height / ry)
    arc = [(rx * math.cos(t), floor + height + ry * math.sin(t))
           for t in np.linspace(math.pi + angle, -angle, 29)]
    arc[0] = (arc[0][0], floor)
    arc[-1] = (arc[-1][0], floor)
    return arc + [tuple((1-t)*a+t*b for a,b in zip(arc[-1],arc[0]))
                  for t in (.25,.5,.75)]


def rear_profile():
    return oval(-320)


def clip_edge(poly, a, b, inside=True):
    output = []
    direction = -1 if inside else 1  # Profile is clockwise.
    def distance(p):
        return direction*((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]))
    for p,q in zip(poly,poly[1:]+poly[:1]):
        dp,dq = distance(p),distance(q)
        pin,qin = dp >= -1e-7,dq >= -1e-7
        if pin:
            output.append(p)
        if pin != qin:
            output.append(p+(q-p)*(dp/(dp-dq)))
    return output


def subtract_aperture(poly):
    remaining, outside = poly, []
    profile = rear_profile()
    # Do not slice a wall triangle along extensions of distant aperture edges.
    for a,b in zip(profile,profile[1:]+profile[:1]):
        distances=[(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]) for p in poly]
        if min(distances)>1e-6:
            return [poly]
    for a,b in zip(profile,profile[1:]+profile[:1]):
        if not remaining:
            break
        piece = clip_edge(remaining,a,b,False)
        if len(piece)>2:
            outside.append(piece)
        remaining = clip_edge(remaining,a,b,True)
    return outside


def aperture_distance(x,y):
    return max(0,math.hypot(x/50,(y+268)/60)-1.025)*50
