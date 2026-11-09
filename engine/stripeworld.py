"""Runaway-stripes kit (EP027 "The Tiger Whose Stripes Ran Away"). Imported at the end of props.py.

Elements:
  contest_stage(x, D, night=False, lit=t)   snowy wooden photo stage with a 'BEST STRIPES' banner, gold trophy on a stand,
                                     garland of little flags; night=True -> lanterns + fairy lights (lit from t)
  photo_camera(x, D, flash=[t, ...]) old box camera on a tripod with a cloth hood; flash = bright pop
  barber_pole(x, D, h=2.2)           spinning red-white barber pole (village barber shop)
  barber_chair(x, D)                 big red barber chair + mirror on a stand
  judges_table(x, D)                 small table with score cards
Items: runaway_stripe (black ribbon with tiny googly eyes, var = wiggle phase 0-7, +10 = flipped), stripe_patch (4 stolen
  stripes stuck on something, var 0 dark, 1 with an orange glow edge so they show on black-and-white zebra), stripe_net
  (butterfly net, var 1 = full of wiggling stripes), glue_pot, score_card (var = number 7..10), mirror_hand
"""
import math, random
from .canvas import *
from .world import proj, frame
from .props import element, ground_poly, glow_at, _win

SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
INK = (34, 26, 30)
GOLD = (250, 200, 70)


@element('contest_stage')
def el_contest_stage(e, t):
    night = e.get('night', False)
    lit = e.get('lit')

    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        W = e.get('w', 7.0)
        wood = (150, 100, 60) if not night else (110, 76, 52)
        # back wall + banner
        cv.poly([(-W / 2, -0.8), (W / 2, -0.8), (W / 2, -4.6), (-W / 2, -4.6)], (90, 60, 130) if not night else (60, 40, 96), OL, 0.05)
        for k in range(14):
            x = -W / 2 + 0.25 + k * (W - 0.5) / 13
            cv.poly([(x, -4.6), (x + 0.4, -4.6), (x + 0.2, -4.2)], [(230, 60, 70), (250, 200, 60), (80, 160, 230), (90, 190, 100)][k % 4], None, 0)
        cv.poly([(-2.6, -3.0), (2.6, -3.0), (2.6, -4.0), (-2.6, -4.0)], (250, 236, 200), OL, 0.04)
        cv.text(0, -3.5, 'BEST STRIPES', 0.55, (200, 60, 40), SANS)
        for k in range(9):
            x = -2.3 + k * 0.58
            cv.poly([(x, -3.08), (x + 0.12, -3.08), (x + 0.22, -3.92), (x + 0.1, -3.92)], INK, None, 0) if k % 2 else None
        # snow on the top edge
        cv.poly(ell_pts(0, -4.6, W / 2 + 0.1, 0.3, 0, 24, math.pi, 2 * math.pi), (250, 252, 255), OL, 0.02)
        # platform
        cv.poly([(-W / 2 - 0.2, 0.05), (W / 2 + 0.2, 0.05), (W / 2 + 0.2, -0.8), (-W / 2 - 0.2, -0.8)], wood, OL, 0.05)
        for k in range(5):
            cv.line([(-W / 2, -0.16 * (k + 1)), (W / 2, -0.16 * (k + 1))], shade(wood, 0.85), 0.03)
        cv.poly(ell_pts(-W / 4, -0.8, W / 3.5, 0.12, 0, 16, math.pi, 2 * math.pi), (250, 252, 255), None, 0)
        # trophy on a stand (right)
        cv.poly([(W / 2 - 1.3, -0.8), (W / 2 - 0.5, -0.8), (W / 2 - 0.6, -1.7), (W / 2 - 1.2, -1.7)], (240, 236, 230), OL, 0.03)
        tx, ty = W / 2 - 0.9, -1.7
        cv.poly([(tx - 0.2, ty), (tx + 0.2, ty), (tx + 0.12, ty - 0.12), (tx - 0.12, ty - 0.12)], GOLD, OL, 0.02)
        cv.line([(tx, ty - 0.12), (tx, ty - 0.35)], GOLD, 0.06)
        cv.poly(ell_pts(tx, ty - 0.6, 0.32, 0.3, 0, 18, 0, math.pi) + [(tx + 0.32, ty - 0.75), (tx - 0.32, ty - 0.75)], GOLD, OL, 0.02)
        for s_ in (-1, 1):
            cv.circ(tx + s_ * 0.38, ty - 0.58, 0.12, None, GOLD, 0.05, 12)
        sp_ = 0.5 + 0.5 * math.sin(t * 3)
        cv.circ(tx - 0.12, ty - 0.66, 0.04 + 0.03 * sp_, (255, 255, 230), None, 0, 6)
        if night:
            on = lit is None or t >= lit
            for k in range(16):
                x = -W / 2 + k * W / 15
                y = -4.75 - 0.25 * math.sin(k * 0.4)
                c = [(255, 220, 120), (255, 150, 150), (150, 220, 255)][k % 3]
                cv.circ(x, y, 0.08, c if on else shade(c, 0.4), None, 0, 6)
                if on and (k + int(t * 3)) % 3 == 0:
                    glow_at(cv, g, x, y, 0.15, c)
            for s_ in (-1, 1):
                cv.line([(s_ * (W / 2 + 0.6), 0), (s_ * (W / 2 + 0.6), -2.6)], (90, 70, 50), 0.08)
                cv.poly([(s_ * (W / 2 + 0.6) - 0.22, -2.6), (s_ * (W / 2 + 0.6) + 0.22, -2.6), (s_ * (W / 2 + 0.6) + 0.18, -3.1),
                         (s_ * (W / 2 + 0.6) - 0.18, -3.1)], (255, 214, 120) if on else (150, 120, 80), OL, 0.03)
                if on:
                    glow_at(cv, g, s_ * (W / 2 + 0.6), -2.85, 0.3, (255, 200, 120))
        cv.pop()
    return [('stand', e['D'], fn)]


