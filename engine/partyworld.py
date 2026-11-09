"""New Year party tower kit (EP026 "Who Stole the Glitter Ball?"): a colourful celebration tower in a night-time jungle
city, every floor a different room, a lift that opens on every floor, the golden glitter ball and the magpie's nest on the
roof. Imported at the end of props.py. No year is written anywhere (owner's wish) - only 'HAPPY NEW YEAR'.

Elements:
  party_tower(x, D, scale=1, party_floor=4, beams=True)  the tower seen from outside at night: 7 floors of glowing windows,
                                     neon HAPPY NEW YEAR sign, balloons, light garlands, sweeping roof spotlights, party
                                     silhouettes in the big window of party_floor. tower_window(e, floor) -> (x, D, h) of it
  room_wall(D=12, theme, clock=(t0, t1, m0, m1), dark=[(t0, t1)])   the back wall of a floor (fills the frame).
         theme: ballroom | lobby | kitchen | pool | arcade | disco. ballroom has 2 night windows with fireworks and the big
         countdown screen (shows 11:mm from clock); dark = lights out (everything black-blue)
  lift(x, D, open=[(t0, t1)], label='4')   lift in the wall: lit cabin behind (D+0.45), sliding doors in front (D-0.25) -
                                     characters at D are INSIDE the lift (hidden when the doors are shut), floor sign above
  chandelier(x, D, h)                gold chandelier hanging from the ceiling (crystal drops, candles)
  ball_hook(x, D, h, until=t)        the GOLDEN GLITTER BALL hanging on a chain (sparkles + light dots) until t (then empty hook)
  dj_booth(x, D)                     DJ desk with 2 turntables (spinning), speakers, neon front
  photo_booth(x, D, flash=[t, ...])  photo booth frame with a curtain + camera flash
  big_cake(x, D, bite=True)          giant 3-tier party cake on a table (bite = beak-shaped bite + glitter)
  pool(x0, x1, D0, D1)               indoor pool (decal) - water with ripples, ladder; nobody walks on it (characters swim)
  ball_pit(x, D, w, d)               ball pit full of colourful balls; front wall at D (things/characters behind are 'in' it)
  arcade_row(x, D, n)                arcade cabinets with blinking screens
  claw_machine(x, D, grab=(t0, t1))  claw machine; the claw goes down and up in the grab window
  disco_floor(x0, x1, D0, D1)        flashing coloured dance floor tiles (decal) + light beams from above
  glitter_prints(pts=[(x, D), ...])  sparkly bird footprints on the floor (decal)
  revolving_door(x, D, spin=[(t0, t1, speed)])   glass revolving door (lobby) - wings turn
  reception(x, D)                    lobby desk with a bell and a LOBBY sign
  magpie_nest(x, D, h, ball=t_end, sad=True)   big twig nest on a water tank, full of shiny things (spoons, keys, caps,
                                     foil) - the glitter ball sits in it until t_end
  roof_rail(D)                       rooftop railing with lights (front of the city below)
  drop_pole(x, D, h, ball=(t_on, t_drop0, t_drop1), sign=t)   the ball-drop pole on the roof: ball at the top from t_on, slides
                                     down from t_drop0 to t_drop1; the HAPPY NEW YEAR sign under it lights up at `sign`
  count_screen(x, D, h, start=t, n=10)   big screen: 10, 9, ... 1 (one per second from start), then HAPPY NEW YEAR!
  party_poster(x, D, h, magpie=t)    party invite poster with the guests' faces - no magpie... until t (her face is added)
Items: glitter_ball, party_horn (var 0 rolled, 1 blown out; +10*k colour), noodle_bowl, detective_hat, shiny_feather,
  swim_ring (var colour), shiny_pile, marker, confetti_popper, cake_face (cake on a face)
"""
import math, random
from .canvas import *
from .world import proj, frame, LEAF, H0, CAM
from .props import element, ground_poly, glow_at, _win

SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
NEON = [(255, 80, 160), (80, 220, 255), (255, 220, 60), (140, 255, 120), (190, 110, 255), (255, 140, 60)]
GOLD = (250, 200, 70)


def _dark(e, t):
    return _win(t, e.get('dark')) is not None


def draw_glitter_ball(cv, r=0.5, t=0.0, glow=None, lit=True):
    """golden mirror ball centred at (0, 0)"""
    cv.circ(0, 0, r, (214, 164, 50), OL, r * 0.06, 28)
    for i in range(-3, 4):
        y = i * r * 0.27
        w = math.sqrt(max(0.0, 1 - (y / r) ** 2)) * r
        cv.line([(-w, y), (w, y)], (170, 124, 30), r * 0.025)
    for j in range(-3, 4):
        x = j * r * 0.27 + math.sin(t * 1.5) * r * 0.1
        h = math.sqrt(max(0.0, 1 - (x / r) ** 2)) * r
        cv.line([(x, -h), (x, h)], (170, 124, 30), r * 0.025)
    for k in range(9):
        a = k * 2.3 + t * 2.0
        rr = r * (0.3 + 0.6 * ((k * 37) % 10) / 10)
        x, y = math.cos(a) * rr, math.sin(a) * rr * 0.9
        b = 0.5 + 0.5 * math.sin(t * 6 + k)
        if b > 0.4:
            cv.circ(x, y, r * 0.07 * b, (255, 250, 220), None, 0, 6)
    cv.ell(-r * 0.35, -r * 0.4, r * 0.25, r * 0.15, (255, 240, 180), None, 0, -0.5)
    if lit and glow is not None:
        glow_at(cv, glow, 0, 0, (r * 1.6) * 0.22, (255, 220, 120))


# =============================================================== outside
def tower_window(e, floor):
    s = e.get('scale', 1.0)
    return (e['x'], e['D'] - 0.6, (2.5 + floor * 5.0 + 2.2) * s)


