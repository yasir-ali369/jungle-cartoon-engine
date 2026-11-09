"""EP028 flock birds on the eagle body (kind 'eagle' with bird='goose'|'stork'|'swallow').

  goose   - Canada goose: grey-brown body, cream belly, long BLACK neck + head with a white chin strap, black beak.
            sp['aviator'] = True gives Captain Honk his leather flying cap + goggles (sp['acc_off'] windows take it off).
  stork   - white stork: white, black wing tips (sp['wingtip']), long orange-red beak, long red legs, long white neck.
  swallow - small barn swallow: glossy dark blue, rusty-orange face/throat, white belly, long forked tail.
Wings are drawn by characters.draw_wing (wing tips use sp['wingtip'] when given).
"""
import math
from .canvas import *

BIRDS2 = ('goose', 'stork', 'swallow')


def _neck(cv, sp, hx, hy, R, col):
    n = sp.get('neck', 0.0)
    if n > 0.01:
        cv.limb([(hx, hy + R * 0.5), (hx, hy + R * 0.85 + n + 0.08)], col, R * 0.72)


def head_bird2(cv, sp, p, hx, hy, R):
    from .characters import eyes, brows
    b = sp['bird']
    t = p['turn']
    back = p['back'] > 0.5
    fx = hx + t * R * 0.55
    if b == 'goose':
        blk = (40, 38, 42)
        _neck(cv, sp, hx, hy, R, blk)
        cv.ell(hx, hy, R * 0.9, R * 0.95, blk, OL, 0.02)
        cap = sp.get('aviator') and not any(a0 <= p['t'] < a1 for (a0, a1) in sp.get('acc_off', ()))
        if back:
            if cap:
                cv.ell(hx, hy - R * 0.35, R * 0.95, R * 0.7, (130, 82, 46), OL, 0.016)
            return
        # white chin strap (cheek patch)
        cv.ell(hx + t * R * 0.2, hy + R * 0.42, R * 0.62, R * 0.32, (252, 252, 250), None, 0)
        eyes(cv, sp, p, hx, hy - R * 0.08, R * 0.4, R * 0.25)
        if cap:
            # brown leather aviator cap with ear flaps + goggles pushed up on the forehead
            cv.poly([(hx - R * 0.95, hy - R * 0.25), (hx - R * 0.8, hy - R * 0.85), (hx, hy - R * 1.05), (hx + R * 0.8, hy - R * 0.85),
                     (hx + R * 0.95, hy - R * 0.25), (hx + R * 0.7, hy - R * 0.45), (hx - R * 0.7, hy - R * 0.45)],
                    (130, 82, 46), OL, 0.016)
            for s_ in (-1, 1):
                cv.ell(hx + s_ * R * 0.9, hy - R * 0.05, R * 0.18, R * 0.34, (120, 74, 40), OL, 0.012)
            cv.line([(hx - R * 0.85, hy - R * 0.62), (hx + R * 0.85, hy - R * 0.62)], (60, 50, 50), R * 0.1)
            for s_ in (-1, 1):
                gx = hx + s_ * R * 0.32 + t * R * 0.2
                cv.circ(gx, hy - R * 0.66, R * 0.24, (150, 200, 230), OL, 0.014, 14)
                cv.circ(gx - R * 0.06, hy - R * 0.72, R * 0.07, (250, 252, 255), None, 0, 8)
        brows(cv, sp, p, hx, hy - R * 0.4, R * 0.42, R * 0.22, col=(220, 220, 220))
        beak = (52, 50, 54)
        cv.poly([(fx - R * 0.3, hy + R * 0.16), (fx + R * 0.3, hy + R * 0.16), (fx + R * 0.2 + t * R * 0.25, hy + R * 0.62),
                 (fx - R * 0.2 + t * R * 0.25, hy + R * 0.62)], beak, OL, 0.012)
        cv.line([(fx - R * 0.22, hy + R * 0.38), (fx + R * 0.22, hy + R * 0.38)], (90, 88, 92), R * 0.04)
        if p['mouth'] in ('o', 'wow', 'grin', 'laugh', 'talk'):
            cv.poly([(fx - R * 0.18, hy + R * 0.42), (fx + R * 0.18, hy + R * 0.42), (fx + t * R * 0.2, hy + R * 0.7)], (170, 60, 70), OL, 0.008)
        return
    if b == 'stork':
        wh = (252, 252, 250)
        _neck(cv, sp, hx, hy, R, wh)
        cv.ell(hx, hy, R * 0.88, R * 0.92, wh, OL, 0.02)
        if back:
            return
        for s_ in (-1, 1):
            cv.circ(hx + s_ * R * 0.4 * (1 - 0.35 * abs(t)) + t * R * 0.24, hy - R * 0.1, R * 0.3, (40, 40, 44), None, 0, 14)
        eyes(cv, sp, p, hx, hy - R * 0.1, R * 0.4, R * 0.24)
        brows(cv, sp, p, hx, hy - R * 0.46, R * 0.4, R * 0.2)
        beak = (240, 96, 52)
        tip = fx + t * R * 0.9
        cv.poly([(fx - R * 0.2, hy + R * 0.18), (fx + R * 0.2, hy + R * 0.18), (tip + R * 0.04, hy + R * 1.3), (tip - R * 0.04, hy + R * 1.3)],
                beak, OL, 0.012)
        if p['mouth'] in ('o', 'wow', 'grin', 'laugh', 'talk'):
            cv.line([(fx, hy + R * 0.3), (tip, hy + R * 1.25)], (150, 40, 40), R * 0.05)
        return
    # swallow
    blu = sp['fur']
    cv.ell(hx, hy, R * 0.92, R * 0.95, blu, OL, 0.02)
    if back:
        return
    cv.ell(hx + t * R * 0.25, hy + R * 0.32, R * 0.62, R * 0.52, (226, 120, 70), None, 0)   # rusty face / throat
    eyes(cv, sp, p, hx, hy - R * 0.12, R * 0.4, R * 0.26)
    brows(cv, sp, p, hx, hy - R * 0.48, R * 0.4, R * 0.2)
    cv.poly([(fx - R * 0.14, hy + R * 0.12), (fx + R * 0.14, hy + R * 0.12), (fx + t * R * 0.2, hy + R * 0.4)], (40, 40, 46), OL, 0.01)
    if p['mouth'] in ('o', 'wow', 'grin', 'laugh', 'talk'):
        cv.poly([(fx - R * 0.1, hy + R * 0.3), (fx + R * 0.1, hy + R * 0.3), (fx, hy + R * 0.42)], (170, 60, 70), None, 0)


def tail_bird2(cv, sp, cx, hipY, wag):
    b = sp['bird']
    if b == 'goose':
        for j in range(5):
            a = math.pi * (0.32 + 0.09 * j)
            cv.ell(cx + math.cos(a) * 0.16, hipY - 0.02 + math.sin(a) * 0.1, 0.05, 0.12, (40, 38, 42), OL, 0.01, a - math.pi / 2)
        cv.ell(cx, hipY + 0.05, 0.14, 0.06, (250, 250, 248), None, 0)
    elif b == 'stork':
        for j in range(5):
            a = math.pi * (0.3 + 0.1 * j)
            cv.ell(cx + math.cos(a) * 0.17, hipY - 0.03 + math.sin(a) * 0.12, 0.055, 0.14, (250, 250, 248), OL, 0.01, a - math.pi / 2)
    else:
        sw = wag * 0.4
        for s_ in (-1, 1):
            cv.poly([(cx - 0.08, hipY - 0.06), (cx + 0.08, hipY - 0.06), (cx + s_ * 0.3 + sw, hipY + 0.5), (cx + s_ * 0.18 + sw, hipY + 0.34)],
                    shade(sp['fur'], 0.85), OL, 0.012)