@element('photo_camera')
def el_photo_camera(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        for s_ in (-1, 0, 1):
            cv.line([(0, -1.2), (s_ * 0.45, 0.0)], (110, 80, 50), 0.05)
        cv.poly([(-0.35, -1.2), (0.35, -1.2), (0.35, -1.75), (-0.35, -1.75)], (60, 50, 50), OL, 0.03)
        cv.poly([(0.35, -1.35), (0.6, -1.4), (0.6, -1.6), (0.35, -1.62)], (50, 40, 40), OL, 0.02)
        cv.circ(0.62, -1.5, 0.09, (120, 160, 200), OL, 0.02, 10)
        cv.poly([(-0.35, -1.75), (0.0, -1.75), (-0.15, -1.2), (-0.55, -1.0)], (30, 30, 40), None, 0)
        for tf in e.get('flash', []):
            if tf <= t < tf + 0.25:
                u = 1 - (t - tf) / 0.25
                cv.circ(0.1, -1.95, 0.25 * u + 0.1, (255, 255, 240), None, 0, 12)
                glow_at(cv, g, 0.1, -1.95, 2.0 * u, (255, 255, 255))
        cv.line([(0.0, -1.75), (0.1, -1.95)], (80, 80, 80), 0.03)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('barber_pole')
def el_barber_pole(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        h = e.get('h', 2.2)
        cv.poly([(-0.18, -0.2), (0.18, -0.2), (0.18, -h), (-0.18, -h)], (250, 250, 250), OL, 0.03)
        off = (t * 0.6) % 0.5
        for k in range(-1, int(h / 0.25) + 2):
            y0 = -0.2 - k * 0.25 - off
            pts = [(-0.18, y0), (0.18, y0 - 0.18), (0.18, y0 - 0.28), (-0.18, y0 - 0.1)]
            pts = [(x, max(-h, min(-0.2, y))) for (x, y) in pts]
            cv.poly(pts, (220, 50, 60) if k % 2 == 0 else (60, 100, 210), None, 0)
        cv.poly(ell_pts(0, -h, 0.24, 0.18, 0, 16, math.pi, 2 * math.pi) + [(0.24, -h), (-0.24, -h)], (220, 220, 230), OL, 0.02)
        cv.poly([(-0.24, -0.2), (0.24, -0.2), (0.24, 0.05), (-0.24, 0.05)], (220, 220, 230), OL, 0.02)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('barber_chair')
def el_barber_chair(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.line([(0, 0), (0, -0.45)], (160, 160, 170), 0.12)
        cv.ell(0, 0, 0.5, 0.08, (140, 140, 150), OL, 0.02)
        cv.poly([(-0.55, -0.45), (0.55, -0.45), (0.55, -0.7), (-0.55, -0.7)], (200, 40, 50), OL, 0.03)
        cv.poly([(-0.55, -0.7), (-0.3, -0.7), (-0.3, -1.6), (-0.55, -1.6)], (200, 40, 50), OL, 0.03)
        cv.poly([(0.3, -0.7), (0.55, -0.7), (0.55, -1.6), (0.3, -1.6)], (200, 40, 50), OL, 0.03)
        cv.poly([(-0.3, -1.3), (0.3, -1.3), (0.3, -1.65), (-0.3, -1.65)], (200, 40, 50), OL, 0.03)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('judges_table')
def el_judges_table(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.poly([(-1.4, -0.75), (1.4, -0.75), (1.4, -0.9), (-1.4, -0.9)], (130, 90, 60), OL, 0.03)
        cv.poly([(-1.4, -0.75), (1.4, -0.75), (1.3, 0.0), (-1.3, 0.0)], (220, 60, 80), OL, 0.03)
        cv.text(0, -0.4, 'JUDGES', 0.3, (255, 240, 200), SANS)
        cv.pop()
    return [('stand', e['D'], fn)]


# =============================================================== items
STRIPE_ITEMS = ['runaway_stripe', 'stripe_patch', 'stripe_net', 'glue_pot', 'score_card', 'mirror_hand']


def draw_runaway_stripe(cv, var=0, s=1.0):
    """one escaped stripe: a black wiggly ribbon with two tiny googly eyes, ~0.6 m long"""
    ph = (var % 10) * 0.8
    flip = -1 if (var // 10) % 2 else 1
    cv.push(); cv.sc(flip * s, s)
    top, bot = [], []
    for k in range(11):
        u = k / 10
        x = -0.3 + u * 0.6
        y = math.sin(u * 5 + ph) * 0.05 - 0.15
        w = 0.05 * math.sin(u * math.pi) + 0.012
        top.append((x, y - w))
        bot.append((x, y + w))
    cv.poly(top + bot[::-1], INK, None, 0)
    hx, hy = 0.22, math.sin(0.86 * 5 + ph) * 0.05 - 0.15
    for d in (-0.035, 0.035):
        cv.circ(hx + d, hy - 0.04, 0.03, (255, 255, 255), INK, 0.006, 8)
        cv.circ(hx + d + 0.008, hy - 0.04, 0.012, INK, None, 0, 6)
    cv.pop()


def draw_stripe_item(cv, kind, var=0):
    if '#' in kind:
        kind, v = kind.split('#')
        var = int(v)
    if kind == 'runaway_stripe':
        draw_runaway_stripe(cv, var)
    elif kind == 'stripe_patch':
        for k in range(4):
            cv.push(); cv.tr(-0.05 + 0.03 * (k % 2), -0.1 - k * 0.18); cv.rot(0.25 * (1 if k % 2 else -1))
            if var % 10 == 1:
                cv.push(); cv.sc(1.1, 1.6)
                draw_runaway_stripe(cv, k * 2 + 1)
                cv.pop()
            draw_runaway_stripe(cv, k * 2)
            cv.pop()
    elif kind == 'stripe_net':
        cv.line([(0, 0), (0, -0.9)], (150, 100, 60), 0.04)
        cv.poly(ell_pts(0, -1.1, 0.22, 0.2, 0, 18), None, (90, 90, 100), 0.025)
        pts = ell_pts(0, -1.1, 0.22, 0.2, 0, 14, 0, math.pi) + [(0.05, -0.62)]
        cv.poly(pts, (240, 240, 250), (150, 150, 160), 0.01)
        if var == 1:
            for k in range(3):
                cv.push(); cv.tr(-0.02 + 0.05 * k, -0.8 - 0.07 * k); cv.sc(0.45); draw_runaway_stripe(cv, k * 3); cv.pop()
    elif kind == 'glue_pot':
        cv.poly([(-0.1, 0.0), (0.1, 0.0), (0.12, -0.2), (-0.12, -0.2)], (250, 250, 240), OL, 0.01)
        cv.poly([(-0.13, -0.2), (0.13, -0.2), (0.13, -0.24), (-0.13, -0.24)], (80, 160, 230), OL, 0.008)
        cv.text(0, -0.1, 'GLUE', 0.06, (60, 60, 60), SANS)
    elif kind == 'score_card':
        cv.line([(0, 0), (0, -0.3)], (150, 100, 60), 0.02)
        cv.poly([(-0.15, -0.3), (0.15, -0.3), (0.15, -0.55), (-0.15, -0.55)], (255, 255, 255), OL, 0.01)
        cv.text(0, -0.425, str(var if var else 10), 0.16, (220, 50, 60), SANS)
    elif kind == 'mirror_hand':
        cv.line([(0, 0), (0, -0.15)], (150, 100, 60), 0.03)
        cv.circ(0, -0.28, 0.13, (200, 230, 250), (150, 100, 60), 0.025, 16)
        cv.line([(-0.05, -0.32), (0.04, -0.24)], (255, 255, 255), 0.015)