@element('party_tower')
def el_party_tower(e, t):
    s = e.get('scale', 1.0)
    pf = e.get('party_floor', 4)
    rng = random.Random(e['seed'])
    wins = [[rng.random() for _ in range(6)] for _ in range(8)]

    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.sc(s)
        W = 13.0
        nf = 7
        top = -(2.5 + nf * 5.0)
        # body
        cv.poly([(-W / 2, 0.3), (W / 2, 0.3), (W / 2, top), (-W / 2, top)], (70, 52, 120), OL, 0.12)
        for k in range(nf + 1):
            y = -2.5 - k * 5.0
            cv.line([(-W / 2, y), (W / 2, y)], (100, 80, 170), 0.18)
        # side colour stripes
        for sx in (-1, 1):
            cv.poly([(sx * W / 2, 0.3), (sx * (W / 2 - 0.7), 0.3), (sx * (W / 2 - 0.7), top), (sx * W / 2, top)], (110, 70, 190), None, 0)
        # windows
        for f in range(nf):
            y0 = -2.5 - f * 5.0
            if f == pf:
                # the big party window: warm light + dancing silhouettes + a glitter ball
                cv.poly([(-5.4, y0 - 0.6), (5.4, y0 - 0.6), (5.4, y0 - 4.4), (-5.4, y0 - 4.4)], (255, 200, 120), OL, 0.08)
                cv.poly([(-5.4, y0 - 0.6), (5.4, y0 - 0.6), (5.4, y0 - 1.2), (-5.4, y0 - 1.2)], (250, 150, 200), None, 0)
                for k in range(7):
                    x = -4.6 + k * 1.5
                    b = abs(math.sin(t * 5 + k)) * 0.35
                    cv.ell(x, y0 - 1.6 - b, 0.42, 0.8, (110, 60, 120), None, 0)
                    cv.circ(x, y0 - 2.7 - b, 0.36, (110, 60, 120), None, 0, 10)
                    cv.line([(x - 0.3, y0 - 2.0 - b), (x - 0.7, y0 - 2.9 - b + 0.4 * math.sin(t * 6 + k))], (110, 60, 120), 0.14)
                cv.push(); cv.tr(0, y0 - 3.7); draw_glitter_ball(cv, 0.45, t, g); cv.pop()
                glow_at(cv, g, 0, y0 - 2.5, (4.5) * 0.22, (255, 190, 120))
                continue
            for c in range(6):
                x = -5.2 + c * 2.05
                v = wins[f][c]
                col = NEON[(c + f) % 6] if v > 0.55 else ((255, 226, 150) if v > 0.2 else (60, 50, 100))
                if v > 0.55 and math.sin(t * (1.5 + v * 2) + c) > 0.6:
                    col = shade(col, 1.15)
                cv.poly([(x, y0 - 1.0), (x + 1.4, y0 - 1.0), (x + 1.4, y0 - 3.8), (x, y0 - 3.8)], col, OL, 0.05)
                cv.line([(x + 0.7, y0 - 1.0), (x + 0.7, y0 - 3.8)], shade(col, 0.75), 0.06)
        # dome + antenna + star
        cv.poly(ell_pts(0, top, W / 2, 3.6, 0, 30, math.pi, 2 * math.pi), (150, 80, 200), OL, 0.12)
        for k in range(6):
            a = math.pi + math.pi * (k + 0.5) / 6
            cv.circ(math.cos(a) * W * 0.36, top + math.sin(a) * 2.4, 0.25, NEON[k], None, 0, 8)
        cv.line([(0, top - 3.6), (0, top - 7.0)], (200, 200, 220), 0.15)
        st = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5 + t * 0.6
            r = 1.0 if i % 2 == 0 else 0.45
            st.append((math.cos(a) * r, top - 7.4 + math.sin(a) * r))
        cv.poly(st, GOLD, OL, 0.06)
        glow_at(cv, g, 0, top - 7.4, (2.0) * 0.22, (255, 220, 120))
        # neon sign across the front
        sy = -2.5 - 1 * 5.0 + 0.2
        cv.poly([(-6.2, sy), (6.2, sy), (6.2, sy - 2.1), (-6.2, sy - 2.1)], (40, 20, 70), OL, 0.08)
        blink = 0.5 + 0.5 * math.sin(t * 4)
        cv.text(0, sy - 1.05, 'HAPPY NEW YEAR', 1.15, NEON[int(t * 2) % 6] if blink > 0.2 else NEON[0], SANS)
        glow_at(cv, g, 0, sy - 1.05, (5.0) * 0.22, (255, 120, 200))
        # entrance
        cv.poly([(-1.8, 0.3), (1.8, 0.3), (1.8, -2.3), (-1.8, -2.3)], (255, 220, 150), OL, 0.06)
        cv.poly([(-2.6, -2.3), (2.6, -2.3), (2.2, -3.0), (-2.2, -3.0)], (230, 60, 90), OL, 0.05)
        # light garlands from the dome down the sides
        for sx in (-1, 1):
            for k in range(26):
                u = k / 25
                x = sx * (W / 2 + 0.1)
                y = top + u * (-top - 0.5)
                c = NEON[k % 6]
                on = math.sin(t * 5 + k * 0.7) > -0.3
                cv.circ(x, y, 0.14, c if on else shade(c, 0.5), None, 0, 6)
        # balloon bunches
        for (bx, by) in ((-W / 2 - 0.4, -3.5), (W / 2 + 0.4, -3.0)):
            for k in range(5):
                c = NEON[(k + int(bx)) % 6]
                ox, oy = (k - 2) * 0.45, -k % 2 * 0.5 - 1.0 + math.sin(t * 2 + k) * 0.1
                cv.line([(bx, by), (bx + ox, by + oy)], (230, 230, 230), 0.03)
                cv.ell(bx + ox, by + oy - 0.4, 0.38, 0.48, c, OL, 0.03)
        cv.pop()
        # spotlight beams from the roof
        if e.get('beams', True):
            for k in range(3):
                a = -math.pi / 2 + 0.55 * math.sin(t * 0.7 + k * 2.1)
                b0 = proj(e['x'] + (k - 1) * 3 * s, e['D'] + 0.2, (-top + 2.0) * s)
                b1 = proj(e['x'] + (k - 1) * 3 * s + math.cos(a) * 60, e['D'] + 0.2, (-top + 2.0) * s - math.sin(a) * 60)
                cv.line([(b0[0], b0[1]), (b1[0], b1[1])], mix(NEON[k], (40, 30, 80), 0.55), max(2.0, b0[2] * 0.5))
                cv.line([(b0[0], b0[1]), (b1[0], b1[1])], mix(NEON[k], (255, 255, 255), 0.4), max(1.0, b0[2] * 0.12))
    return [('stand', e['D'], fn)]


# =============================================================== inside: the back wall of each floor
THEMES = {
    'ballroom': dict(wall=(92, 46, 132), trim=GOLD, base=(60, 30, 90)),
    'lobby':    dict(wall=(236, 222, 200), trim=(180, 150, 100), base=(150, 120, 90)),
    'kitchen':  dict(wall=(200, 236, 232), trim=(80, 160, 160), base=(110, 160, 160)),
    'pool':     dict(wall=(120, 190, 240), trim=(250, 250, 250), base=(60, 120, 190)),
    'arcade':   dict(wall=(30, 30, 80), trim=(80, 220, 255), base=(20, 20, 50)),
    'disco':    dict(wall=(26, 16, 46), trim=(255, 80, 200), base=(14, 8, 26)),
}


def _clock_text(e, t):
    c = e.get('clock')
    if not c:
        return '11:50'
    t0, t1, m0, m1 = c
    m = int(lerp(m0, m1, clamp((t - t0) / max(1e-6, t1 - t0))))
    return '11:%02d' % min(59, m)


@element('room_wall')
def el_room_wall(e, t):
    D = e.get('D', 12.0)
    th = e.get('theme', 'ballroom')
    T = THEMES[th]
    rng = random.Random(e['seed'])
    dark = _dark(e, t)

    def fn(cv, g):
        frame(cv, 0.0, D)
        wall = T['wall'] if not dark else (16, 14, 30)
        cv.poly([(-60, -40), (60, -40), (60, 0.5), (-60, 0.5)], wall, None, 0)
        if dark:
            cv.pop()
            return
        cv.poly([(-60, -0.0), (60, -0.0), (60, -0.6), (-60, -0.6)], T['base'], None, 0)
        cv.line([(-60, -0.6), (60, -0.6)], T['trim'], 0.08)
        if th == 'ballroom':
            for k in range(-6, 7):
                x = k * 6.0
                cv.poly([(x - 0.3, 0), (x + 0.3, 0), (x + 0.3, -14), (x - 0.3, -14)], (120, 70, 160), None, 0)
                cv.line([(x - 0.3, -14), (x + 0.3, -14)], GOLD, 0.12)
            # two tall night windows with fireworks
            for wx in (-9.0, 9.0):
                cv.poly([(wx - 2.2, -1.2), (wx + 2.2, -1.2), (wx + 2.2, -7.5)] + ell_pts(wx, -7.5, 2.2, 1.6, 0, 16, 0, -math.pi)[1:] + [(wx - 2.2, -7.5)],
                        (24, 30, 80), GOLD, 0.12)
                for k in range(3):
                    ph = (t * 0.6 + k * 0.37 + wx * 0.1) % 1.0
                    cx, cy = wx - 1.2 + k * 1.2, -6.0 - k * 0.6
                    rr = 0.2 + ph * 1.0
                    for j in range(10):
                        a = j * math.pi / 5
                        cv.circ(cx + math.cos(a) * rr, cy + math.sin(a) * rr, 0.07 * (1 - ph) + 0.02, NEON[(k + j) % 6], None, 0, 6)
                for k in range(6):
                    cv.poly([(wx - 2.2 + k * 0.8, -1.2), (wx - 2.0 + k * 0.8, -1.2), (wx - 1.6 + k * 0.8, -2.4), (wx - 1.8 + k * 0.8, -2.4)],
                            (60, 70, 150), None, 0)
            # countdown screen
            sx = e.get('screen_x', 0.0)
            cv.poly([(sx - 2.6, -5.2), (sx + 2.6, -5.2), (sx + 2.6, -8.4), (sx - 2.6, -8.4)], (20, 20, 30), GOLD, 0.12)
            cv.text(sx, -7.6, 'MIDNIGHT IN', 0.42, (255, 220, 120), SANS)
            cv.text(sx, -6.3, _clock_text(e, t), 1.2, (120, 240, 255), SANS)
            glow_at(cv, g, sx, -6.6, (2.4) * 0.1, (120, 220, 255))
            # bunting
            for k in range(30):
                x = -15 + k * 1.0
                y = -9.6 + 0.4 * math.sin(k * 0.6)
                cv.poly([(x, y), (x + 0.9, y), (x + 0.45, y + 0.7)], NEON[k % 6], None, 0)
        elif th == 'lobby':
            for k in range(-10, 11):
                cv.line([(k * 3.0, 0), (k * 3.0, -12)], (220, 204, 180), 0.08)
            for (x, h) in ((-12.0, -6.0), (12.0, -6.0)):
                cv.circ(x, h, 0.9, (250, 250, 240), (150, 120, 80), 0.1, 24)
                cv.line([(x, h), (x, h - 0.6)], (40, 40, 40), 0.07)
                cv.line([(x, h), (x + 0.45, h)], (40, 40, 40), 0.07)
            cv.text(0, -5.4, 'CELEBRATION TOWER', 0.75, (170, 130, 60), SANS)
        elif th == 'kitchen':
            for r in range(16):
                for c in range(-30, 30):
                    x, y = c * 0.8, -r * 0.8
                    if (r + c) % 2:
                        cv.poly([(x, y), (x + 0.78, y), (x + 0.78, y - 0.78), (x, y - 0.78)], (180, 226, 222), None, 0)
            for k in range(-3, 4):
                x = k * 5.0
                cv.poly([(x - 1.6, 0), (x + 1.6, 0), (x + 1.6, -2.2), (x - 1.6, -2.2)], (200, 200, 210), OL, 0.05)
                cv.poly([(x - 1.2, -0.3), (x + 1.2, -0.3), (x + 1.2, -1.6), (x - 1.2, -1.6)], (40, 40, 50), OL, 0.04)
                cv.poly([(x - 1.0, -0.5), (x + 1.0, -0.5), (x + 1.0, -1.4), (x - 1.0, -1.4)], (255, 140, 60), None, 0)
                for j in range(3):
                    cv.circ(x - 0.9 + j * 0.9, -2.5, 0.25, (60, 60, 70), OL, 0.03, 10)
                cv.line([(x - 2.2, -4.6), (x + 2.2, -4.6)], (150, 100, 60), 0.12)
                for j in range(4):
                    cv.ell(x - 1.5 + j, -5.0, 0.35, 0.35, NEON[(j + k) % 6], OL, 0.03)
        elif th == 'pool':
            for r in range(20):
                for c in range(-40, 40):
                    if (r * 3 + c) % 5 == 0:
                        x, y = c * 0.6, -r * 0.6
                        cv.poly([(x, y), (x + 0.58, y), (x + 0.58, y - 0.58), (x, y - 0.58)], (150, 210, 250), None, 0)
            for wx in (-8.0, 0.0, 8.0):
                cv.poly([(wx - 2.6, -2.0), (wx + 2.6, -2.0), (wx + 2.6, -8.0), (wx - 2.6, -8.0)], (24, 30, 80), (250, 250, 250), 0.12)
                for k in range(5):
                    cv.poly([(wx - 2.4 + k, -2.0), (wx - 1.8 + k, -2.0), (wx - 1.8 + k, -2.0 - 1.0 - (k * 7 % 3)), (wx - 2.4 + k, -2.0 - 1.0 - (k * 7 % 3))],
                            (60, 60, 120), None, 0)
                    cv.circ(wx - 2.1 + k, -2.6 - (k * 7 % 3) * 0.5, 0.06, (255, 230, 140), None, 0, 6)
                cv.circ(wx + 1.6, -6.8, 0.4, (250, 250, 220), None, 0, 14)
        elif th == 'arcade':
            for k in range(14):
                x = -20 + k * 3.1
                c = NEON[k % 6]
                y = -3.6 - (k % 3) * 0.6
                on = math.sin(t * 3 + k) > -0.2
                cv.circ(x, y, 0.45, c if on else shade(c, 0.4), None, 0, 5 if k % 2 else 12)
                if on:
                    glow_at(cv, g, x, y, (0.8) * 0.22, c)
            cv.text(0, -5.8, 'ARCADE', 1.2, NEON[int(t * 3) % 6], SANS)
            glow_at(cv, g, 0, -5.8, (3.0) * 0.22, (255, 80, 200))
        elif th == 'disco':
            for r in range(14):
                for c in range(-40, 40):
                    x, y = c * 0.7, -r * 0.7 - 1.0
                    v = (r * 7 + c * 3 + int(t * 6)) % 9
                    if v < 2:
                        cv.poly([(x, y), (x + 0.66, y), (x + 0.66, y - 0.66), (x, y - 0.66)], shade(NEON[v * 3 % 6], 0.55), None, 0)
            cv.text(0, -5.6, 'DANCE CLUB', 1.1, NEON[int(t * 4) % 6], SANS)
            glow_at(cv, g, 0, -5.6, (3.0) * 0.22, NEON[int(t * 4) % 6])
            # roof stairs door (roof_open = the door bursts open at t: dark doorway with stairs)
            rx = e.get('roof_x', 10.3)
            ro = e.get('roof_open')
            if ro is not None and t >= ro:
                cv.poly([(rx - 1.3, 0.0), (rx + 1.3, 0.0), (rx + 1.3, -3.6), (rx - 1.3, -3.6)], (20, 14, 20), OL, 0.06)
                for k in range(6):
                    cv.line([(rx - 1.1, -0.3 - k * 0.55), (rx + 1.1, -0.3 - k * 0.55)], (90, 70, 60), 0.1)
                cv.poly([(rx - 1.3, 0.0), (rx - 2.3, 0.2), (rx - 2.3, -3.4), (rx - 1.3, -3.6)], (60, 40, 30), OL, 0.06)
            else:
                cv.poly([(rx - 1.3, 0.0), (rx + 1.3, 0.0), (rx + 1.3, -3.6), (rx - 1.3, -3.6)], (60, 40, 30), OL, 0.06)
                for k in range(5):
                    cv.line([(rx - 1.1, -0.4 - k * 0.65), (rx + 1.1, -0.4 - k * 0.65)], (80, 56, 40), 0.06)
                cv.circ(rx + 0.9, -1.6, 0.1, GOLD, OL, 0.02, 8)
            cv.text(rx, -4.1, 'ROOF', 0.5, (140, 255, 140), SANS)
        cv.pop()
    return [('decal', 120.0, fn)]


# =============================================================== lift
@element('lift')
def el_lift(e, t):
    D = e['D']
    x = e['x']
    W = e.get('w', 2.6)

    def u_open(tt):
        for (a, b) in e.get('open', []):
            if a <= tt < b:
                return clamp((tt - a) / 0.6) * clamp((b - tt) / 0.6)
        return 0.0

    def back(cv, g):
        frame(cv, x, D + 0.45)
        cv.poly([(-W / 2, 0.05), (W / 2, 0.05), (W / 2, -3.2), (-W / 2, -3.2)], (250, 236, 200), OL, 0.04)
        cv.poly([(-W / 2 + 0.2, -0.0), (W / 2 - 0.2, -0.0), (W / 2 - 0.2, -2.9), (-W / 2 + 0.2, -2.9)], (236, 214, 170), None, 0)
        cv.line([(-W / 2 + 0.2, -1.1), (W / 2 - 0.2, -1.1)], (200, 170, 110), 0.06)
        cv.pop()

    def front(cv, g):
        frame(cv, x, D - 0.25)
        u = u_open(t)
        fr = (190, 190, 205)
        # frame + floor sign
        cv.poly([(-W / 2 - 0.35, 0.05), (W / 2 + 0.35, 0.05), (W / 2 + 0.35, -3.5), (-W / 2 - 0.35, -3.5)], None, fr, 0.25)
        cv.poly([(-0.6, -3.65), (0.6, -3.65), (0.6, -4.35), (-0.6, -4.35)], (20, 20, 30), OL, 0.04)
        cv.text(0, -4.0, str(e.get('label', '4')), 0.5, (255, 110, 80), SANS)
        ar = e.get('arrow')
        if ar:
            cv.text(0.95, -4.0, '^' if ar > 0 else 'v', 0.45, (255, 110, 80), SANS)
        # two doors slide apart
        dw = W / 2 * (1 - u)
        for s_ in (-1, 1):
            x0 = s_ * (W / 2)
            x1 = s_ * (W / 2 - dw)
            if dw > 0.02:
                cv.poly([(x0, 0.05), (x1, 0.05), (x1, -3.2), (x0, -3.2)], (176, 180, 196), OL, 0.04)
                cv.line([(lerp(x0, x1, 0.5), -0.3), (lerp(x0, x1, 0.5), -2.9)], (210, 214, 226), 0.05)
        # call button
        cv.circ(W / 2 + 0.7, -1.4, 0.12, (255, 200, 80) if u > 0 else (120, 120, 130), OL, 0.02, 10)
        cv.pop()
    return [('stand', D + 0.45, back), ('stand', D - 0.25, front)]


# =============================================================== party props
@element('chandelier')
def el_chandelier(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        h = e.get('h', 6.0)
        sw = math.sin(t * 1.4) * 0.03
        cv.tr(0, -h - 3.0)
        cv.rot(sw)
        cv.line([(0, -6.0), (0, 0)], GOLD, 0.06)
        cv.poly(ell_pts(0, 1.0, 1.8, 0.4, 0, 24), GOLD, OL, 0.04)
        for k in range(9):
            x = -1.6 + k * 0.4
            cv.line([(x, 1.1), (x, 1.6 + 0.2 * (k % 2))], (230, 240, 255), 0.03)
            cv.circ(x, 1.7 + 0.2 * (k % 2), 0.09, (220, 240, 255), OL, 0.01, 8)
        for k in range(5):
            x = -1.4 + k * 0.7
            cv.line([(x, 0.9), (x, 0.4)], (255, 250, 230), 0.08)
            cv.circ(x, 0.3, 0.08, (255, 210, 90), None, 0, 6)
            glow_at(cv, g, x, 0.3, (0.3) * 0.22, (255, 220, 120))
        for k in range(3):
            cv.line([(0, 0), (-1.6 + k * 1.6, 1.0)], GOLD, 0.04)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('ball_hook')
def el_ball_hook(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        h = e.get('h', 4.5)
        cv.line([(0, -h - 6.0), (0, -h - 0.55)], (200, 200, 210), 0.05)
        until = e.get('until')
        if until is None or t < until:
            cv.push(); cv.tr(0, -h); cv.rot(math.sin(t * 1.1) * 0.05); draw_glitter_ball(cv, 0.6, t, g); cv.pop()
            # light dots dancing on the wall
            for k in range(14):
                a = k * 0.9 + t * 0.8
                cv.circ(math.cos(a) * (3 + k % 4), -h + math.sin(a * 1.3) * 2.5, 0.06, (255, 240, 200), None, 0, 6)
        else:
            cv.poly([(-0.1, -h - 0.55), (0.1, -h - 0.55), (0.12, -h - 0.35), (0.0, -h - 0.25), (-0.12, -h - 0.35)], None, (200, 200, 210), 0.04)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('dj_booth')
def el_dj_booth(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        for s_ in (-1, 1):
            cv.poly([(s_ * 1.9, 0.05), (s_ * 2.9, 0.05), (s_ * 2.9, -2.2), (s_ * 1.9, -2.2)], (40, 40, 50), OL, 0.04)
            for k, (yy, rr) in enumerate(((-0.6, 0.35), (-1.6, 0.25))):
                p = 1 + 0.06 * abs(math.sin(t * 8 + k))
                cv.circ(s_ * 2.4, yy, rr * p, (90, 90, 100), OL, 0.02, 16)
                cv.circ(s_ * 2.4, yy, rr * 0.35, (30, 30, 40), None, 0, 10)
        cv.poly([(-1.8, 0.05), (1.8, 0.05), (1.8, -0.8), (-1.8, -0.8)], (50, 40, 80), OL, 0.04)
        for k in range(7):
            cv.line([(-1.6 + k * 0.53, -0.12), (-1.6 + k * 0.53, -0.68)], NEON[(k + int(t * 4)) % 6], 0.1)
        cv.poly([(-1.9, -0.8), (1.9, -0.8), (1.9, -0.9), (-1.9, -0.9)], (30, 30, 40), None, 0)
        for s_ in (-1, 1):
            cv.ell(s_ * 0.9, -0.91, 0.55, 0.12, (20, 20, 20), OL, 0.02)
            a = t * 9 * s_
            cv.line([(s_ * 0.9, -0.91), (s_ * 0.9 + math.cos(a) * 0.4, -0.91 + math.sin(a) * 0.08)], (200, 60, 60), 0.03)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('photo_booth')
def el_photo_booth(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.poly([(-1.8, 0.05), (1.8, 0.05), (1.8, -3.0), (-1.8, -3.0)], (230, 60, 110), OL, 0.05)
        cv.poly([(-1.5, 0.05), (1.5, 0.05), (1.5, -2.7), (-1.5, -2.7)], (60, 30, 90), None, 0)
        for k in range(12):
            cv.circ(-1.65 + k * 0.3, -2.85, 0.07, NEON[k % 6], None, 0, 6)
        cv.text(0, -3.35, 'PHOTO', 0.42, (255, 230, 120), SANS)
        for (tf) in e.get('flash', []):
            if tf <= t < tf + 0.25:
                glow_at(cv, g, 0, -1.4, (5.0) * 0.22, (255, 255, 255))
        cv.pop()
    return [('decal', e['D'] + 0.1, fn)]


@element('big_cake')
def el_big_cake(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.poly([(-1.8, 0.05), (1.8, 0.05), (1.8, -1.0), (-1.8, -1.0)], (200, 140, 100), OL, 0.04)
        cv.poly([(-2.1, -1.0), (2.1, -1.0), (2.1, -1.15), (-2.1, -1.15)], (250, 250, 250), OL, 0.03)
        tiers = [(1.6, -1.15, -2.0, (250, 170, 200)), (1.15, -2.0, -2.75, (250, 240, 220)), (0.7, -2.75, -3.4, (170, 220, 250))]
        for (w, y0, y1, c) in tiers:
            cv.poly([(-w, y0), (w, y0), (w, y1), (-w, y1)], c, OL, 0.03)
            for k in range(int(w * 5)):
                x = -w + 0.1 + k * 0.2
                cv.circ(x, y1 + 0.05, 0.08, (255, 255, 255), None, 0, 8)
            for k in range(int(w * 3)):
                cv.circ(-w + 0.3 + k * 0.32, (y0 + y1) / 2, 0.06, NEON[k % 6], None, 0, 6)
        if e.get('bite', True):
            # beak-shaped bite on the top tier + glitter crumbs
            bx, by = 0.55, -3.1
            cv.poly([(bx - 0.25, by - 0.3), (bx + 0.2, by - 0.3), (bx + 0.2, by + 0.25), (bx - 0.05, by + 0.05)], (60, 30, 90), None, 0)
            for k in range(7):
                cv.circ(bx + 0.3 + k * 0.12, -1.25 - (k % 3) * 0.12, 0.04, GOLD, None, 0, 6)
        cv.line([(0, -3.4), (0, -3.9)], (250, 250, 250), 0.07)
        cv.circ(0, -4.0, 0.08, (255, 190, 60), None, 0, 8)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('pool')
def el_pool(e, t):
    x0, x1, D0, D1 = e['x0'], e['x1'], e['D0'], e['D1']

    def fn(cv, g):
        ground_poly(cv, [(x0 - 0.3, D0 - 0.3), (x1 + 0.3, D0 - 0.3), (x1 + 0.3, D1 + 0.3), (x0 - 0.3, D1 + 0.3)], (250, 250, 250))
        ground_poly(cv, [(x0, D0), (x1, D0), (x1, D1), (x0, D1)], (70, 170, 230))
        for k in range(14):
            D = D0 + (k + 0.5) * (D1 - D0) / 14
            ph = t * 1.2 + k
            pts = []
            for j in range(12):
                x = x0 + (j + (ph % 1.0)) * (x1 - x0) / 12
                pp = proj(min(x1, x), D, 0.0)
                pts.append((pp[0], pp[1]))
            cv.line(pts, (150, 220, 255), max(1.0, proj(x0, D, 0.0)[2] * 0.04))
        for k in range(10):
            xx = x0 + (k * 0.618 % 1.0) * (x1 - x0)
            DD = D0 + ((k * 0.37 + t * 0.05) % 1.0) * (D1 - D0)
            pp = proj(xx, DD, 0.0)
            cv.circ(pp[0], pp[1], pp[2] * 0.08, (210, 244, 255), None, 0, 8)
    return [('decal', (D0 + D1) / 2, fn)]


@element('ball_pit')
def el_ball_pit(e, t):
    rng = random.Random(e['seed'])
    w = e.get('w', 4.0)
    balls = [(rng.uniform(-w / 2 + 0.2, w / 2 - 0.2), rng.uniform(-1.05, -0.65), rng.randint(0, 5)) for _ in range(int(w * 16))]

    def back(cv, g):
        frame(cv, e['x'], e['D'] + e.get('d', 2.0))
        cv.poly([(-w / 2, 0.05), (w / 2, 0.05), (w / 2, -1.1), (-w / 2, -1.1)], (80, 200, 255), OL, 0.04)
        cv.pop()

    def front(cv, g):
        frame(cv, e['x'], e['D'])
        for (bx, by, c) in balls:
            jig = 0.03 * math.sin(t * 4 + bx * 5)
            cv.circ(bx, by + jig, 0.16, NEON[c], OL, 0.012, 10)
        cv.poly([(-w / 2, 0.05), (w / 2, 0.05), (w / 2, -0.7), (-w / 2, -0.7)], (255, 90, 160), OL, 0.04)
        for k in range(int(w)):
            cv.circ(-w / 2 + 0.5 + k, -0.35, 0.18, (255, 230, 80), None, 0, 5)
        cv.pop()
    return [('stand', e['D'] + e.get('d', 2.0), back), ('stand', e['D'], front)]


@element('arcade_row')
def el_arcade_row(e, t):
    out = []
    for k in range(e.get('n', 4)):
        def fn(cv, g, k=k):
            frame(cv, e['x'] + k * 1.6, e['D'])
            c = NEON[(k * 2) % 6]
            cv.poly([(-0.65, 0.05), (0.65, 0.05), (0.65, -2.3), (0.45, -2.6), (-0.45, -2.6), (-0.65, -2.3)], (40, 40, 90), OL, 0.04)
            cv.poly([(-0.5, -1.3), (0.5, -1.3), (0.5, -2.2), (-0.5, -2.2)], shade(c, 0.5 + 0.3 * abs(math.sin(t * 3 + k))), OL, 0.03)
            cv.circ(-0.2 + 0.2 * math.sin(t * 2 + k), -1.75, 0.08, (255, 255, 255), None, 0, 6)
            cv.poly([(-0.6, -1.0), (0.6, -1.0), (0.6, -1.2), (-0.6, -1.2)], c, None, 0)
            cv.line([(-0.2, -1.1), (-0.2, -1.4)], (30, 30, 30), 0.04)
            cv.circ(-0.2, -1.42, 0.07, (255, 60, 60), None, 0, 8)
            cv.circ(0.25, -1.12, 0.06, (80, 220, 80), None, 0, 6)
            cv.poly([(-0.55, -2.35), (0.55, -2.35), (0.45, -2.55), (-0.45, -2.55)], c, None, 0)
            glow_at(cv, g, 0, -1.75, (0.6) * 0.22, c)
            cv.pop()
        out.append(('stand', e['D'], fn))
    return out


@element('claw_machine')
def el_claw_machine(e, t):
    gr = e.get('grab')

    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.poly([(-1.0, 0.05), (1.0, 0.05), (1.0, -1.0), (-1.0, -1.0)], (255, 90, 160), OL, 0.04)
        cv.poly([(-1.0, -1.0), (1.0, -1.0), (1.0, -3.0), (-1.0, -3.0)], (200, 240, 255), OL, 0.04)
        for k in range(6):
            cv.circ(-0.7 + k * 0.28, -1.2 - (k % 2) * 0.15, 0.17, NEON[k], OL, 0.01, 10)
        d = 0.0
        if gr and gr[0] <= t < gr[1]:
            u = (t - gr[0]) / (gr[1] - gr[0])
            d = math.sin(u * math.pi) * 1.2
        cv.line([(0, -3.0), (0, -2.6 + d)], (90, 90, 100), 0.03)
        for s_ in (-1, 1):
            cv.line([(0, -2.6 + d), (s_ * 0.2, -2.35 + d), (s_ * 0.1, -2.2 + d)], (90, 90, 100), 0.04)
        cv.poly([(-1.1, -3.0), (1.1, -3.0), (1.1, -3.4), (-1.1, -3.4)], (255, 220, 60), OL, 0.04)
        cv.text(0, -3.2, 'CLAW', 0.28, (200, 40, 120), SANS)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('disco_floor')
def el_disco_floor(e, t):
    x0, x1, D0, D1 = e['x0'], e['x1'], e['D0'], e['D1']
    nx, nd = int((x1 - x0) / 1.4), int((D1 - D0) / 1.0)

    def fn(cv, g):
        for i in range(nx):
            for j in range(nd):
                xa, xb = x0 + i * (x1 - x0) / nx, x0 + (i + 1) * (x1 - x0) / nx
                Da, Db = D0 + j * (D1 - D0) / nd, D0 + (j + 1) * (D1 - D0) / nd
                v = (i * 3 + j * 5 + int(t * 4)) % 6
                c = NEON[v]
                if (i + j + int(t * 2)) % 3 == 0:
                    c = shade(c, 0.45)
                ground_poly(cv, [(xa + 0.05, Da + 0.04), (xb - 0.05, Da + 0.04), (xb - 0.05, Db - 0.04), (xa + 0.05, Db - 0.04)], c)
    return [('decal', (D0 + D1) / 2 + 30, fn)]


@element('glitter_prints')
def el_glitter_prints(e, t):
    pts = e['pts']

    def fn(cv, g):
        for k, (x, D) in enumerate(pts):
            p = proj(x, D, 0.0)
            r = p[2] * 0.11
            cv.push(); cv.tr(p[0], p[1]); cv.sc(1, 0.45)
            for a in (-0.6, 0.0, 0.6):
                cv.line([(0, 0), (math.sin(a) * r * 2.2, -math.cos(a) * r * 2.2)], GOLD, r * 0.4)
            cv.line([(0, 0), (0, r * 1.2)], GOLD, r * 0.4)
            cv.pop()
            if math.sin(t * 5 + k * 1.7) > 0.5:
                cv.circ(p[0] + r, p[1] - r, r * 0.5, (255, 255, 230), None, 0, 6)
    return [('decal', 60.0, fn)]


@element('revolving_door')
def el_revolving_door(e, t):
    def ang(tt):
        a = 0.0
        for (a0, a1, sp) in e.get('spin', []):
            if tt > a0:
                a += (min(tt, a1) - a0) * sp
        return a + tt * 0.3

    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.poly(ell_pts(0, -3.1, 1.8, 0.4, 0, 24), (190, 160, 100), OL, 0.04)
        cv.poly([(-1.8, 0.05), (1.8, 0.05), (1.8, -3.1), (-1.8, -3.1)], (190, 230, 250), None, 0)
        a0 = ang(t)
        for k in range(4):
            a = a0 + k * math.pi / 2
            x = math.cos(a) * 1.7
            cv.poly([(0, 0.0), (x, 0.0), (x, -3.0), (0, -3.0)], (220, 240, 255) if math.sin(a) > 0 else (170, 210, 240), OL, 0.03)
        cv.line([(0, 0), (0, -3.0)], (160, 130, 80), 0.1)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('reception')
def el_reception(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        cv.poly([(-2.2, 0.05), (2.2, 0.05), (2.2, -1.2), (-2.2, -1.2)], (150, 100, 60), OL, 0.04)
        cv.poly([(-2.4, -1.2), (2.4, -1.2), (2.4, -1.35), (-2.4, -1.35)], (240, 230, 210), OL, 0.03)
        cv.text(0, -0.6, 'LOBBY', 0.45, GOLD, SANS)
        cv.poly(ell_pts(1.4, -1.35, 0.2, 0.18, 0, 14, math.pi, 2 * math.pi), GOLD, OL, 0.02)
        cv.circ(1.4, -1.56, 0.04, GOLD, None, 0, 6)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('magpie_nest')
def el_magpie_nest(e, t):
    rng = random.Random(e['seed'])
    sticks = [(rng.uniform(-1.6, 1.6), rng.uniform(-0.2, 0.2), rng.uniform(-0.6, 0.6)) for _ in range(40)]
    shinies = [(rng.uniform(-1.2, 1.2), rng.randint(0, 3)) for _ in range(12)]

    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        h = e.get('h', 2.6)
        # water tank on legs
        for s_ in (-1, 1):
            cv.line([(s_ * 1.2, 0), (s_ * 1.0, -h + 1.6)], (90, 90, 110), 0.12)
        cv.line([(-1.2, -0.8), (1.2, -0.8)], (90, 90, 110), 0.08)
        cv.poly([(-1.5, -h + 1.6), (1.5, -h + 1.6), (1.5, -h + 0.1), (-1.5, -h + 0.1)], (150, 160, 180), OL, 0.04)
        cv.poly(ell_pts(0, -h + 0.1, 1.5, 0.3, 0, 20, math.pi, 2 * math.pi), (130, 140, 160), OL, 0.03)
        # the nest
        y = -h
        ball = e.get('ball')
        if ball is None or t < ball:
            cv.push(); cv.tr(0, y - 0.4); draw_glitter_ball(cv, 0.6, t, g); cv.pop()
        for (sx, sy, a) in sticks:
            cv.line([(sx - math.cos(a) * 0.5, y + sy - math.sin(a) * 0.1), (sx + math.cos(a) * 0.5, y + sy + math.sin(a) * 0.1)], (140, 96, 54), 0.06)
        cv.poly(ell_pts(0, y + 0.05, 1.7, 0.35, 0, 22, 0, math.pi), (120, 82, 44), OL, 0.03)
        for (sx, k) in shinies:
            yy = y - 0.15 - abs(sx) * 0.05
            if k == 0:
                cv.ell(sx, yy, 0.1, 0.18, (220, 220, 230), OL, 0.01, 0.6)
            elif k == 1:
                cv.circ(sx, yy, 0.1, GOLD, OL, 0.01, 10)
            elif k == 2:
                cv.poly([(sx - 0.12, yy), (sx + 0.12, yy - 0.1), (sx + 0.08, yy + 0.08)], (200, 220, 240), OL, 0.01)
            else:
                cv.line([(sx - 0.15, yy), (sx + 0.15, yy - 0.05)], (230, 200, 80), 0.04)
            if math.sin(t * 4 + sx * 7) > 0.7:
                cv.circ(sx + 0.05, yy - 0.08, 0.04, (255, 255, 255), None, 0, 6)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('roof_floor')
def el_roof_floor(e, t):
    """the roof's wooden deck in front of the rail (draws over city_below, which covers the ground)"""
    D1 = e.get('D1', 13.6)

    def fn(cv, g):
        ground_poly(cv, [(-80, 0.5), (80, 0.5), (80, D1), (-80, D1)], (150, 112, 84))
        for k in range(1, 28):
            D = 0.5 + k * (D1 - 0.5) / 28
            a, b = proj(-80, D, 0.0), proj(80, D, 0.0)
            cv.line([(a[0], a[1]), (b[0], b[1])], (128, 94, 70), max(1.0, a[2] * 0.03))
    return [('stand', D1 + 0.15, fn)]


@element('roof_rail')
def el_roof_rail(e, t):
    D = e.get('D', 13.0)

    def fn(cv, g):
        frame(cv, 0.0, D)
        cv.line([(-60, -1.1), (60, -1.1)], (200, 200, 215), 0.1)
        cv.line([(-60, -0.55), (60, -0.55)], (170, 170, 190), 0.06)
        for k in range(-40, 41):
            cv.line([(k * 1.5, 0.05), (k * 1.5, -1.1)], (170, 170, 190), 0.06)
        for k in range(-60, 61):
            c = NEON[k % 6]
            on = math.sin(t * 4 + k * 0.6) > -0.2
            cv.circ(k * 1.0, -1.2, 0.07, c if on else shade(c, 0.5), None, 0, 6)
        cv.pop()
    return [('stand', D, fn)]


@element('drop_pole')
def el_drop_pole(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        h = e.get('h', 6.0)
        cv.poly([(-0.6, 0.05), (0.6, 0.05), (0.4, -0.5), (-0.4, -0.5)], (90, 90, 110), OL, 0.03)
        cv.line([(0, 0), (0, -h)], (210, 210, 225), 0.14)
        cv.circ(0, -h - 0.1, 0.16, GOLD, OL, 0.02, 10)
        b = e.get('ball')
        if b and t >= b[0]:
            u = clamp((t - b[1]) / max(1e-6, b[2] - b[1]))
            yb = -h + 0.7 + u * (h - 1.6)
            cv.push(); cv.tr(0, yb); draw_glitter_ball(cv, 0.7, t, g); cv.pop()
        sg = e.get('sign')
        on = sg is not None and t >= sg
        cv.poly([(-3.0, -0.6), (3.0, -0.6), (3.0, -1.7), (-3.0, -1.7)], (40, 20, 70), OL, 0.05)
        col = NEON[int(t * 6) % 6] if on else (90, 70, 110)
        cv.text(0, -1.15, 'HAPPY NEW YEAR!', 0.55, col, SANS)
        if on:
            glow_at(cv, g, 0, -1.15, (3.2) * 0.07, col)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('count_screen')
def el_count_screen(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        h = e.get('h', 3.2)
        cv.line([(-1.4, 0), (-1.4, -h)], (90, 90, 110), 0.12)
        cv.line([(1.4, 0), (1.4, -h)], (90, 90, 110), 0.12)
        cv.poly([(-2.2, -h + 0.2), (2.2, -h + 0.2), (2.2, -h - 2.4), (-2.2, -h - 2.4)], (20, 20, 30), GOLD, 0.1)
        st = e.get('start')
        n = e.get('n', 10)
        if st is None or t < st:
            txt, col, sz = '11:59', (120, 240, 255), 1.1
        elif t < st + n:
            txt, col, sz = str(n - int(t - st)), (255, 220, 80), 1.7
        else:
            txt, col, sz = 'HAPPY NEW YEAR!', NEON[int(t * 6) % 6], 0.48
        cv.text(0, -h - 1.1, txt, sz, col, SANS)
        glow_at(cv, g, 0, -h - 1.1, (2.2) * 0.1, col)
        cv.pop()
    return [('stand', e['D'], fn)]


@element('party_poster')
def el_party_poster(e, t):
    def fn(cv, g):
        frame(cv, e['x'], e['D'])
        h = e.get('h', 1.6)
        cv.poly([(-1.3, -h), (1.3, -h), (1.3, -h - 1.9), (-1.3, -h - 1.9)], (255, 246, 220), OL, 0.04)
        cv.text(0, -h - 1.65, 'PARTY!', 0.35, (220, 60, 120), SANS)
        cols = [(150, 100, 60), (170, 170, 180), (40, 40, 40), (240, 200, 90), (120, 120, 140), (230, 120, 50), (90, 160, 90), (200, 90, 200)]
        for k in range(8):
            cx = -0.9 + (k % 4) * 0.6
            cy = -h - 1.15 + (k // 4) * 0.6
            cv.circ(cx, cy, 0.22, cols[k], OL, 0.015, 12)
            for s_ in (-1, 1):
                cv.circ(cx + s_ * 0.07, cy - 0.03, 0.035, (20, 20, 20), None, 0, 6)
        mg = e.get('magpie')
        if mg is not None and t >= mg:
            cv.circ(1.0, -h - 0.35, 0.24, (30, 30, 40), OL, 0.015, 12)
            cv.ell(1.0, -h - 0.28, 0.13, 0.1, (250, 250, 250), None, 0)
            cv.poly([(1.08, -h - 0.38), (1.3, -h - 0.33), (1.08, -h - 0.3)], (60, 60, 60), None, 0)
            cv.circ(0.95, -h - 0.4, 0.04, (255, 255, 255), None, 0, 6)
            cv.line([(0.72, -h - 0.62), (1.28, -h - 0.62)], (60, 120, 220), 0.03)
        cv.pop()
    return [('stand', e['D'], fn)]


# =============================================================== items
PARTY_ITEMS = ['glitter_ball', 'party_horn', 'noodle_bowl', 'detective_hat', 'shiny_feather', 'swim_ring', 'shiny_pile', 'marker',
               'confetti_popper', 'cake_face']


def draw_party_item(cv, kind, var=0):
    if '#' in kind:
        kind, v = kind.split('#')
        var = int(v)
    if kind == 'glitter_ball':
        cv.push(); cv.tr(0, -0.3); draw_glitter_ball(cv, 0.3, 0.0, None); cv.pop()
    elif kind == 'party_horn':
        c = NEON[(var // 10) % 6]
        cv.poly([(-0.02, -0.03), (0.12, -0.05), (0.12, 0.05), (-0.02, 0.03)], c, OL, 0.01)
        if var % 10 == 1:
            cv.poly([(0.12, -0.04), (0.55, -0.03), (0.55, 0.03), (0.12, 0.04)], shade(c, 1.15), OL, 0.01)
            cv.circ(0.56, 0.0, 0.035, c, OL, 0.008, 8)
        else:
            cv.circ(0.17, 0.02, 0.06, None, c, 0.025, 10)
    elif kind == 'noodle_bowl':
        cv.poly(ell_pts(0, -0.12, 0.2, 0.14, 0, 16, 0, math.pi) + [(-0.2, -0.12)], (240, 80, 70), OL, 0.012)
        for k in range(5):
            cv.line(qbez((-0.12 + k * 0.06, -0.12), (-0.1 + k * 0.06, -0.3), (-0.08 + k * 0.05, -0.18), 6), (250, 220, 130), 0.018)
        cv.line([(0.06, -0.12), (0.2, -0.42)], (150, 100, 60), 0.015)
        cv.line([(0.1, -0.12), (0.24, -0.4)], (150, 100, 60), 0.015)
    elif kind == 'detective_hat':
        c = (150, 120, 80)
        cv.poly(ell_pts(0, 0.0, 0.26, 0.24, 0, 18, math.pi, 2 * math.pi), c, OL, 0.012)
        cv.ell(0, 0.0, 0.34, 0.06, shade(c, 0.85), OL, 0.012)
        for k in range(4):
            cv.line([(-0.2 + k * 0.13, -0.02), (-0.16 + k * 0.1, -0.2)], shade(c, 0.75), 0.01)
        cv.poly([(-0.06, -0.24), (0.06, -0.24), (0.04, -0.29), (-0.04, -0.29)], shade(c, 0.7), None, 0)
    elif kind == 'shiny_feather':
        cv.poly(qbez((0, 0), (0.12, -0.25), (0.02, -0.5), 10) + qbez((0.02, -0.5), (-0.12, -0.25), (0, 0), 10), (30, 40, 60), OL, 0.01)
        cv.poly(qbez((0.01, -0.2), (0.08, -0.33), (0.02, -0.45), 6) + [(0.0, -0.3)], (60, 120, 230), None, 0)
        cv.line([(0, 0.05), (0.02, -0.48)], (240, 240, 250), 0.012)
        cv.circ(0.05, -0.3, 0.025, (200, 240, 255), None, 0, 6)
    elif kind == 'swim_ring':
        c = NEON[var % 6]
        cv.poly(ell_pts(0, -0.15, 0.38, 0.15, 0, 24), c, OL, 0.015)
        cv.poly(ell_pts(0, -0.17, 0.18, 0.06, 0, 18), (70, 170, 230), None, 0)
        for k in range(4):
            a = k * math.pi / 2 + 0.4
            cv.ell(math.cos(a) * 0.3, -0.15 + math.sin(a) * 0.11, 0.06, 0.05, (255, 255, 255), None, 0)
    elif kind == 'shiny_pile':
        rng = random.Random(4)
        for k in range(16):
            x = rng.uniform(-0.4, 0.4)
            y = -abs(x) * -0.3 - rng.uniform(0.0, 0.25 - abs(x) * 0.4)
            c = [GOLD, (220, 220, 230), (230, 120, 60), (120, 200, 240)][k % 4]
            cv.circ(x, y - 0.05, 0.07, c, OL, 0.008, 10)
        cv.poly([(-0.05, -0.32), (0.1, -0.36), (0.02, -0.2)], (30, 40, 60), None, 0)
    elif kind == 'marker':
        cv.poly([(-0.02, 0.0), (0.02, 0.0), (0.02, -0.22), (-0.02, -0.22)], (60, 120, 220), OL, 0.008)
        cv.poly([(-0.02, -0.22), (0.02, -0.22), (0.0, -0.27)], (40, 40, 40), None, 0)
    elif kind == 'confetti_popper':
        c = NEON[var % 6]
        cv.poly([(-0.04, 0.0), (0.04, 0.0), (0.08, -0.3), (-0.08, -0.3)], c, OL, 0.01)
        for k in range(8):
            cv.circ(-0.15 + (k * 0.618 % 1) * 0.3, -0.36 - (k * 0.37 % 1) * 0.25, 0.02, NEON[k % 6], None, 0, 4)
    elif kind == 'cake_face':
        cv.poly(ell_pts(0, -0.1, 0.3, 0.2, 0, 18), (250, 200, 220), OL, 0.012)
        for k in range(5):
            cv.circ(-0.2 + k * 0.1, -0.22, 0.04, (255, 255, 255), None, 0, 6)
        cv.circ(0.0, -0.32, 0.05, (220, 50, 60), OL, 0.008, 8)
