"""Hand-held / ground items. Each item is drawn around the local origin (the hand),
sizes in metres, y negative = up."""
import math, random
from .canvas import *

ITEM_KINDS = ['apple', 'mango', 'coconut', 'ball', 'balloon', 'gift', 'cake', 'flower', 'stick',
              'basket', 'book', 'map', 'umbrella', 'honey', 'fish', 'bucket', 'drum', 'ice_cream',
              'lollipop', 'wand', 'crown', 'letter', 'juice', 'watermelon', 'leaf', 'magnifier',
              'trumpet', 'kite', 'banana', 'card', 'clipboard', 'stamp', 'basket_fruit', 'shell', 'egg', 'carrot', 'big_carrot', 'carrot_top', 'carrot_half', 'splash',
              'big_magnifier', 'banana_basket', 'peel', 'corn', 'banana_bunch', 'banana_cake', 'cream', 'dust', 'snowman', 'snowball', 'carrot_nose', 'snow_chunk', 'red_hat', 'sled', 'big_egg', 'eggshell', 'arrow_mark',
              'gold_pot', 'pot_lid', 'seeds', 'boulder', 'plank', 'umbrella_flip', 'rope',
              'mirror', 'butterfly', 'beehive', 'bees', 'lantern_balloon', 'trophy', 'party_hat',
              'autumn_leaf', 'football', 'whistle', 'ycard', 'rcard', 'lotus', 'frog', 'goal_gloves',
              'bell', 'bell_soft', 'fur_tuft', 'cane_stalk',
              'car', 'truck', 'pumpkin', 'orange', 'bone', 'photo', 'hat', 'sunglasses', 'police_cap', 'pigeon', 'shopping_bag', 'newspaper', 'cone',
              'big_kite', 'dragon_kite', 'mini_kite', 'peach', 'trophy_big',
              'water_gun', 'water_balloon', 'paint_splat', 'mud_ball', 'general_cap', 'bandage', 'sapling', 'birdhouse', 'golden_mango',
              'mango_slice', 'shovel', 'sandbag', 'plank_item', 'water_jet',
              'matka', 'fly', 'feather', 'ticket', 'drop', 'raincloud_puff', 'banana_lasso',
              'mail_bag', 'mail_cart', 'heart_letter', 'berry', 'acorn', 'drawing', 'party_lantern', 'wood_chips',
              'surfboard', 'wave_curl', 'tooth', 'skateboard', 'crumb', 'bottle_cap', 'spoon', 'button', 'key', 'grapes',
              'firefly_jar', 'ranger_lantern', 'sand_castle', 'corn_cob', 'sandwich', 'grape_tub', 'nest_shiny', 'sunglasses_big',
              'cable_car', 'air_balloon', 'balloon_front', 'cable_front',
              'sail_ship', 'cake_box', 'big_cake', 'post_letter', 'telescope', 'barrel', 'barrel_front', 'whale', 'dolphin',
              'gondola', 'choco', 'strawberries', 'knit_hat', 'mop', 'flour', 'frosting', 'eye_patch', 'anchor']

def _tiny_kinds():
    from .tinyworld import TINY_ITEMS
    return TINY_ITEMS


def _reef_kinds():
    from .reefworld import REEF_ITEMS
    return REEF_ITEMS


ITEM_KINDS += ['chest', 'mic', 'show_flyer', 'old_boot', 'shark_fin']


def _tower_kinds():
    from .towerworld import TOWER_ITEMS
    return TOWER_ITEMS


ITEM_KINDS += ['squeegee', 'sponge', 'city_bus', 'parade_flyer', 'scarf_red', 'soap_bubble', 'wet_sign']


def _stripe_kinds():
    from .stripeworld import STRIPE_ITEMS
    return STRIPE_ITEMS


ITEM_KINDS += ['runaway_stripe', 'stripe_patch', 'stripe_net', 'glue_pot', 'score_card', 'mirror_hand']


def _bird_kinds():
    from .birdworld import BIRD_ITEMS
    return BIRD_ITEMS


ITEM_KINDS += ['goose_egg', 'egg_top', 'shell_cap', 'leaf_map', 'nest_front', 'flight_cap', 'seed_pile']


def _party_kinds():
    from .partyworld import PARTY_ITEMS
    return PARTY_ITEMS


ITEM_KINDS += ['glitter_ball', 'party_horn', 'noodle_bowl', 'detective_hat', 'shiny_feather', 'swim_ring', 'shiny_pile', 'marker',
               'confetti_popper', 'cake_face']


def _santa_kinds():
    from .santaworld import SANTA_ITEMS
    return SANTA_ITEMS


ITEM_KINDS += ['sky_ship', 'gift_box', 'gift_chute', 'gift_sack', 'gift_list', 'wool_hat', 'captain_hat', 'xmas_star', 'snow_lump',
               'open_gift', 'specs', 'snow_burst', 'neck_scarf', 'pinecone_gold']


def _ant_kinds():
    from .antworld import ANT_ITEMS
    return ANT_ITEMS


ITEM_KINDS += ['cheese', 'cheese_ring', 'cheese_cube', 'cheese_crumb', 'toy_whistle', 'fest_flyer', 'bottlecap_boat', 'matchstick',
               'berry_lamp']


def _sea_kinds():
    from .seaworld import SEA_ITEMS
    return SEA_ITEMS


ITEM_KINDS += ['bubbles', 'bottle', 'party_poster', 'swim_ring', 'flippers', 'banana_raft', 'seaweed_hat', 'beach_ball', 'shell_pile']


def _hide_kinds():
    from .hideworld import HIDE_ITEMS
    return HIDE_ITEMS


ITEM_KINDS += ['flyer', 'leaf_crown', 'lily_hat', 'hippo_peek', 'twig_arms']
ITEM_KINDS += ['watering_can', 'blue_berry', 'red_berry', 'garden_map', 'big_crumb', 'leaf_boat', 'big_drop', 'ribbon', 'leaf_piece',
               'pebble', 'big_bee', 'ladybug', 'magic_swirl', 'nectar', 'water_wave', 'stick_oar', 'dandelion_seed', 'dew_ball']

BALLOON_COLS = [(240, 70, 80), (70, 150, 240), (250, 200, 50), (120, 210, 90), (200, 110, 230)]


def draw_item(cv, kind, var=0):
    if kind == 'apple':
        cv.circ(0, -0.02, 0.075, (220, 50, 50), OL, 0.012)
        cv.circ(-0.025, -0.045, 0.022, (250, 150, 150), None, 0, 8)
        cv.line([(0, -0.09), (0.01, -0.13)], (100, 70, 40), 0.015)
        cv.ell(0.035, -0.12, 0.03, 0.015, (90, 170, 60), None, 0, -0.5)
    elif kind == 'mango':
        cv.ell(0, -0.02, 0.07, 0.095, (250, 170, 40), OL, 0.012, 0.4)
        cv.ell(-0.02, -0.05, 0.03, 0.04, (255, 210, 110), None, 0, 0.4)
        cv.ell(0.04, -0.11, 0.035, 0.015, (90, 170, 60), None, 0, -0.5)
    elif kind == 'coconut':
        cv.circ(0, -0.03, 0.1, (120, 80, 46), OL, 0.014)
        for a in (-0.4, 0.0, 0.4):
            cv.circ(math.sin(a) * 0.04, -0.08, 0.012, (60, 40, 26), None, 0, 6)
    elif kind == 'ball':
        cv.circ(0, -0.05, 0.13, (250, 250, 250), OL, 0.014)
        cv.poly(ell_pts(0, -0.05, 0.13, 0.13, 0, 12, -1.6, 0.0) + [(0, -0.05)], (240, 70, 80), None, 0)
        cv.poly(ell_pts(0, -0.05, 0.13, 0.13, 0, 12, 1.6, 3.1) + [(0, -0.05)], (70, 150, 240), None, 0)
        cv.line(ell_pts(0, -0.05, 0.13, 0.13, 0, 30), OL, 0.012)
    elif kind == 'balloon':
        col = BALLOON_COLS[var % len(BALLOON_COLS)]
        cv.line(qbez((0, 0), (0.06, -0.3), (0, -0.6), 10), (90, 90, 90), 0.008)
        cv.ell(0, -0.78, 0.15, 0.19, col, OL, 0.014)
        cv.ell(-0.05, -0.85, 0.035, 0.055, shade(col, 1.4), None, 0, 0.3)
        cv.poly([(-0.025, -0.59), (0.025, -0.59), (0, -0.62)], shade(col, 0.8), None, 0)
    elif kind == 'gift':
        cv.poly([(-0.13, -0.24), (0.13, -0.24), (0.13, 0.02), (-0.13, 0.02)], (90, 160, 230), OL, 0.014)
        cv.poly([(-0.025, -0.24), (0.025, -0.24), (0.025, 0.02), (-0.025, 0.02)], (250, 210, 60), None, 0)
        cv.poly([(-0.13, -0.135), (0.13, -0.135), (0.13, -0.09), (-0.13, -0.09)], (250, 210, 60), None, 0)
        cv.ell(-0.05, -0.27, 0.05, 0.03, (250, 210, 60), OL, 0.01, 0.4)
        cv.ell(0.05, -0.27, 0.05, 0.03, (250, 210, 60), OL, 0.01, -0.4)
    elif kind == 'cake':
        cv.ell(0, 0.02, 0.2, 0.04, (240, 240, 240), OL, 0.01)
        cv.poly([(-0.16, -0.2), (0.16, -0.2), (0.16, 0.0), (-0.16, 0.0)], (250, 200, 220), OL, 0.014)
        cv.poly([(-0.16, -0.2), (0.16, -0.2), (0.16, -0.14), (-0.16, -0.14)], (250, 250, 250), None, 0)
        for i in range(-2, 3):
            cv.circ(i * 0.06, -0.15, 0.022, (250, 250, 250), None, 0, 8)
        cv.poly([(-0.012, -0.32), (0.012, -0.32), (0.012, -0.2), (-0.012, -0.2)], (90, 160, 230), None, 0)
        cv.ell(0, -0.35, 0.02, 0.035, (255, 190, 60), None, 0)
        cv.circ(0.06, -0.24, 0.025, (220, 40, 60), OL, 0.008, 8)
    elif kind == 'flower':
        cv.line([(0, 0.05), (0, -0.2)], (70, 140, 60), 0.015)
        cv.ell(0.03, -0.08, 0.04, 0.018, (90, 170, 60), None, 0, -0.5)
        for k in range(6):
            a = k * math.pi / 3
            cv.circ(math.cos(a) * 0.04, -0.23 + math.sin(a) * 0.04, 0.032, (250, 120, 170), OL, 0.006, 8)
        cv.circ(0, -0.23, 0.025, (255, 210, 60), None, 0, 8)
    elif kind == 'stick':
        cv.line([(-0.02, 0.15), (0.03, -0.45)], (130, 90, 50), 0.035)
        cv.ell(0.04, -0.3, 0.04, 0.018, (90, 170, 60), None, 0, 0.6)
    elif kind in ('basket', 'basket_fruit'):
        cv.line(qbez((-0.15, -0.08), (0, -0.38), (0.15, -0.08), 10), (150, 100, 56), 0.025)
        if kind == 'basket_fruit':
            for i, c in enumerate([(220, 50, 50), (250, 170, 40), (250, 214, 50), (130, 200, 70)]):
                cv.circ(-0.09 + i * 0.06, -0.1 - (i % 2) * 0.03, 0.045, c, OL, 0.008, 10)
        cv.poly([(-0.17, -0.1), (0.17, -0.1), (0.13, 0.08), (-0.13, 0.08)], (190, 140, 80), OL, 0.014)
        for k in range(3):
            cv.line([(-0.15 + k * 0.01, -0.05 + k * 0.05), (0.15 - k * 0.01, -0.05 + k * 0.05)], (150, 100, 56), 0.01)
    elif kind == 'book':
        cv.poly([(-0.12, -0.16), (0.12, -0.16), (0.12, 0.02), (-0.12, 0.02)], (200, 60, 60), OL, 0.014)
        cv.poly([(-0.1, -0.15), (0.1, -0.15), (0.1, 0.0), (-0.1, 0.0)], (250, 245, 230), None, 0)
        cv.line([(0, -0.15), (0, 0.0)], OL, 0.008)
        for k in range(3):
            cv.line([(-0.08, -0.11 + k * 0.035), (-0.02, -0.11 + k * 0.035)], (150, 150, 170), 0.006)
            cv.line([(0.02, -0.11 + k * 0.035), (0.08, -0.11 + k * 0.035)], (150, 150, 170), 0.006)
    elif kind == 'map':
        cv.poly([(-0.16, -0.14), (0.16, -0.16), (0.17, 0.04), (-0.15, 0.06)], (240, 220, 170), OL, 0.012)
        cv.line([(-0.1, -0.05), (-0.03, -0.09), (0.03, -0.02), (0.1, -0.06)], (200, 80, 60), 0.01)
        cv.line([(0.08, -0.09), (0.12, -0.03)], (220, 40, 40), 0.014)
        cv.line([(0.12, -0.09), (0.08, -0.03)], (220, 40, 40), 0.014)
    elif kind == 'umbrella':
        cv.line([(0, 0.05), (0, -0.8)], (100, 70, 40), 0.02)
        cv.poly(ell_pts(0, -0.78, 0.42, 0.25, 0, 20, math.pi, 2 * math.pi) + [(0.42, -0.78), (-0.42, -0.78)], (90, 170, 70), OL, 0.016)
        for k in (-0.21, 0, 0.21):
            cv.line([(0, -1.02), (k, -0.78)], (60, 130, 50), 0.01)
    elif kind == 'honey':
        cv.ell(0, -0.06, 0.12, 0.11, (220, 150, 50), OL, 0.014)
        cv.poly([(-0.09, -0.17), (0.09, -0.17), (0.09, -0.13), (-0.09, -0.13)], (230, 220, 200), OL, 0.01)
        cv.poly([(-0.07, -0.08), (0.07, -0.08), (0.07, -0.0), (-0.07, -0.0)], (250, 240, 210), None, 0)
        cv.ell(-0.04, -0.16, 0.03, 0.05, (250, 190, 40), None, 0)
    elif kind == 'fish':
        cv.ell(0, -0.03, 0.13, 0.06, (120, 180, 230), OL, 0.012)
        cv.poly([(0.12, -0.03), (0.2, -0.09), (0.2, 0.03)], (90, 150, 210), OL, 0.01)
        cv.circ(-0.07, -0.045, 0.012, OL, None, 0, 6)
    elif kind == 'bucket':
        cv.line(qbez((-0.12, -0.18), (0, -0.36), (0.12, -0.18), 8), (120, 120, 130), 0.014)
        cv.poly([(-0.13, -0.18), (0.13, -0.18), (0.1, 0.05), (-0.1, 0.05)], (150, 160, 175), OL, 0.014)
        cv.ell(0, -0.18, 0.13, 0.03, (90, 160, 230), OL, 0.01)
    elif kind == 'drum':
        cv.poly([(-0.16, -0.18), (0.16, -0.18), (0.16, 0.06), (-0.16, 0.06)], (220, 70, 60), OL, 0.014)
        cv.ell(0, -0.18, 0.16, 0.05, (245, 235, 210), OL, 0.012)
        for k in range(4):
            cv.line([(-0.16 + k * 0.1, -0.15), (-0.11 + k * 0.1, 0.04)], (250, 210, 60), 0.012)
    elif kind == 'ice_cream':
        cv.poly([(-0.06, -0.08), (0.06, -0.08), (0, 0.1)], (220, 170, 100), OL, 0.012)
        cv.circ(0, -0.12, 0.07, (250, 190, 210), OL, 0.012)
        cv.circ(0.02, -0.2, 0.05, (250, 250, 240), OL, 0.012)
        cv.circ(0.03, -0.26, 0.018, (220, 40, 60), None, 0, 8)
    elif kind == 'lollipop':
        cv.line([(0, 0.05), (0, -0.25)], (250, 250, 250), 0.015)
        cv.circ(0, -0.32, 0.09, (250, 120, 170), OL, 0.012)
        pts = [(math.cos(a) * a * 0.012, -0.32 + math.sin(a) * a * 0.012) for a in [i * 0.4 for i in range(18)]]
        cv.line(pts, (250, 250, 250), 0.012)
    elif kind == 'wand':
        cv.line([(0, 0.05), (0.03, -0.3)], (110, 70, 140), 0.016)
        pts = []
        for k in range(10):
            r = 0.08 if k % 2 == 0 else 0.035
            a = -math.pi / 2 + k * math.pi / 5
            pts.append((0.03 + math.cos(a) * r, -0.36 + math.sin(a) * r))
        cv.poly(pts, (255, 220, 60), OL, 0.01)
    elif kind == 'crown':
        cv.poly([(-0.12, 0), (0.12, 0), (0.14, -0.14), (0.07, -0.07), (0, -0.16), (-0.07, -0.07), (-0.14, -0.14)], (250, 200, 50), OL, 0.012)
        cv.circ(0, -0.04, 0.02, (220, 40, 60), None, 0, 8)
    elif kind == 'letter':
        cv.poly([(-0.12, -0.08), (0.12, -0.08), (0.12, 0.06), (-0.12, 0.06)], (250, 250, 245), OL, 0.012)
        cv.line([(-0.12, -0.08), (0, 0.0), (0.12, -0.08)], OL, 0.008)
        if var == 1:
            # the mystery letter: a big red heart, no name
            hx_, hy_, r_ = 0.0, 0.0, 0.05
            cv.poly(qbez((hx_, hy_ + r_ * 1.2), (hx_ - r_ * 2.2, hy_ - r_ * 0.4), (hx_ - r_ * 0.6, hy_ - r_ * 1.2), 8) +
                    qbez((hx_ - r_ * 0.6, hy_ - r_ * 1.2), (hx_, hy_ - r_ * 1.2), (hx_, hy_ - r_ * 0.4), 4) +
                    qbez((hx_, hy_ - r_ * 0.4), (hx_, hy_ - r_ * 1.2), (hx_ + r_ * 0.6, hy_ - r_ * 1.2), 4) +
                    qbez((hx_ + r_ * 0.6, hy_ - r_ * 1.2), (hx_ + r_ * 2.2, hy_ - r_ * 0.4), (hx_, hy_ + r_ * 1.2), 8), (226, 40, 60), OL, 0.006)
        elif var >= 2:
            # an ordinary letter with a stamp + address lines
            cv.poly([(0.06, -0.06), (0.1, -0.06), (0.1, -0.02), (0.06, -0.02)], [(80, 150, 220), (240, 180, 40), (120, 200, 100)][var % 3], None, 0)
            cv.line([(-0.08, 0.02), (0.04, 0.02)], (110, 110, 120), 0.008)
        else:
            cv.circ(0, 0.0, 0.02, (220, 50, 60), None, 0, 8)
    elif kind == 'juice':
        cv.poly([(-0.05, -0.16), (0.05, -0.16), (0.06, 0.04), (-0.06, 0.04)], (250, 160, 40), OL, 0.012)
        cv.line([(0.02, -0.16), (0.06, -0.26)], (250, 250, 250), 0.012)
    elif kind == 'watermelon':
        cv.poly(ell_pts(0, -0.04, 0.14, 0.14, 0, 16, 0, math.pi), (240, 80, 90), OL, 0.012)
        cv.line(ell_pts(0, -0.04, 0.14, 0.14, 0, 16, 0, math.pi), (80, 160, 70), 0.025)
        for k in (-0.06, 0, 0.06):
            cv.ell(k, 0.0, 0.01, 0.016, OL, None, 0)
    elif kind == 'leaf':
        cv.ell(0, -0.2, 0.12, 0.26, (80, 160, 60), OL, 0.012)
        cv.line([(0, 0.05), (0, -0.44)], (60, 120, 50), 0.01)
    elif kind == 'magnifier':
        cv.line([(0.02, 0.06), (0.08, -0.08)], (120, 80, 50), 0.03)
        cv.circ(0.11, -0.15, 0.08, (200, 230, 250), OL, 0.018)
        cv.circ(0.09, -0.17, 0.025, (255, 255, 255), None, 0, 8)
    elif kind == 'trumpet':
        cv.poly([(-0.05, -0.02), (0.18, -0.06), (0.18, 0.04), (-0.05, 0.02)], (240, 190, 50), OL, 0.012)
        cv.ell(0.2, -0.01, 0.04, 0.09, (250, 210, 80), OL, 0.012)
    elif kind == 'kite':
        cv.line(qbez((0, 0), (0.25, -0.5), (0.4, -1.1), 12), (90, 90, 90), 0.006)
        cv.poly([(0.4, -1.4), (0.58, -1.15), (0.4, -0.85), (0.22, -1.15)], (240, 80, 80), OL, 0.012)
        cv.line([(0.4, -1.4), (0.4, -0.85)], (250, 210, 60), 0.01)
        cv.line([(0.22, -1.15), (0.58, -1.15)], (250, 210, 60), 0.01)
    elif kind == 'shell':
        cv.poly(ell_pts(0, -0.02, 0.09, 0.08, 0, 14, math.pi, 2 * math.pi) + [(0.06, 0.03), (-0.06, 0.03)], (250, 200, 190), OL, 0.012)
        for k in (-0.05, 0, 0.05):
            cv.line([(0, 0.03), (k, -0.08)], (220, 150, 140), 0.008)
    elif kind == 'egg':
        cv.ell(0, -0.06, 0.07, 0.09, (250, 245, 230), OL, 0.012)
        cv.circ(0.02, -0.08, 0.015, (190, 210, 240), None, 0, 6)
    elif kind == 'carrot':
        cv.poly([(-0.035, -0.16), (0.035, -0.16), (0.004, 0.06)], (252, 140, 36), OL, 0.012)
        for k in (-1, 0, 1):
            cv.ell(k * 0.025, -0.2, 0.014, 0.045, (70, 175, 70), OL, 0.006, k * 0.5)
    elif kind in ('big_carrot', 'carrot_half'):
        # giant carrot lying on its side, centred on the origin, ~1.1 m long; leaves at the left (-x) end
        half = kind == 'carrot_half'
        L = 0.55
        x1 = 0.0 if half else L
        if not half:
            for k, a in enumerate((-0.7, -0.25, 0.2, 0.6)):
                cx_, cy_ = -L - 0.12 + math.cos(math.pi + a) * 0.1, math.sin(math.pi + a) * 0.18
                cv.ell(cx_ - 0.08, cy_, 0.2, 0.065, (60 + 15 * (k % 2), 165, 64), OL, 0.012, a * 0.9)
        top = [(-L, -0.19), (-L - 0.06, -0.1), (-L - 0.07, 0.0), (-L - 0.06, 0.1), (-L, 0.19)]
        body = top + ([(x1, 0.11), (x1 + 0.02, 0.0), (x1, -0.11)] if half else [(L * 0.4, 0.12), (L, 0.02), (L + 0.03, 0.0), (L, -0.02), (L * 0.4, -0.12)])
        cv.poly(body, (252, 140, 36), OL, 0.018)
        cv.poly([(-L + 0.02, -0.15), (-0.1, -0.12), (-0.1, -0.08), (-L + 0.04, -0.1)], (255, 190, 110), None, 0)
        for j, xx in enumerate((-0.38, -0.12, 0.14, 0.36)):
            if half and xx > -0.02:
                continue
            hh = 0.17 - (xx + L) * 0.12
            cv.line([(xx, -hh * 0.55 + (0.03 if j % 2 else 0)), (xx + 0.06, -hh * 0.35 + (0.03 if j % 2 else 0))], (200, 96, 20), 0.014)
        if half:
            cv.ell(0.0, 0.0, 0.03, 0.105, (255, 196, 110), OL, 0.012)
    elif kind == 'splash':
        # a burst of water drops (use as a short-lived prop; var changes the pattern)
        for i in range(9):
            a = -math.pi * (0.1 + 0.8 * ((i * 0.37 + var * 0.13) % 1.0))
            r = 0.25 + 0.18 * ((i * 0.61) % 1.0)
            x, y = math.cos(a) * r, math.sin(a) * r
            cv.ell(x, y, 0.045, 0.065, (120, 196, 245), (50, 120, 200), 0.008, a + math.pi / 2)
            cv.circ(x - 0.012, y - 0.02, 0.012, (230, 246, 255), None, 0, 6)
    elif kind == 'snowman':
        # contest snowman, base at y=0, ~1.0 tall. var: 0 complete, 1 smashed heap, 2 bottom ball only,
        # 3 bottom + middle, 4 complete WITHOUT nose, 5 complete without hat
        W, E_ = (252, 253, 255), (170, 190, 215)
        if var == 1:
            for (x, y, r) in ((-0.22, -0.1, 0.16), (0.12, -0.08, 0.19), (0.34, -0.06, 0.11), (-0.02, -0.2, 0.13)):
                cv.circ(x, y, r, W, OL, 0.01)
            cv.poly([(0.32, -0.14), (0.44, -0.14), (0.4, -0.3), (0.3, -0.3)], (214, 50, 50), OL, 0.008)
            cv.poly([(-0.42, -0.04), (-0.42, 0.0), (-0.22, -0.02)], (250, 130, 30), OL, 0.006)
            return
        balls = [(0, -0.2, 0.2), (0, -0.52, 0.15), (0, -0.76, 0.11)]
        n = {2: 1, 3: 2}.get(var, 3)
        for (x, y, r) in balls[:n]:
            cv.circ(x, y, r, W, OL, 0.012)
            cv.ell(x - r * 0.3, y - r * 0.35, r * 0.35, r * 0.2, (255, 255, 255), None, 0)
            cv.line(ell_pts(x, y, r * 0.95, r * 0.95, 0, 14, 0.25, math.pi - 0.25), E_, 0.01)
        if n >= 2:
            for s_ in (-1, 1):
                cv.line([(s_ * 0.13, -0.56), (s_ * 0.32, -0.7)], (110, 74, 42), 0.016)
                cv.line([(s_ * 0.28, -0.67), (s_ * 0.33, -0.78)], (110, 74, 42), 0.012)
            for k in range(2):
                cv.circ(0, -0.56 + k * 0.08, 0.016, (40, 40, 50), None, 0, 8)
        if n == 3:
            for s_ in (-1, 1):
                cv.circ(s_ * 0.04, -0.79, 0.016, (40, 40, 50), None, 0, 8)
            for k in range(5):
                cv.circ((k - 2) * 0.02, -0.72 + abs(k - 2) * -0.006, 0.008, (40, 40, 50), None, 0, 6)
            if var not in (4, 6):
                cv.poly([(0, -0.77), (0, -0.745), (0.11, -0.755)], (250, 130, 30), OL, 0.005)
            if var not in (5, 6):
                cv.poly([(-0.07, -0.85), (0.07, -0.85), (0.055, -0.95), (-0.055, -0.95)], (214, 50, 50), OL, 0.008)
                cv.poly([(-0.1, -0.85), (0.1, -0.85), (0.1, -0.835), (-0.1, -0.835)], (180, 36, 36), OL, 0.006)
            cv.poly([(-0.1, -0.66), (0.1, -0.66), (0.09, -0.63), (-0.09, -0.63)], (60, 150, 90), OL, 0.006)
    elif kind == 'snowball':
        # var 0: resting on the ground (origin at the bottom); var 1: centred (for s.roll(..., radius=0.1, var=1))
        cy = -0.1 if var == 0 else 0.0
        cv.circ(0, cy, 0.1, (252, 253, 255), OL, 0.01)
        cv.ell(-0.03, cy - 0.04, 0.035, 0.02, (255, 255, 255), None, 0)
        cv.line(ell_pts(0, cy, 0.09, 0.09, 0, 10, 0.3, math.pi - 0.3), (180, 200, 222), 0.008)
        if var == 1:
            cv.line([(-0.06, -0.02), (0.05, 0.03)], (200, 214, 232), 0.008)
    elif kind == 'sled':
        # wooden sled seen from the side, ~1.0 long, runners at y=0
        cv.line(qbez((-0.5, -0.02), (0.2, -0.02), (0.56, -0.16), 10), (190, 50, 50), 0.03)
        for x in (-0.36, 0.0, 0.32):
            cv.line([(x, -0.03), (x, -0.1)], (110, 74, 42), 0.025)
        cv.poly([(-0.48, -0.1), (0.44, -0.1), (0.44, -0.15), (-0.48, -0.15)], (196, 140, 80), OL, 0.012)
        for x in (-0.3, -0.05, 0.2):
            cv.line([(x, -0.1), (x, -0.15)], (150, 100, 56), 0.01)
    elif kind == 'big_egg':
        # giant spotted egg, base at y=0, ~1.0 tall. var 0 whole, 1 small crack, 2 big cracks (wobbling), 3 top hatched off
        egg = (250, 244, 226)
        top = -1.0 if var != 3 else -0.62
        pts = [(math.sin(a) * 0.36 * (1.0 - 0.15 * math.cos(a)), -0.5 - math.cos(a) * 0.5) for a in [k * math.pi / 20 for k in range(41)]]
        if var == 3:
            pts = [p_ for p_ in pts if p_[1] > -0.64]
        cv.poly(pts, egg, OL, 0.014)
        for (sx, sy, r) in ((-0.15, -0.6, 0.06), (0.14, -0.35, 0.05), (0.05, -0.8, 0.04), (-0.2, -0.25, 0.045), (0.2, -0.7, 0.04)):
            if var != 3 or sy > -0.62:
                cv.circ(sx, sy, r, (196, 150, 210), None, 0, 10)
        # map arrow on the shell (points the way home)
        cv.poly([(-0.12, -0.46), (0.06, -0.46), (0.06, -0.52), (0.16, -0.43), (0.06, -0.34), (0.06, -0.4), (-0.12, -0.4)], (90, 160, 90), None, 0)
        cv.ell(-0.12, -0.78, 0.07, 0.12, (255, 255, 255), None, 0, -0.3)
        if var in (1, 2):
            cv.line([(-0.3, -0.62), (-0.18, -0.68), (-0.08, -0.6), (0.04, -0.7), (0.14, -0.62)], OL, 0.012)
        if var == 2:
            cv.line([(0.14, -0.62), (0.26, -0.7), (0.33, -0.6)], OL, 0.012)
            cv.line([(-0.08, -0.6), (-0.04, -0.45), (0.06, -0.4)], OL, 0.01)
        if var == 3:
            for k in range(7):
                x = -0.33 + k * 0.11
                cv.poly([(x, -0.62), (x + 0.055, -0.72), (x + 0.11, -0.62)], egg, OL, 0.008)
    elif kind == 'eggshell':
        egg = (250, 244, 226)
        pts = [(math.sin(a) * 0.3, -0.18 + math.cos(a) * 0.18) for a in [k * math.pi / 12 for k in range(-6, 7)]]
        cv.poly(pts, egg, OL, 0.012)
        cv.circ(0.05, -0.12, 0.035, (196, 150, 210), None, 0, 8)
    elif kind == 'snow_chunk':
        cv.circ(0, 0, 0.06, (252, 253, 255), OL, 0.008)
    elif kind == 'carrot_nose':
        cv.poly([(-0.02, -0.03), (-0.02, 0.03), (0.2, 0.0)], (250, 130, 30), OL, 0.008)
    elif kind == 'red_hat':
        cv.poly([(-0.1, 0), (0.1, 0), (0.08, -0.14), (-0.08, -0.14)], (214, 50, 50), OL, 0.01)
        cv.poly([(-0.14, 0), (0.14, 0), (0.14, 0.02), (-0.14, 0.02)], (180, 36, 36), OL, 0.008)
    elif kind == 'dust':
        # puffy dust cloud kicked up by a fast runner (short-lived prop; var changes the pattern)
        for i in range(6):
            a = math.pi * (0.95 + 1.1 * ((i * 0.43 + var * 0.17) % 1.0))
            r = 0.12 + 0.14 * ((i * 0.57 + var * 0.3) % 1.0)
            cv.circ(math.cos(a) * r * 1.3, -0.12 + math.sin(a) * r * 0.6, 0.11 + 0.05 * (i % 3),
                    (226, 206, 170), (196, 172, 132), 0.01, 14)
    elif kind == 'big_magnifier':
        # detective magnifying glass, big enough to read on screen
        cv.line([(0.0, 0.08), (0.1, -0.1)], OL, 0.06)
        cv.line([(0.0, 0.08), (0.1, -0.1)], (150, 96, 50), 0.04)
        cv.circ(0.17, -0.24, 0.17, (196, 160, 60), OL, 0.02)
        cv.circ(0.17, -0.24, 0.135, (205, 236, 252), OL, 0.012)
        cv.ell(0.12, -0.3, 0.05, 0.03, (255, 255, 255), None, 0, -0.6)
    elif kind in ('banana_basket', 'banana_bunch'):
        def ban(x, y, a, sc=1.0):
            cv.push(); cv.tr(x, y); cv.rot(a); cv.sc(sc)
            pts = qbez((-0.14, -0.04), (0.0, 0.12), (0.14, -0.06), 10)
            pts2 = qbez((0.13, -0.1), (0.0, 0.04), (-0.13, -0.09), 10)
            cv.poly(pts + pts2, (252, 214, 50), OL, 0.012)
            cv.line([(0.13, -0.08), (0.17, -0.12)], (110, 80, 40), 0.025)
            cv.pop()
        if kind == 'banana_basket':
            cv.line(qbez((-0.2, -0.1), (0, -0.48), (0.2, -0.1), 10), (150, 100, 56), 0.03)
            for i, (x, y, a) in enumerate([(-0.09, -0.16, 0.5), (0.0, -0.2, 0.0), (0.09, -0.15, -0.5), (-0.03, -0.12, 0.2)]):
                ban(x, y, a)
            cv.poly([(-0.22, -0.12), (0.22, -0.12), (0.17, 0.1), (-0.17, 0.1)], (190, 140, 80), OL, 0.016)
            for k in range(3):
                cv.line([(-0.2 + k * 0.012, -0.06 + k * 0.06), (0.2 - k * 0.012, -0.06 + k * 0.06)], (150, 100, 56), 0.012)
        else:
            cv.line([(0, -0.2), (0, -0.05)], (110, 80, 40), 0.03)
            for i, a in enumerate((-0.9, -0.45, 0.0, 0.45, 0.9)):
                ban(math.sin(a) * 0.1, -0.02 + abs(a) * 0.03, a + math.pi / 2 * 0.0 - a * 0.3)
    elif kind == 'peel':
        cv.ell(0, -0.015, 0.05, 0.025, (240, 200, 60), OL, 0.01)
        for a in (-0.9, 0.0, 0.9):
            cv.poly([(-0.02, -0.02), (0.02, -0.02), (math.sin(a) * 0.12, -0.02 + abs(math.cos(a)) * 0.0 + 0.02)],
                    (250, 214, 60), OL, 0.008)
        cv.circ(0, -0.03, 0.012, (110, 80, 40), None, 0, 6)
    elif kind == 'corn':
        cv.ell(0, -0.08, 0.05, 0.12, (252, 210, 60), OL, 0.012)
        for i in range(4):
            cv.line([(-0.03, -0.16 + i * 0.05), (0.03, -0.16 + i * 0.05)], (220, 170, 40), 0.008)
        cv.poly([(-0.05, 0.0), (-0.09, -0.16), (-0.01, -0.05)], (110, 180, 70), OL, 0.008)
        cv.poly([(0.05, 0.0), (0.09, -0.16), (0.01, -0.05)], (110, 180, 70), OL, 0.008)
    elif kind == 'banana_cake':
        # giant 3-layer birthday cake decorated with bananas (use scale ~2-3)
        cv.ell(0, 0.02, 0.42, 0.07, (240, 240, 240), OL, 0.012)
        for k, (w, h, col) in enumerate([(0.36, 0.2, (250, 220, 120)), (0.28, 0.17, (250, 200, 220)), (0.2, 0.15, (250, 230, 150))]):
            y0 = -sum(x[1] for x in [(0.36, 0.2), (0.28, 0.17), (0.2, 0.15)][:k])
            cv.poly([(-w, y0), (w, y0), (w, y0 - h), (-w, y0 - h)], col, OL, 0.014)
            for i in range(int(w * 22)):
                cv.circ(-w + 0.02 + i * (2 * w - 0.04) / max(1, int(w * 22) - 1), y0 - h, 0.022, (255, 252, 245), None, 0, 8)
        top = -0.52
        for x, a in ((-0.1, 0.6), (0.0, 0.0), (0.1, -0.6)):
            cv.push(); cv.tr(x, top - 0.03); cv.rot(a + math.pi / 2)
            pts = qbez((-0.14, -0.04), (0.0, 0.12), (0.14, -0.06), 10) + qbez((0.13, -0.1), (0.0, 0.04), (-0.13, -0.09), 10)
            cv.poly(pts, (252, 214, 50), OL, 0.012)
            cv.pop()
        cv.poly([(-0.012, top - 0.2), (0.012, top - 0.2), (0.012, top - 0.08), (-0.012, top - 0.08)], (90, 160, 230), None, 0)
        if var == 0:          # var=1: candle blown out (a little smoke)
            cv.ell(0, top - 0.23, 0.02, 0.035, (255, 190, 60), None, 0)
        else:
            cv.circ(0.01, top - 0.25, 0.015, (200, 200, 205), None, 0, 8)
        if var == 2:          # var=2: a big bite/dent full of cream after the face-plant
            cv.ell(-0.02, -0.25, 0.14, 0.1, (255, 252, 246), OL, 0.012)
    elif kind == 'cream':
        # cream splat (put it over a face after a cake gag)
        for (x, y, r) in ((0, 0, 0.12), (-0.1, 0.03, 0.07), (0.1, 0.04, 0.08), (0.03, -0.09, 0.07), (-0.06, -0.07, 0.06)):
            cv.circ(x, y, r, (255, 252, 246), OL, 0.01, 14)
        cv.circ(0.02, -0.12, 0.035, (220, 40, 60), OL, 0.008, 8)
    elif kind == 'carrot_top':
        # giant carrot still in the ground: dirt mound, orange shoulder and a big tuft of leaves
        for k, a in enumerate((-0.55, -0.2, 0.15, 0.5, 0.0)):
            cv.ell(math.sin(a) * 0.22, -0.32 - math.cos(a) * 0.1, 0.07, 0.24, (60 + 18 * (k % 2), 168, 64), OL, 0.012, a)
        cv.ell(0, -0.08, 0.2, 0.1, (252, 140, 36), OL, 0.016)
        cv.ell(0, 0.0, 0.42, 0.1, (140, 96, 58), OL, 0.016)
        for (ox, r) in ((-0.3, 0.05), (0.25, 0.06), (0.05, 0.04)):
            cv.circ(ox, -0.02, r, (120, 82, 48), None, 0, 10)
    elif kind == 'gold_pot' and var == 3:
        # EMPTY pot worn UPSIDE DOWN like a helmet: origin = top of the pot, it hangs down 0.5 m over the head
        body = (64, 58, 54)
        cv.poly(bez((-0.26, 0.42), (-0.42, 0.2), (-0.32, 0.0), (0.0, 0.0), 10) +
                bez((0.0, 0.0), (0.32, 0.0), (0.42, 0.2), (0.26, 0.42), 10), body, OL, 0.016)
        cv.ell(0, 0.42, 0.29, 0.07, shade(body, 1.3), OL, 0.014)
        cv.ell(-0.12, 0.16, 0.05, 0.1, shade(body, 1.6), None, 0, -0.3)
        for sx in (-1, 1):
            cv.ell(sx * 0.33, 0.3, 0.05, 0.07, shade(body, 1.2), OL, 0.012)
    elif kind == 'gold_pot':
        # EP007 treasure pot (base at ground, ~0.5 m tall at scale 1). var 0 closed + glowing coins peeking,
        # var 1 lid off: full of shiny rainbow SEEDS, var 2 empty (hat gag: worn upside down, use rot)
        body = (64, 58, 54)
        cv.poly(bez((-0.26, -0.42), (-0.42, -0.2), (-0.32, 0.0), (0.0, 0.0), 10) +
                bez((0.0, 0.0), (0.32, 0.0), (0.42, -0.2), (0.26, -0.42), 10), body, OL, 0.016)
        cv.ell(0, -0.42, 0.29, 0.07, shade(body, 1.3), OL, 0.014)
        cv.ell(-0.12, -0.22, 0.05, 0.1, shade(body, 1.6), None, 0, 0.3)
        for sx in (-1, 1):
            cv.ell(sx * 0.33, -0.3, 0.05, 0.07, shade(body, 1.2), OL, 0.012)
        if var == 0:
            for k in range(6):
                cv.circ(-0.2 + k * 0.08, -0.46 - 0.04 * (k % 2), 0.055, (255, 206, 50), OL, 0.008, 10)
            cv.ell(0, -0.5, 0.25, 0.06, (230, 180, 60), OL, 0.012)
            cv.circ(0, -0.57, 0.04, (255, 214, 70), OL, 0.01, 10)
        elif var == 1:
            cv.ell(0, -0.43, 0.25, 0.055, (40, 34, 30), None, 0)
            for k in range(14):
                a = k * 2.4
                cv.circ(math.cos(a) * 0.17 * (k % 3 + 1) / 3, -0.45 + math.sin(a) * 0.03 - 0.02 * (k % 2), 0.035,
                        [(236, 64, 64), (250, 150, 50), (252, 222, 70), (96, 196, 90), (70, 150, 236), (90, 96, 210), (170, 100, 220)][k % 7], OL, 0.006, 8)
    elif kind == 'pot_lid':
        cv.ell(0, -0.04, 0.25, 0.06, (230, 180, 60), OL, 0.012)
        cv.circ(0, -0.11, 0.04, (255, 214, 70), OL, 0.01, 10)
    elif kind == 'seeds':
        # a handful of rainbow seeds
        for k in range(7):
            a = k * 0.9
            cv.circ(math.cos(a) * 0.05, -0.04 + math.sin(a) * 0.03, 0.03,
                    [(236, 64, 64), (250, 150, 50), (252, 222, 70), (96, 196, 90), (70, 150, 236), (90, 96, 210), (170, 100, 220)][k], OL, 0.006, 8)
    elif kind == 'boulder':
        # big round red canyon boulder; centred (roll with radius 0.5 at scale 1)
        cv.circ(0, 0, 0.5, (190, 104, 72), OL, 0.022, 28)
        cv.ell(-0.16, -0.18, 0.16, 0.1, (214, 136, 100), None, 0, -0.4)
        for (x, y) in ((0.18, 0.12), (-0.2, 0.2), (0.25, -0.2)):
            cv.circ(x, y, 0.06, (160, 86, 60), None, 0, 10)
    elif kind == 'plank':
        cv.poly([(-0.45, -0.05), (0.45, -0.05), (0.45, 0.05), (-0.45, 0.05)], (170, 120, 70), OL, 0.012)
        for x in (-0.3, 0.1, 0.32):
            cv.line([(x, -0.03), (x + 0.1, -0.02)], (120, 82, 48), 0.008)
    elif kind == 'umbrella_flip':
        # umbrella blown INSIDE OUT by the wind
        cv.line([(0, 0.05), (0, -0.8)], (100, 70, 40), 0.02)
        cv.poly(ell_pts(0, -0.8, 0.42, 0.28, 0, 20, 0, math.pi) + [(-0.42, -0.8), (0.42, -0.8)], (90, 170, 70), OL, 0.016)
        cv.poly([(-0.42, -0.8), (-0.52, -1.0), (-0.3, -0.86)], (90, 170, 70), OL, 0.012)
        cv.poly([(0.42, -0.8), (0.52, -1.0), (0.3, -0.86)], (90, 170, 70), OL, 0.012)
        for k in (-0.21, 0, 0.21):
            cv.line([(0, -0.6), (k, -0.8)], (60, 130, 50), 0.01)
    elif kind == 'rope':
        # coiled rope (hold) ; var 1 = a long rope line thrown to the right (2 m)
        if var == 1:
            cv.line(qbez((0, -0.05), (1.0, -0.6), (2.0, 0.1), 16), (200, 160, 100), 0.03)
        else:
            for k in range(3):
                cv.ell(0, -0.12, 0.12 - k * 0.025, 0.1 - k * 0.02, None if False else (200, 160, 100), OL, 0.01)
    elif kind == 'mirror':
        cv.line([(0, 0.04), (0, -0.16)], (150, 96, 50), 0.035)
        cv.ell(0, -0.32, 0.15, 0.18, (220, 170, 70), OL, 0.014)
        cv.ell(0, -0.32, 0.12, 0.15, (190, 226, 244), None, 0)
        cv.line([(-0.06, -0.4), (0.03, -0.24)], (250, 252, 255), 0.02)
    elif kind == 'butterfly':
        f = 0.5 + 0.5 * math.sin(var * 1.7)
        for sx in (-1, 1):
            cv.ell(sx * 0.07 * (0.4 + f * 0.6), -0.06, 0.07 * (0.4 + f * 0.6), 0.08, (250, 130, 60), OL, 0.008)
            cv.ell(sx * 0.05 * (0.4 + f * 0.6), 0.02, 0.05 * (0.4 + f * 0.6), 0.05, (250, 200, 60), OL, 0.008)
        cv.ell(0, -0.02, 0.015, 0.08, (60, 40, 30), None, 0)
    elif kind == 'beehive':
        for k in range(5):
            r = 0.2 - abs(k - 2) * 0.04
            cv.ell(0, -0.08 - k * 0.1, r, 0.065, (226, 170, 60) if k % 2 else (240, 190, 80), OL, 0.01)
        cv.circ(0, -0.18, 0.04, (80, 50, 30), None, 0, 8)
    elif kind == 'bees':
        # a little angry swarm (var animates it); var >= 100 = ONE bee
        for k in range(7 if var < 100 else 1):
            a = var * 0.9 + k * 0.9
            x, y = math.cos(a) * 0.35 * (0.6 + 0.4 * math.sin(k)), math.sin(a * 1.4) * 0.22
            cv.circ(x, y, 0.045, (250, 200, 40), OL, 0.008, 8)
            cv.line([(x - 0.02, y), (x + 0.02, y)], (40, 30, 20), 0.012)
            cv.ell(x - 0.01, y - 0.05, 0.03, 0.02, (236, 246, 255), OL, 0.004)
    elif kind == 'lantern_balloon':
        # big paper lantern balloon (base = bottom of the hanging rope, ~3.2 m tall at scale 1)
        cv.line([(0, 0.0), (0, -1.5)], (200, 160, 100), 0.03)
        cv.ell(0, -2.4, 0.75, 0.95, (240, 96, 70), OL, 0.025)
        for k in (-0.45, 0.0, 0.45):
            cv.line(qbez((k, -1.55), (k * 1.6, -2.4), (k, -3.25), 10), (200, 60, 50), 0.02)
        cv.poly([(-0.45, -1.55), (0.45, -1.55), (0.3, -1.4), (-0.3, -1.4)], (250, 210, 80), OL, 0.012)
        cv.ell(-0.25, -2.7, 0.12, 0.22, (255, 190, 150), None, 0, 0.3)
        cv.poly([(-0.25, -3.25), (0.25, -3.25), (0.18, -3.4), (-0.18, -3.4)], (250, 210, 80), OL, 0.012)
    elif kind == 'trophy':
        cv.poly([(-0.12, 0.02), (0.12, 0.02), (0.08, -0.06), (-0.08, -0.06)], (150, 96, 50), OL, 0.01)
        cv.line([(0, -0.06), (0, -0.16)], (250, 200, 50), 0.03)
        cv.poly(ell_pts(0, -0.26, 0.15, 0.13, 0, 16, 0, math.pi) + [(-0.15, -0.3), (0.15, -0.3)], (250, 200, 50), OL, 0.012)
        for sx in (-1, 1):
            cv.line(qbez((sx * 0.14, -0.28), (sx * 0.24, -0.26), (sx * 0.12, -0.18), 6), (250, 200, 50), 0.02)
        cv.circ(-0.05, -0.28, 0.025, (255, 244, 180), None, 0, 8)
    elif kind == 'party_hat':
        col = [(240, 80, 80), (80, 160, 240), (250, 200, 60), (120, 210, 90)][var % 4]
        cv.poly([(-0.13, 0.0), (0.13, 0.0), (0.0, -0.36)], col, OL, 0.012)
        cv.circ(0, -0.37, 0.04, (255, 255, 255), OL, 0.008, 8)
        for k in range(3):
            cv.circ(-0.05 + k * 0.05, -0.08 - k * 0.08, 0.02, (255, 255, 255), None, 0, 6)
    elif kind == 'autumn_leaf':
        col = [(236, 120, 40), (220, 70, 40), (250, 180, 50), (200, 90, 50)][var % 4]
        cv.poly([(0, 0.02), (-0.08, -0.06), (-0.1, -0.14), (-0.04, -0.12), (0, -0.2), (0.04, -0.12), (0.1, -0.14), (0.08, -0.06)], col, OL, 0.008)
        cv.line([(0, 0.04), (0, -0.16)], shade(col, 0.7), 0.008)
    elif kind == 'football':
        # classic black & white football, CENTRED (roll with radius=0.13)
        cv.circ(0, 0, 0.13, (252, 252, 252), OL, 0.014, 24)
        a0 = var * 0.0
        cv.poly([(math.cos(a0 + k * 1.2566 - 1.57) * 0.05, math.sin(a0 + k * 1.2566 - 1.57) * 0.05) for k in range(5)], (30, 30, 34), None, 0)
        for k in range(5):
            a = a0 + k * 1.2566 - 1.57
            cx_, cy_ = math.cos(a) * 0.11, math.sin(a) * 0.11
            cv.poly([(cx_ + math.cos(a + j * 1.2566) * 0.03, cy_ + math.sin(a + j * 1.2566) * 0.03) for j in range(5)], (30, 30, 34), None, 0)
            cv.line([(math.cos(a) * 0.05, math.sin(a) * 0.05), (cx_ * 0.75, cy_ * 0.75)], (120, 120, 126), 0.006)
        cv.circ(-0.045, -0.06, 0.025, (255, 255, 255), None, 0, 8)
    elif kind == 'whistle':
        cv.ell(0, -0.04, 0.06, 0.045, (250, 200, 50), OL, 0.01)
        cv.poly([(0.03, -0.07), (0.12, -0.07), (0.12, -0.04), (0.03, -0.04)], (250, 200, 50), OL, 0.008)
        cv.circ(-0.01, -0.04, 0.018, (90, 70, 30), None, 0, 8)
    elif kind in ('ycard', 'rcard'):
        col = (252, 216, 40) if kind == 'ycard' else (230, 50, 50)
        cv.poly([(-0.07, -0.26), (0.07, -0.26), (0.07, -0.04), (-0.07, -0.04)], col, OL, 0.012)
        cv.line([(-0.04, -0.22), (0.02, -0.24)], shade(col, 1.25), 0.012)
    elif kind == 'lotus':
        cv.ell(0, 0, 0.2, 0.06, (80, 160, 70), OL, 0.01)
        for k in range(7):
            a = math.pi * (0.1 + 0.8 * k / 6)
            cv.ell(-math.cos(a) * 0.1, -0.04 - math.sin(a) * 0.08, 0.04, 0.09, (250, 160, 200), OL, 0.006, -math.cos(a) * 0.9)
        cv.circ(0, -0.06, 0.03, (252, 220, 80), None, 0, 8)
    elif kind == 'frog':
        # cartoon frog sitting (base at bottom, ~0.4 m tall at scale 1); var 1 = tongue out, var 2 = happy with lotus
        g = (110, 200, 80)
        cv.ell(0, -0.14, 0.2, 0.15, g, OL, 0.014)
        cv.ell(0, -0.1, 0.12, 0.09, (230, 240, 160), None, 0)
        for sx in (-1, 1):
            cv.ell(sx * 0.17, -0.03, 0.09, 0.04, g, OL, 0.01)
            cv.circ(sx * 0.09, -0.32, 0.065, g, OL, 0.012, 14)
            cv.circ(sx * 0.09, -0.32, 0.045, (255, 255, 255), None, 0, 12)
            cv.circ(sx * 0.09 + 0.01, -0.315, 0.025, (30, 24, 20), None, 0, 10)
        if var == 1:
            cv.line(qbez((0, -0.2), (0.08, -0.12), (0.03, -0.04), 6), (230, 90, 110), 0.035)
        else:
            cv.line(qbez((-0.09, -0.22), (0, -0.17), (0.09, -0.22), 6), OL, 0.012)
        if var == 2:
            cv.push(); cv.tr(0.0, -0.42); cv.sc(0.8); draw_item(cv, 'lotus'); cv.pop()
    elif kind == 'goal_gloves':
        for sx in (-1, 1):
            cv.ell(sx * 0.08, -0.05, 0.07, 0.08, (250, 140, 40), OL, 0.01)
    elif kind == 'bell':
        draw_bell(cv, var)
    elif kind == 'bell_soft':
        draw_bell(cv, 1)
    elif kind == 'cane_stalk':
        # piece of sugarcane (gannah) held upright, ~0.7 m
        c = (150, 176, 72)
        cv.line([(0, 0.05), (0.02, -0.7)], OL, 0.075)
        cv.line([(0, 0.05), (0.02, -0.7)], c, 0.05)
        for j in range(1, 5):
            y = -0.15 * j
            cv.line([(-0.03, y), (0.04, y)], shade(c, 0.65), 0.015)
        cv.poly(qbez((0.02, -0.68), (0.2, -0.85), (0.32, -0.7), 6) + [(0.04, -0.64)], (80, 160, 60), OL, 0.006)
        cv.poly(qbez((0.02, -0.66), (-0.16, -0.86), (-0.3, -0.76), 6) + [(0.0, -0.62)], (100, 170, 60), OL, 0.006)
    elif kind in ('icecream_truck', 'truck_counter'):
        cv.push()
        if var >= 10:
            cv.sc(-1, 1)
        (draw_icecream_truck if kind == 'icecream_truck' else draw_truck_counter)(cv, var % 10)
        cv.pop()
    elif kind == 'ice_block':
        # big block of ice (1.6 x 0.9 m, side view) - anchor bottom centre
        cv.poly([(-0.8, 0), (0.8, 0), (0.8, -0.9), (-0.8, -0.9)], (200, 232, 250), OL, 0.025)
        cv.poly([(-0.8, -0.9), (0.8, -0.9), (0.65, -1.05), (-0.95, -1.05)], (226, 244, 255), OL, 0.02)
        cv.line([(-0.6, -0.2), (-0.2, -0.7)], (250, 252, 255), 0.05)
        cv.line([(0.1, -0.15), (0.35, -0.5)], (250, 252, 255), 0.04)
        if var == 1:      # melting: drips
            for k in range(4):
                cv.ell(-0.6 + k * 0.4, 0.04, 0.12, 0.04, (150, 210, 245), None, 0)
    elif kind == 'foam':
        # soap foam blob on a character (var = shape)
        rng = random.Random(var)
        for k in range(9):
            a = rng.uniform(0, 6.28)
            r = rng.uniform(0.0, 0.25)
            cv.circ(math.cos(a) * r, -math.sin(a) * r * 0.8, rng.uniform(0.09, 0.16), (252, 252, 255), (180, 200, 220), 0.01, 14)
    elif kind == 'scooter':
        # kick scooter facing right (var 10 = left), deck at 0.12 m, handle at 1.0 m
        cv.push()
        if var >= 10:
            cv.sc(-1, 1)
        cv.poly([(-0.55, -0.1), (0.4, -0.1), (0.4, -0.17), (-0.55, -0.17)], (240, 90, 60), OL, 0.012)
        cv.line([(0.4, -0.12), (0.55, -1.0)], (150, 150, 160), 0.035)
        cv.line([(0.45, -1.0), (0.68, -1.0)], (40, 40, 46), 0.045)
        for wx in (-0.5, 0.5):
            cv.circ(wx, -0.07, 0.08, (40, 40, 46), OL, 0.01, 12)
        cv.pop()
    elif kind == 'cone_stack':
        # pile of empty ice cream cones (var = how many 1..9)
        n = max(1, var or 6)
        for k in range(n):
            row = 0 if k < 4 else (1 if k < 7 else 2)
            j = k if row == 0 else (k - 4 if row == 1 else k - 7)
            x = (j - (3 - row) / 2) * 0.13
            y = -row * 0.1
            cv.push(); cv.tr(x, y); cv.rot(1.57 + 0.2 * (j % 2)); cv.poly([(-0.05, -0.08), (0.05, -0.08), (0, 0.1)], (220, 170, 100), OL, 0.01); cv.pop()
    elif kind == 'big_cone':
        # giant 3-scoop ice cream (0.9 m); var 1 = upside down (stuck on a head like a hat: scoops at the anchor)
        if var == 1:
            cv.push(); cv.tr(0, -1.05); cv.sc(1, -1); draw_item(cv, 'big_cone', 0); cv.pop()
            for k in range(4):
                cv.ell(-0.18 + k * 0.12, 0.02 + 0.06 * (k % 2), 0.035, 0.07, (250, 190, 210), None, 0)
            return
        cv.poly([(-0.18, -0.35), (0.18, -0.35), (0, 0.15)], (220, 170, 100), OL, 0.02)
        for i in range(-3, 4):
            cv.line([(i * 0.05 - 0.05, -0.3), (i * 0.05 + 0.08, -0.05)], (190, 140, 80), 0.012)
        for j, c in enumerate([(250, 190, 210), (250, 240, 200), (150, 100, 70)]):
            cv.circ(0, -0.45 - j * 0.2, 0.2 - j * 0.02, c, OL, 0.015)
        cv.circ(0.04, -0.98, 0.05, (220, 40, 60), OL, 0.01, 10)
    elif kind == 'melt':
        # puddle of melted ice cream
        cv.ell(0, 0, 0.45, 0.1, (250, 200, 214), OL, 0.012)
        cv.ell(0.2, -0.01, 0.15, 0.05, (250, 240, 210), None, 0)
    elif kind in ('car', 'truck'):
        cv.push()
        if var >= 10:
            cv.sc(-1, 1)
        (draw_car if kind == 'car' else draw_truck)(cv, var % 10)
        cv.pop()
    elif kind == 'pumpkin':
        c = (240, 130, 30)
        for dx_ in (-0.09, 0.09, 0.0):
            cv.ell(dx_, -0.15, 0.13, 0.15, c if dx_ else shade(c, 1.08), OL, 0.012)
        cv.line([(0, -0.29), (0.03, -0.36)], (90, 120, 50), 0.035)
    elif kind == 'orange':
        cv.circ(0, -0.07, 0.07, (250, 150, 40), OL, 0.01, 14)
        cv.ell(0.02, -0.14, 0.03, 0.015, (90, 170, 60), None, 0)
    elif kind == 'bone':
        c = (250, 246, 230)
        cv.limb([(-0.28, -0.1), (0.28, -0.1)], c, 0.09, OL, 0.012)
        for sx in (-1, 1):
            for dy in (-0.05, 0.05):
                cv.circ(sx * 0.3, -0.1 + dy, 0.07, c, OL, 0.012, 12)
    elif kind == 'photo':
        # Golu's collar tag picture: a clock tower and a house with a BLUE door, red roof
        cv.poly([(-0.22, -0.02), (0.22, -0.02), (0.22, -0.34), (-0.22, -0.34)], (250, 250, 244), OL, 0.012)
        cv.poly([(-0.19, -0.05), (0.19, -0.05), (0.19, -0.31), (-0.19, -0.31)], (170, 214, 236), None, 0)
        cv.poly([(-0.16, -0.05), (-0.08, -0.05), (-0.09, -0.26), (-0.15, -0.26)], (206, 190, 160), OL, 0.006)
        cv.poly([(-0.16, -0.26), (-0.08, -0.26), (-0.12, -0.31)], (70, 110, 150), None, 0)
        cv.circ(-0.12, -0.21, 0.025, (250, 250, 240), OL, 0.004, 8)
        cv.poly([(0.0, -0.05), (0.16, -0.05), (0.16, -0.16), (0.0, -0.16)], (240, 220, 180), OL, 0.006)
        cv.poly([(-0.02, -0.16), (0.18, -0.16), (0.08, -0.23)], (196, 80, 64), OL, 0.006)
        cv.poly([(0.05, -0.05), (0.11, -0.05), (0.11, -0.13), (0.05, -0.13)], (50, 110, 220), None, 0)
    elif kind == 'hat':
        hc = (110, 80, 54)
        cv.ell(0, -0.03, 0.26, 0.05, hc, OL, 0.012)
        cv.poly([(-0.15, -0.03), (-0.12, -0.2), (0.12, -0.2), (0.15, -0.03)], hc, OL, 0.012)
        cv.line([(-0.145, -0.07), (0.145, -0.07)], (40, 30, 24), 0.03)
    elif kind == 'sunglasses':
        for sx in (-1, 1):
            cv.ell(sx * 0.08, -0.05, 0.07, 0.05, (24, 24, 30), OL, 0.008)
        cv.line([(-0.02, -0.06), (0.02, -0.06)], (24, 24, 30), 0.015)
    elif kind == 'police_cap':
        cc = (40, 70, 160)
        cv.poly(ell_pts(0, -0.04, 0.17, 0.13, 0, 16, math.pi, 2 * math.pi), cc, OL, 0.012)
        cv.ell(0.03, -0.04, 0.19, 0.035, (24, 30, 60), OL, 0.01)
        cv.circ(0, -0.11, 0.03, (250, 210, 60), None, 0, 8)
    elif kind == 'pigeon':
        cv.ell(0, -0.16, 0.17, 0.1, (150, 156, 170), OL, 0.01)
        cv.circ(0.15, -0.28, 0.07, (120, 126, 140), OL, 0.01, 10)
        cv.poly([(0.21, -0.29), (0.28, -0.27), (0.21, -0.26)], (230, 160, 60), None, 0)
        fw = 1 if var % 2 else -1
        cv.poly([(-0.05, -0.2), (0.08, -0.2), (0.0, -0.2 - 0.25 * fw)], (180, 186, 200), OL, 0.008)
    elif kind == 'shopping_bag':
        c = [(240, 90, 90), (90, 160, 230), (250, 200, 60), (120, 200, 120)][var % 4]
        cv.poly([(-0.12, 0.25), (0.12, 0.25), (0.13, 0.02), (-0.13, 0.02)], c, OL, 0.01)
        cv.line(qbez((-0.06, 0.03), (0, -0.06), (0.06, 0.03), 6), OL, 0.012)
    elif kind == 'newspaper':
        cv.poly([(-0.18, -0.05), (0.18, -0.05), (0.18, -0.32), (-0.18, -0.32)], (236, 232, 220), OL, 0.01)
        for j in range(4):
            cv.line([(-0.14, -0.1 - j * 0.05), (0.14, -0.1 - j * 0.05)], (150, 150, 150), 0.012)
    elif kind == 'cone':
        cv.poly([(-0.2, 0), (0.2, 0), (0.2, -0.05), (-0.2, -0.05)], (240, 110, 30), OL, 0.01)
        cv.poly([(-0.14, -0.05), (0.14, -0.05), (0.02, -0.6), (-0.02, -0.6)], (250, 120, 30), OL, 0.012)
        cv.poly([(-0.1, -0.2), (0.1, -0.2), (0.08, -0.3), (-0.08, -0.3)], (250, 250, 246), None, 0)
    elif kind == 'big_kite':
        draw_big_kite(cv, var)
    elif kind == 'dragon_kite':
        draw_dragon_kite(cv, var)
    elif kind == 'mini_kite':
        # small diamond kite (Kiki's), anchor = bridle point at the bottom-centre
        c = [(240, 80, 80), (80, 160, 240), (250, 200, 50)][var % 3]
        cv.poly([(0, -0.62), (0.22, -0.36), (0, 0.0), (-0.22, -0.36)], c, OL, 0.014)
        cv.poly([(0, -0.62), (0.22, -0.36), (0, -0.36)], shade(c, 1.2), None, 0)
        cv.line([(0, -0.62), (0, 0.0)], (250, 236, 180), 0.012)
        cv.line([(-0.22, -0.36), (0.22, -0.36)], (250, 236, 180), 0.012)
        tail = qbez((0, 0), (0.2, 0.3), (-0.05, 0.7), 10)
        cv.line(tail, (90, 90, 96), 0.008)
        for j in (3, 6, 9):
            x, y = tail[j]
            cv.poly([(x, y), (x - 0.06, y - 0.04), (x - 0.06, y + 0.04)], (250, 200, 50), None, 0)
            cv.poly([(x, y), (x + 0.06, y - 0.04), (x + 0.06, y + 0.04)], (250, 200, 50), None, 0)
    elif kind == 'peach':
        cv.circ(0, -0.07, 0.075, (255, 168, 130), OL, 0.01, 14)
        cv.ell(-0.025, -0.09, 0.03, 0.04, (255, 210, 180), None, 0)
        cv.line([(0.0, -0.14), (0.0, -0.03)], (230, 120, 100), 0.008)
        cv.ell(0.035, -0.15, 0.03, 0.014, (90, 170, 60), None, 0, -0.5)
    elif kind == 'trophy_big':
        g = (250, 200, 50)
        cv.poly([(-0.2, 0), (0.2, 0), (0.16, -0.1), (-0.16, -0.1)], (120, 80, 50), OL, 0.012)
        cv.poly([(-0.05, -0.1), (0.05, -0.1), (0.04, -0.3), (-0.04, -0.3)], g, OL, 0.012)
        cv.poly(ell_pts(0, -0.42, 0.24, 0.2, 0, 20, 0, math.pi) + [(-0.26, -0.62), (0.26, -0.62)], g, OL, 0.014)
        for sx in (-1, 1):
            cv.line(qbez((sx * 0.22, -0.58), (sx * 0.38, -0.55), (sx * 0.2, -0.38), 8), g, 0.035)
        cv.circ(0, -0.47, 0.06, (255, 240, 160), None, 0, 10)
    elif kind == 'water_gun':
        c = [(240, 80, 80), (80, 150, 240), (250, 200, 50), (120, 200, 110)][var % 4]
        cv.poly([(-0.06, 0.02), (0.02, 0.02), (0.03, -0.1), (-0.05, -0.1)], shade(c, 0.8), OL, 0.01)
        cv.poly([(-0.1, -0.1), (0.24, -0.1), (0.24, -0.18), (-0.1, -0.18)], c, OL, 0.012)
        cv.circ(-0.04, -0.24, 0.07, (170, 220, 250), OL, 0.01, 14)
        cv.poly([(0.24, -0.12), (0.32, -0.12), (0.32, -0.16), (0.24, -0.16)], (60, 60, 66), None, 0)
    elif kind == 'water_balloon':
        c = [(240, 80, 80), (80, 150, 240), (250, 200, 50), (220, 110, 220)][var % 4]
        cv.ell(0, -0.1, 0.09, 0.11, c, OL, 0.01)
        cv.ell(-0.03, -0.13, 0.025, 0.04, shade(c, 1.35), None, 0)
        cv.poly([(-0.02, 0.0), (0.02, 0.0), (0.0, 0.03)], c, None, 0)
    elif kind == 'paint_splat':
        c = [(240, 80, 80), (80, 150, 240), (250, 200, 50), (220, 110, 220), (120, 90, 60)][var % 5]
        for k in range(7):
            a = k * 0.9
            cv.circ(math.cos(a) * 0.1, -0.05 + math.sin(a) * 0.08, 0.06 + 0.02 * (k % 2), c, None, 0, 10)
        cv.circ(0, -0.05, 0.1, c, None, 0, 14)
        cv.circ(0.05, 0.08, 0.025, c, None, 0, 8)
    elif kind == 'mud_ball':
        cv.circ(0, -0.07, 0.08, (110, 78, 48), OL, 0.01, 14)
        cv.circ(-0.02, -0.09, 0.025, (140, 102, 62), None, 0, 8)
    elif kind == 'general_cap':
        c = [(200, 40, 40), (50, 140, 70)][var % 2]
        cv.poly(ell_pts(0, -0.04, 0.17, 0.15, 0, 16, math.pi, 2 * math.pi), c, OL, 0.012)
        cv.ell(0.04, -0.04, 0.2, 0.04, shade(c, 0.6), OL, 0.01)
        cv.poly([(-0.04, -0.13), (0.0, -0.17), (0.04, -0.13), (0.0, -0.09)], (250, 210, 60), OL, 0.006)
    elif kind == 'bandage':
        cv.ell(0, -0.06, 0.1, 0.07, (250, 250, 246), OL, 0.01)
        cv.line([(-0.07, -0.1), (0.07, -0.02)], (230, 230, 226), 0.015)
        cv.line([(-0.02, -0.04), (0.02, -0.08)], (230, 80, 80), 0.02)
        cv.line([(-0.02, -0.08), (0.02, -0.04)], (230, 80, 80), 0.02)
    elif kind == 'sapling':
        cv.poly([(-0.12, 0), (0.12, 0), (0.09, -0.12), (-0.09, -0.12)], (170, 100, 60), OL, 0.01)
        cv.line([(0, -0.12), (0, -0.42)], (100, 150, 60), 0.02)
        for (a, y) in ((-1, -0.3), (1, -0.36), (-1, -0.42)):
            cv.ell(a * 0.06, y, 0.06, 0.03, (100, 190, 80), OL, 0.006, a * 0.4)
    elif kind == 'birdhouse':
        cv.line([(0, 0), (0, -0.6)], (130, 90, 56), 0.05)
        cv.poly([(-0.18, -0.6), (0.18, -0.6), (0.18, -0.92), (-0.18, -0.92)], (220, 170, 100), OL, 0.012)
        cv.poly([(-0.24, -0.9), (0.24, -0.9), (0.0, -1.12)], (196, 80, 64), OL, 0.012)
        cv.circ(0, -0.78, 0.07, (60, 40, 30), None, 0, 12)
    elif kind == 'golden_mango':
        cv.ell(0, -0.1, 0.1, 0.13, (255, 210, 50), OL, 0.012, 0.4)
        cv.ell(-0.03, -0.14, 0.035, 0.05, (255, 245, 170), None, 0, 0.4)
        cv.ell(0.05, -0.23, 0.05, 0.02, (90, 170, 60), None, 0, -0.5)
        for k in range(4):
            a = k * math.pi / 2 + 0.4
            cv.line([(math.cos(a) * 0.15, -0.1 + math.sin(a) * 0.15), (math.cos(a) * 0.2, -0.1 + math.sin(a) * 0.2)], (255, 236, 120), 0.012)
    elif kind == 'mango_slice':
        cv.poly(ell_pts(0, -0.03, 0.08, 0.05, 0, 12, math.pi, 2 * math.pi), (255, 200, 50), OL, 0.008)
        cv.line([(-0.08, -0.03), (0.08, -0.03)], (90, 160, 60), 0.012)
    elif kind == 'shovel':
        cv.line([(0, 0.25), (0, -0.55)], (150, 104, 64), 0.035)
        cv.poly([(-0.08, 0.25), (0.08, 0.25), (0.06, 0.45), (0, 0.5), (-0.06, 0.45)], (150, 156, 166), OL, 0.01)
        cv.line([(-0.07, -0.55), (0.07, -0.55)], (150, 104, 64), 0.03)
    elif kind == 'sandbag':
        cv.ell(0, -0.08, 0.2, 0.09, (210, 186, 140), OL, 0.012)
        cv.line([(-0.12, -0.1), (0.12, -0.1)], (170, 146, 100), 0.01)
    elif kind == 'plank_item':
        cv.poly([(-0.6, -0.04), (0.6, -0.04), (0.6, -0.14), (-0.6, -0.14)], (176, 120, 70), OL, 0.012)
    elif kind == 'water_jet':
        # a burst of water drops (var = phase)
        for k in range(6):
            ph = (var * 0.37 + k * 0.17) % 1.0
            cv.circ((k - 2.5) * 0.06, -0.05 - ph * 0.1, 0.04 + 0.02 * (k % 2), (190, 225, 250), (90, 150, 210), 0.006, 10)
    elif kind == 'fur_tuft':
        # tuft of PURPLE fur caught on something (clue)
        for k in range(5):
            a = -0.9 + k * 0.45
            cv.limb(qbez((0, 0), (math.sin(a) * 0.05, -0.05), (math.sin(a) * 0.1, -0.12), 6), (124, 74, 168), 0.035, OL, 0.008)
    elif kind == 'matka':
        # clay water pot (base on the ground / in the hands), var 1 = tipped (empty, a fly comes out)
        c = (196, 106, 60)
        cv.ell(0, -0.2, 0.2, 0.19, c, OL, 0.014)
        cv.poly([(-0.09, -0.36), (0.09, -0.36), (0.12, -0.44), (-0.12, -0.44)], c, OL, 0.012)
        cv.ell(0, -0.44, 0.12, 0.03, (90, 50, 30), OL, 0.008)
        cv.line([(-0.17, -0.22), (0.17, -0.22)], (240, 220, 180), 0.02)
        cv.line([(-0.15, -0.16), (0.15, -0.16)], (240, 220, 180), 0.012)
    elif kind == 'fly':
        # a tiny buzzing fly (var = flap phase)
        f = 0.5 + 0.5 * math.sin(var * 2.3)
        cv.ell(0, 0, 0.03, 0.022, (30, 30, 34), None, 0)
        for sx in (-1, 1):
            cv.ell(sx * 0.03, -0.025, 0.028, 0.012 + 0.012 * f, (220, 230, 245), OL, 0.004, sx * 0.4)
    elif kind == 'feather':
        cv.line([(0, 0.02), (0.02, -0.34)], (240, 230, 210), 0.012)
        cv.poly(qbez((0.0, -0.05), (-0.12, -0.2), (0.02, -0.36), 8) + qbez((0.02, -0.36), (0.12, -0.2), (0.01, -0.05), 8), (150, 104, 64), OL, 0.008)
        cv.ell(0.02, -0.3, 0.03, 0.05, (250, 248, 240), None, 0)
    elif kind == 'ticket':
        # sky-traffic ticket (challan)
        cv.poly([(-0.09, -0.02), (0.09, -0.02), (0.09, -0.26), (-0.09, -0.26)], (252, 246, 220), OL, 0.01)
        cv.poly([(-0.09, -0.22), (0.09, -0.22), (0.09, -0.26), (-0.09, -0.26)], (220, 60, 60), None, 0)
        for k in range(4):
            cv.line([(-0.06, -0.18 + k * 0.04), (0.06 - (k % 2) * 0.03, -0.18 + k * 0.04)], (110, 110, 120), 0.008)
    elif kind == 'drop':
        # a single big water drop (falls from the stalactites); var 1 = splash ring
        if var == 1:
            cv.line(ell_pts(0, 0, 0.12, 0.035, 0, 14), (170, 220, 250), 0.014)
        else:
            cv.poly(qbez((0, -0.12), (-0.07, -0.02), (0, 0.0), 6) + qbez((0, 0.0), (0.07, -0.02), (0, -0.12), 6), (150, 210, 250), (70, 130, 200), 0.008)
    elif kind == 'raincloud_puff':
        # small loose puff of cloud (sneeze cloudlet)
        for (ox, oy, r) in ((-0.1, 0, 0.09), (0, -0.05, 0.12), (0.1, 0, 0.09)):
            cv.circ(ox, oy - 0.1, r, (250, 252, 255), OL, 0.01, 14)
    elif kind == 'banana_lasso':
        # banana-peel tied rope: a loop flying out to the upper right (var = swing phase)
        a = math.sin(var * 0.5) * 0.2
        cv.line(qbez((0, -0.05), (0.5, -0.6 + a), (0.9, -0.9), 12), (200, 160, 100), 0.025)
        cv.line(ell_pts(1.0, -1.0, 0.18, 0.12, 0.3 + a, 18), (200, 160, 100), 0.025)
        cv.poly([(0.8, -0.86), (0.95, -0.82), (0.86, -0.72)], (250, 220, 70), OL, 0.008)
    elif kind == 'mail_bag':
        # mail satchel (on_actor at the hip) with an envelope badge
        cv.poly([(-0.2, -0.25), (0.2, -0.25), (0.22, 0.05), (-0.22, 0.05)], (60, 110, 200), OL, 0.012)
        cv.poly([(-0.2, -0.25), (0.2, -0.25), (0.16, -0.12), (-0.16, -0.12)], (46, 90, 170), OL, 0.01)
        cv.poly([(-0.06, -0.06), (0.06, -0.06), (0.06, 0.02), (-0.06, 0.02)], (250, 250, 245), OL, 0.006)
        for k in range(3):
            cv.poly([(-0.14 + k * 0.1, -0.25), (-0.06 + k * 0.1, -0.25), (-0.06 + k * 0.1, -0.33), (-0.14 + k * 0.1, -0.33)], (250, 250, 245), OL, 0.006)
    elif kind == 'mail_cart':
        # little red wooden mail cart (1.3 m long) with spoked wheels; var = wheel turn phase; +10 = facing left
        cv.push()
        if var >= 10:
            cv.sc(-1, 1)
            var -= 10
        cv.poly([(-0.65, -0.25), (0.65, -0.25), (0.6, -0.75), (-0.6, -0.75)], (214, 60, 50), OL, 0.016)
        cv.line([(-0.6, -0.5), (0.6, -0.5)], (180, 40, 36), 0.02)
        cv.text(0, -0.5, 'MAIL', 0.16, (255, 240, 200))
        cv.line([(0.65, -0.6), (1.05, -0.45)], (120, 80, 50), 0.035)
        for wx in (-0.42, 0.42):
            cv.circ(wx, -0.2, 0.2, (90, 60, 40), OL, 0.014, 18)
            for j in range(4):
                a = var * 0.9 + j * math.pi / 4
                cv.line([(wx - math.cos(a) * 0.17, -0.2 - math.sin(a) * 0.17), (wx + math.cos(a) * 0.17, -0.2 + math.sin(a) * 0.17)], (200, 160, 110), 0.015)
        cv.pop()
    elif kind == 'heart_letter':
        cv.sc(1.3)
        draw_item(cv, 'letter', 1)
    elif kind == 'berry':
        cv.circ(0, -0.04, 0.04, [(220, 40, 60), (80, 60, 170)][var % 2], OL, 0.008, 10)
        cv.circ(-0.012, -0.055, 0.01, (255, 220, 230), None, 0, 6)
    elif kind == 'acorn':
        cv.ell(0, -0.05, 0.05, 0.065, (190, 130, 70), OL, 0.01)
        cv.ell(0, -0.1, 0.065, 0.03, (120, 80, 46), OL, 0.008)
        cv.line([(0, -0.13), (0.02, -0.16)], (90, 60, 34), 0.012)
    elif kind == 'drawing':
        # a child-like drawing pinned up: the rabbit with a mail bag (var 1 = with a heart)
        cv.poly([(-0.22, -0.02), (0.22, -0.02), (0.22, -0.34), (-0.22, -0.34)], (252, 248, 236), OL, 0.01)
        cv.circ(0, -0.22, 0.05, (240, 236, 224), OL, 0.006, 10)
        cv.line([(-0.02, -0.26), (-0.03, -0.32)], OL, 0.008)
        cv.line([(0.02, -0.26), (0.04, -0.32)], OL, 0.008)
        cv.ell(0, -0.12, 0.04, 0.06, (52, 120, 214), OL, 0.006)
        if var == 1:
            cv.circ(0.14, -0.26, 0.03, (226, 40, 60), None, 0, 8)
    elif kind == 'party_lantern':
        cv.ell(0, -0.12, 0.09, 0.12, (250, 170, 60), OL, 0.01)
        cv.line([(0, -0.24), (0, -0.3)], OL, 0.01)
    elif kind == 'wood_chips':
        rng = random.Random(var)
        for k in range(8):
            cv.ell(rng.uniform(-0.25, 0.25), -rng.uniform(0, 0.4), 0.04, 0.02, (210, 160, 100), OL, 0.004, rng.uniform(0, 3))
    # ---------------- California kit (EP017)
    elif kind == 'surfboard':
        # var 0 = flat board seen from the front-ish (ridden, under the feet, 1.9 m), 1 = standing upright in the sand
        col, st = (250, 210, 60), (230, 70, 60)
        if var == 1:
            cv.poly(ell_pts(0, -0.95, 0.24, 0.95, 0, 28), col, OL, 0.016)
            cv.line([(0, -0.1), (0, -1.8)], st, 0.07)
            cv.poly([(-0.06, -0.02), (0.06, -0.02), (0, 0.12)], (40, 40, 50), None, 0)
        else:
            cv.poly(ell_pts(0, -0.04, 0.95, 0.09, 0, 28), col, OL, 0.016)
            cv.line([(-0.85, -0.04), (0.85, -0.04)], st, 0.035)
            cv.poly([(-0.7, 0.03), (-0.6, 0.03), (-0.66, 0.15)], (40, 40, 50), OL, 0.008)
    elif kind == 'wave_curl':
        # big curling ocean wave (behind a surfer), ~3.4 m wide, 2.4 m tall, base at y=0. var = animation phase 0..9
        ph = var * 0.6
        blue, deep, foam = (60, 150, 210), (40, 116, 186), (240, 250, 255)
        pts = [(-1.9, 0.1), (-1.9, -0.6 - 0.1 * math.sin(ph)), (-1.2, -1.5), (-0.2, -2.25), (0.8, -2.4), (1.5, -2.0), (1.55, -1.5),
               (1.15, -1.25), (1.0, -1.6), (0.5, -1.65), (0.2, -1.2), (0.5, -0.4), (1.9, 0.1)]
        cv.poly(pts, blue, OL, 0.02)
        cv.poly([(-1.4, 0.1), (-1.1, -1.0), (-0.2, -1.8), (0.3, -1.45), (0.1, -0.6), (1.2, 0.1)], deep, None, 0)
        for k in range(7):
            a = k * 0.5 + ph
            cv.circ(0.6 + math.cos(a) * 0.75, -1.95 + math.sin(a) * 0.35, 0.18 + 0.05 * math.sin(a * 2), foam, None, 0, 12)
        for k in range(9):
            x = -1.9 + k * 0.48
            cv.circ(x, 0.02 + 0.05 * math.sin(ph + k), 0.17, foam, None, 0, 10)
        for k in range(4):
            cv.line(qbez((-1.5 + k * 0.4, -0.3), (-1.0 + k * 0.4, -1.0 - k * 0.1), (-0.3 + k * 0.35, -1.5 - k * 0.1), 8), (130, 200, 240), 0.03)
    elif kind == 'tooth':
        # one shiny white crocodile tooth (~0.16 m), sparkles
        cv.poly([(-0.05, -0.14), (0.05, -0.14), (0.06, -0.1), (0.0, 0.03), (-0.06, -0.1)], (255, 255, 248), OL, 0.01)
        cv.ell(-0.02, -0.1, 0.012, 0.025, (220, 236, 250), None, 0)
        for (ox, oy, r) in ((0.09, -0.16, 0.035), (-0.08, -0.03, 0.025)):
            cv.poly([(ox, oy - r), (ox + r * 0.3, oy - r * 0.3), (ox + r, oy), (ox + r * 0.3, oy + r * 0.3), (ox, oy + r),
                     (ox - r * 0.3, oy + r * 0.3), (ox - r, oy), (ox - r * 0.3, oy - r * 0.3)], (255, 250, 180), None, 0)
    elif kind == 'skateboard':
        # skateboard seen from the side (var 10 = facing left), deck at ~0.1 m
        cv.push()
        if var >= 10:
            cv.sc(-1, 1)
        cv.poly([(-0.42, -0.1), (0.42, -0.1), (0.5, -0.16), (0.46, -0.14), (-0.46, -0.14), (-0.5, -0.16)], (110, 60, 200), OL, 0.012)
        cv.line([(-0.3, -0.13), (0.3, -0.13)], (250, 200, 50), 0.02)
        for wx in (-0.3, 0.3):
            cv.circ(wx, -0.04, 0.045, (250, 120, 60), OL, 0.008, 10)
        cv.pop()
    elif kind == 'crumb':
        cv.ell(0, -0.02, 0.05, 0.025, (220, 170, 100), OL, 0.006)
        cv.ell(0.06, -0.015, 0.025, 0.015, (230, 186, 120), OL, 0.004)
    elif kind == 'sandwich':
        cv.poly([(-0.14, -0.04), (0.14, -0.04), (0.0, -0.2)], (236, 196, 130), OL, 0.01)
        cv.line([(-0.1, -0.06), (0.1, -0.06)], (110, 190, 80), 0.03)
        cv.line([(-0.12, -0.04), (0.12, -0.04)], (240, 120, 100), 0.02)
    elif kind == 'bottle_cap':
        cv.ell(0, -0.02, 0.06, 0.025, (240, 70, 60), OL, 0.008)
        cv.ell(0, -0.03, 0.04, 0.015, (250, 150, 140), None, 0)
    elif kind == 'spoon':
        cv.line([(-0.12, 0.0), (0.06, -0.04)], (200, 206, 216), 0.02)
        cv.ell(0.1, -0.05, 0.05, 0.03, (214, 220, 230), OL, 0.008)
    elif kind == 'button':
        cv.circ(0, -0.04, 0.045, (80, 160, 240), OL, 0.008, 12)
        for (ox, oy) in ((-0.012, -0.05), (0.012, -0.05), (-0.012, -0.03), (0.012, -0.03)):
            cv.circ(ox, oy, 0.006, (40, 80, 140), None, 0, 6)
    elif kind == 'key':
        cv.circ(-0.06, -0.04, 0.035, None, (250, 200, 60), 0.018, 12)
        cv.line([(-0.03, -0.04), (0.1, -0.04)], (250, 200, 60), 0.02)
        cv.line([(0.07, -0.04), (0.07, -0.01)], (250, 200, 60), 0.015)
    elif kind == 'grapes':
        for (ox, oy) in ((0, -0.18), (-0.04, -0.14), (0.04, -0.14), (-0.06, -0.1), (0.0, -0.1), (0.06, -0.1), (-0.03, -0.06), (0.03, -0.06), (0, -0.02)):
            cv.circ(ox, oy, 0.035, (130, 60, 150), OL, 0.006, 10)
        cv.line([(0, -0.21), (0.02, -0.26)], (100, 80, 50), 0.012)
        cv.ell(0.05, -0.24, 0.04, 0.02, (90, 160, 70), None, 0, -0.4)
    elif kind == 'grape_tub':
        # big wooden grape-stomping tub full of purple grapes (base at 0, 0.75 m tall, 1.3 m wide)
        cv.poly([(-0.65, -0.72), (0.65, -0.72), (0.56, 0.0), (-0.56, 0.0)], (160, 110, 64), OL, 0.018)
        for y in (-0.55, -0.2):
            cv.line([(-0.64, y), (0.64, y)], (90, 90, 100), 0.04)
        cv.ell(0, -0.72, 0.65, 0.1, (110, 50, 120), OL, 0.012)
        for k in range(14):
            cv.circ(-0.55 + k * 0.085, -0.76 + 0.03 * math.sin(k * 2.1), 0.05, (140, 70, 160), OL, 0.005, 8)
    elif kind == 'firefly_jar':
        cv.poly([(-0.1, -0.28), (0.1, -0.28), (0.11, 0.0), (-0.11, 0.0)], (210, 236, 220), OL, 0.012)
        cv.poly([(-0.11, -0.32), (0.11, -0.32), (0.11, -0.27), (-0.11, -0.27)], (150, 110, 70), OL, 0.008)
        for (ox, oy) in ((-0.04, -0.08), (0.05, -0.15), (-0.02, -0.21), (0.03, -0.05)):
            cv.circ(ox, oy, 0.025, (255, 250, 140), None, 0, 8)
    elif kind == 'ranger_lantern':
        cv.poly([(-0.08, -0.06), (0.08, -0.06), (0.07, -0.26), (-0.07, -0.26)], (255, 230, 140), OL, 0.012)
        cv.poly([(-0.1, -0.26), (0.1, -0.26), (0.0, -0.33)], (60, 110, 60), OL, 0.01)
        cv.poly([(-0.1, 0.0), (0.1, 0.0), (0.08, -0.06), (-0.08, -0.06)], (60, 110, 60), OL, 0.01)
        cv.line(qbez((-0.06, -0.33), (0, -0.42), (0.06, -0.33), 6), OL, 0.012)
    elif kind == 'sand_castle':
        sd = (236, 200, 130)
        cv.poly([(-0.45, 0.0), (0.45, 0.0), (0.4, -0.3), (-0.4, -0.3)], sd, OL, 0.014)
        for ox in (-0.3, 0.0, 0.3):
            cv.poly([(ox - 0.12, -0.3), (ox + 0.12, -0.3), (ox + 0.1, -0.55 - (0.15 if ox == 0 else 0)), (ox - 0.1, -0.55 - (0.15 if ox == 0 else 0))], sd, OL, 0.012)
        cv.line([(0, -0.7), (0, -0.92)], (110, 80, 50), 0.015)
        cv.poly([(0, -0.92), (0.15, -0.86), (0, -0.8)], (240, 70, 70), None, 0)
        if var == 1:      # squashed flat
            pass
    elif kind == 'corn_cob':
        # big grilled corn on the cob (hold)
        cv.ell(0, -0.12, 0.06, 0.17, (252, 206, 60), OL, 0.012)
        for i in range(6):
            cv.line([(-0.045, -0.24 + i * 0.045), (0.045, -0.24 + i * 0.045)], (214, 160, 40), 0.008)
        for i in range(3):
            cv.line([(-0.03, -0.22 + i * 0.08), (0.03, -0.2 + i * 0.08)], (150, 90, 40), 0.01)
        cv.line([(0, 0.05), (0, -0.0)], (150, 110, 70), 0.025)
        if var == 1:      # bitten
            cv.circ(0.05, -0.2, 0.04, (250, 240, 214), None, 0, 10)
    elif kind == 'nest_shiny':
        # Coco's nest full of shiny lost things (var 1 = with the tooth on top glowing)
        cv.ell(0, -0.12, 0.75, 0.22, (150, 104, 60), OL, 0.018)
        for k in range(14):
            a = k * 0.45
            cv.line([(math.cos(a) * 0.7, -0.1 + math.sin(a) * 0.16), (math.cos(a + 0.8) * 0.6, -0.16 + math.sin(a + 0.8) * 0.18)], (120, 82, 46), 0.02)
        for (ox, col) in ((-0.42, (240, 70, 60)), (-0.2, (210, 216, 226)), (0.22, (80, 160, 240)), (0.44, (250, 200, 60)), (0.0, (250, 230, 90))):
            cv.circ(ox, -0.28, 0.06, col, OL, 0.006, 10)
            cv.circ(ox - 0.02, -0.3, 0.018, (255, 255, 255), None, 0, 6)
        cv.ell(0, -0.32, 0.7, 0.08, (130, 90, 50), None, 0)
        if var == 1:
            cv.poly([(-0.05, -0.5), (0.05, -0.5), (0.06, -0.46), (0.0, -0.33), (-0.06, -0.46)], (255, 255, 248), OL, 0.01)
    elif kind == 'cable_car':
        cv.push()
        if var >= 10:
            cv.sc(-1, 1)
        draw_cable_car(cv)
        cv.pop()
    elif kind == 'cable_front':
        # front grab pole + running board of the cable car (drawn in front of a rider standing on the step, x = rider)
        cv.poly([(-0.7, -0.4), (0.7, -0.4), (0.7, -0.52), (-0.7, -0.52)], (120, 84, 50), OL, 0.014)
        cv.line([(0.35, -0.5), (0.35, -2.9)], (230, 196, 70), 0.06)
    elif kind == 'air_balloon':
        draw_air_balloon(cv, var)
    elif kind == 'balloon_front':
        # front wall of the wicker basket (in front of the riders), rim at 1.1 m
        wk = (196, 150, 90)
        cv.poly([(-0.9, 0.0), (0.9, 0.0), (1.0, -1.1), (-1.0, -1.1)], wk, OL, 0.02)
        for k in range(5):
            cv.line([(-0.95 + k * 0.02, -0.25 - k * 0.2), (0.95 - k * 0.02, -0.25 - k * 0.2)], shade(wk, 0.8), 0.02)
        for k in range(-4, 5):
            cv.line([(k * 0.2, 0.0), (k * 0.22, -1.1)], shade(wk, 0.85), 0.012)
        cv.limb([(-1.02, -1.1), (1.02, -1.1)], (140, 96, 56), 0.08)
    # ---------------- ship kit (EP018)
    elif kind == 'sail_ship':
        cv.push()
        if var % 100 >= 10:
            cv.sc(-1, 1)
        draw_sail_ship(cv, var % 10, var >= 100)
        cv.pop()
    elif kind == 'cake_box':
        # wooden crate with a big label: picture of a turtle + '100' + a palm island (the GOAL)
        c = (196, 150, 96)
        cv.poly([(-0.55, 0.0), (0.55, 0.0), (0.55, -0.8), (-0.55, -0.8)], c, OL, 0.02)
        for y in (-0.27, -0.54):
            cv.line([(-0.55, y), (0.55, y)], shade(c, 0.8), 0.015)
        cv.poly([(-0.42, -0.12), (0.42, -0.12), (0.42, -0.68), (-0.42, -0.68)], (255, 250, 234), OL, 0.015)
        cv.ell(-0.18, -0.36, 0.13, 0.1, (124, 192, 88), OL, 0.008)
        cv.poly(ell_pts(-0.18, -0.4, 0.14, 0.12, 0, 12, math.pi, 2 * math.pi), (150, 100, 60), OL, 0.008)
        cv.circ(-0.03, -0.42, 0.05, (124, 192, 88), OL, 0.006, 8)
        cv.text(0.2, -0.52, '100', 0.17, (220, 60, 60))
        cv.poly([(0.08, -0.22), (0.34, -0.22), (0.21, -0.28)], (236, 214, 150), None, 0)
        cv.line([(0.21, -0.25), (0.23, -0.36)], (120, 90, 60), 0.012)
        cv.ell(0.25, -0.37, 0.07, 0.025, (60, 150, 70), None, 0)
        cv.poly([(-0.06, -0.8), (0.06, -0.8), (0.06, -0.86), (-0.06, -0.86)], (220, 60, 60), None, 0)
        cv.ell(-0.1, -0.86, 0.09, 0.05, (220, 60, 60), OL, 0.008, 0.4)
        cv.ell(0.1, -0.86, 0.09, 0.05, (220, 60, 60), OL, 0.008, -0.4)
    elif kind == 'big_cake':
        draw_big_cake(cv, var)
    elif kind == 'post_letter':
        # open letter with a big picture of the next stop (var 0 = route map with 3 stops, 1 = chocolate, 2 = strawberries,
        # 3 = turtle island)
        cv.poly([(-0.32, -0.02), (0.32, -0.02), (0.32, -0.46), (-0.32, -0.46)], (255, 252, 240), OL, 0.012)
        if var == 0:
            cv.poly([(-0.28, -0.06), (0.28, -0.06), (0.28, -0.42), (-0.28, -0.42)], (170, 214, 236), None, 0)
            pts = [(-0.24, -0.12), (-0.08, -0.32), (0.08, -0.14), (0.24, -0.34)]
            for k in range(len(pts) - 1):
                for j in range(4):
                    u = j / 4
                    cv.circ(lerp(pts[k][0], pts[k + 1][0], u), lerp(pts[k][1], pts[k + 1][1], u), 0.008, (200, 60, 60), None, 0, 6)
            cv.poly([(-0.12, -0.32), (-0.04, -0.32), (-0.08, -0.4)], (140, 90, 70), None, 0)
            cv.poly([(-0.09, -0.36), (-0.07, -0.36), (-0.08, -0.4)], (240, 110, 50), None, 0)
            cv.poly([(0.04, -0.12), (0.12, -0.12), (0.12, -0.18), (0.04, -0.18)], (240, 190, 140), None, 0)
            cv.ell(0.24, -0.36, 0.05, 0.03, (90, 160, 90), None, 0)
            cv.text(0.24, -0.39, 'X', 0.06, (220, 40, 40))
        elif var == 1:
            cv.poly([(-0.16, -0.08), (0.16, -0.08), (0.16, -0.4), (-0.16, -0.4)], (110, 66, 40), OL, 0.01)
            for x in (-0.05, 0.05):
                cv.line([(x, -0.08), (x, -0.4)], (80, 46, 30), 0.008)
            for y in (-0.19, -0.3):
                cv.line([(-0.16, y), (0.16, y)], (80, 46, 30), 0.008)
        elif var == 2:
            for (ox, oy) in ((-0.1, -0.2), (0.0, -0.3), (0.1, -0.2), (0.0, -0.14)):
                cv.poly([(ox - 0.06, oy - 0.04), (ox + 0.06, oy - 0.04), (ox, oy + 0.06)], (230, 50, 60), OL, 0.006)
                cv.poly([(ox - 0.04, oy - 0.04), (ox + 0.04, oy - 0.04), (ox, oy - 0.08)], (70, 170, 70), None, 0)
        else:
            cv.poly([(-0.28, -0.06), (0.28, -0.06), (0.28, -0.42), (-0.28, -0.42)], (170, 214, 236), None, 0)
            cv.poly(ell_pts(-0.04, -0.18, 0.16, 0.1, 0, 14, math.pi, 2 * math.pi), (90, 160, 90), OL, 0.006)
            cv.circ(0.15, -0.2, 0.05, (140, 180, 110), OL, 0.006, 8)
            cv.text(0.0, -0.33, '100', 0.1, (220, 60, 60))
    elif kind == 'telescope':
        cv.line([(-0.05, 0.0), (0.32, -0.12)], (180, 140, 60), 0.07)
        cv.line([(0.3, -0.115), (0.5, -0.18)], (200, 160, 70), 0.09)
        cv.circ(0.52, -0.19, 0.05, (170, 214, 236), OL, 0.008, 10)
    elif kind == 'barrel':
        cv.push(); cv.sc(1.0); _barrel(cv, var); cv.pop()
    elif kind == 'barrel_front':
        # only the front of the barrel (in front of someone hiding in it): body without the top
        c = (170, 116, 66)
        cv.poly([(-0.42, 0.0), (0.42, 0.0), (0.48, -0.42), (0.44, -0.8), (-0.44, -0.8), (-0.48, -0.42)], c, OL, 0.02)
        for y in (-0.12, -0.7):
            cv.line([(-0.44, y), (0.44, y)], (90, 90, 96), 0.04)
        for x in (-0.22, 0.0, 0.22):
            cv.line([(x, -0.02), (x, -0.78)], shade(c, 0.8), 0.012)
        cv.line(ell_pts(0, -0.8, 0.44, 0.09, 0, 14, 0.0, math.pi), OL, 0.02)
    elif kind == 'whale':
        # big friendly blue whale back + head rising from the water (var 1 = blowing a spout), base at the waterline
        b = (70, 110, 170)
        cv.poly(ell_pts(0, 0.0, 3.2, 1.3, 0, 30, math.pi, 2 * math.pi) + [(3.2, 0.0)], b, OL, 0.05)
        cv.poly(ell_pts(1.6, -0.3, 1.0, 0.25, 0, 16, 0, math.pi), (220, 230, 240), None, 0)
        cv.circ(2.0, -0.8, 0.14, (255, 255, 255), OL, 0.02, 10)
        cv.circ(2.04, -0.8, 0.07, (20, 20, 24), None, 0, 8)
        cv.line(qbez((2.3, -0.3), (2.7, -0.15), (3.0, -0.35), 8), OL, 0.04)
        cv.poly([(-3.0, -0.3), (-4.0, -1.4), (-3.4, -0.6), (-4.2, -0.2)], b, OL, 0.04)
        if var == 1:
            for k in range(7):
                a = -math.pi / 2 + (k - 3) * 0.25
                cv.line([(0.8, -1.3), (0.8 + math.cos(a) * 1.6, -1.3 + math.sin(a) * 2.2)], (220, 240, 252), 0.12)
                cv.circ(0.8 + math.cos(a) * 1.7, -1.3 + math.sin(a) * 2.3, 0.12, (220, 240, 252), None, 0, 8)
    elif kind == 'dolphin':
        # jumping grey-blue dolphin, nose to the right, ~1.8 m
        d = (120, 150, 190)
        cv.poly([(-0.9, 0.05), (-0.4, -0.2), (0.4, -0.25), (0.75, -0.15), (0.95, -0.12), (0.75, -0.05), (0.4, 0.05), (-0.4, 0.1)], d, OL, 0.02)
        cv.poly([(-0.2, -0.18), (0.0, -0.45), (0.15, -0.22)], d, OL, 0.015)
        cv.poly([(-0.9, 0.05), (-1.15, -0.15), (-1.05, 0.05), (-1.15, 0.22)], d, OL, 0.015)
        cv.poly([(-0.4, 0.08), (0.4, 0.04), (0.6, -0.02), (-0.3, 0.12)], (230, 236, 244), None, 0)
        cv.circ(0.55, -0.17, 0.035, (20, 20, 24), None, 0, 8)
        cv.line(qbez((0.62, -0.07), (0.78, -0.03), (0.9, -0.1), 6), OL, 0.012)
    elif kind == 'gondola':
        # long black gondola (facing right) with a red seat, base at the waterline, ~5 m
        cv.poly([(-2.5, -0.55), (-2.0, -0.2), (2.0, -0.2), (2.6, -0.65), (2.4, -0.1), (1.8, 0.1), (-1.8, 0.1), (-2.3, -0.1)], (30, 30, 36), OL, 0.03)
        cv.poly([(2.4, -0.6), (2.75, -0.95), (2.6, -0.5)], (220, 200, 120), OL, 0.015)
        cv.poly([(-0.6, -0.2), (0.6, -0.2), (0.5, -0.5), (-0.5, -0.5)], (190, 40, 50), OL, 0.015)
        cv.line([(-1.6, -0.3), (1.6, -0.3)], (220, 200, 120), 0.03)
    elif kind == 'choco':
        cv.poly([(-0.16, 0.0), (0.16, 0.0), (0.16, -0.32), (-0.16, -0.32)], (110, 66, 40), OL, 0.012)
        for x in (-0.05, 0.05):
            cv.line([(x, 0.0), (x, -0.32)], (80, 46, 30), 0.01)
        for y in (-0.11, -0.22):
            cv.line([(-0.16, y), (0.16, y)], (80, 46, 30), 0.01)
        cv.poly([(-0.17, -0.0), (0.17, -0.0), (0.17, -0.12), (-0.17, -0.12)], (230, 60, 60), OL, 0.01)
    elif kind == 'strawberries':
        cv.poly([(-0.26, 0.0), (0.26, 0.0), (0.3, -0.18), (-0.3, -0.18)], (200, 160, 100), OL, 0.012)
        for k in range(7):
            ox, oy = -0.2 + k * 0.066, -0.2 - 0.05 * (k % 2)
            cv.poly([(ox - 0.05, oy - 0.04), (ox + 0.05, oy - 0.04), (ox, oy + 0.05)], (230, 50, 60), OL, 0.006)
            cv.poly([(ox - 0.035, oy - 0.04), (ox + 0.035, oy - 0.04), (ox, oy - 0.08)], (70, 170, 70), None, 0)
    elif kind == 'knit_hat':
        # pink knitted HALF hat (the missing right half of Halfbeard's tricorn), with a pompom
        cv.poly([(0.0, 0.0), (0.42, -0.02), (0.36, -0.2), (0.0, -0.36)], (240, 140, 170), OL, 0.012)
        for j in range(3):
            cv.line([(0.04, -0.06 - j * 0.09), (0.36, -0.05 - j * 0.06)], (250, 190, 210), 0.012)
        cv.circ(0.12, -0.36, 0.06, (255, 220, 236), OL, 0.008, 10)
    elif kind == 'mop':
        cv.line([(0.0, 0.0), (0.0, -1.2)], (190, 150, 100), 0.04)
        for k in range(7):
            cv.line([(-0.02, 0.0), (-0.16 + k * 0.05, 0.16)], (240, 236, 220), 0.03)
    elif kind == 'flour':
        rng = random.Random(var)
        for k in range(14):
            cv.circ(rng.uniform(-0.45, 0.45), -rng.uniform(0.0, 0.7), rng.uniform(0.06, 0.16), (252, 250, 244), None, 0, 10)
    elif kind == 'frosting':
        for (ox, oy, r) in ((0.0, 0.0, 0.07), (0.06, -0.03, 0.05), (-0.05, 0.03, 0.045)):
            cv.circ(ox, oy, r, (250, 200, 220), None, 0, 10)
    elif kind == 'eye_patch':
        cv.ell(0, -0.04, 0.07, 0.06, (20, 20, 24), OL, 0.008)
        cv.line([(-0.2, -0.08), (0.2, -0.08)], (20, 20, 24), 0.012)
    elif kind == 'anchor':
        cv.line([(0, 0.0), (0, -0.6)], (90, 90, 100), 0.06)
        cv.circ(0, -0.65, 0.07, None, (90, 90, 100), 0.03, 10)
        cv.line(qbez((-0.3, -0.15), (0, 0.15), (0.3, -0.15), 10), (90, 90, 100), 0.06)
        cv.line([(-0.18, -0.48), (0.18, -0.48)], (90, 90, 100), 0.05)
    elif kind == 'sunglasses_big':
        for sx in (-1, 1):
            cv.ell(sx * 0.1, -0.05, 0.09, 0.06, (30, 30, 40), OL, 0.01)
        cv.line([(-0.02, -0.06), (0.02, -0.06)], (30, 30, 40), 0.02)
    elif kind.split('#')[0] in _bird_kinds():
        from .birdworld import draw_bird_item
        draw_bird_item(cv, kind, var)
    elif kind.split('#')[0] in _stripe_kinds():
        from .stripeworld import draw_stripe_item
        draw_stripe_item(cv, kind, var)
    elif kind.split('#')[0] in _party_kinds():
        from .partyworld import draw_party_item
        draw_party_item(cv, kind, var)
    elif kind.split('#')[0] in _santa_kinds():
        from .santaworld import draw_santa_item
        draw_santa_item(cv, kind, var)
    elif kind in _tower_kinds():
        from .towerworld import draw_tower_item
        draw_tower_item(cv, kind, var)
    elif kind in _ant_kinds():
        from .antworld import draw_ant_item
        draw_ant_item(cv, kind, var)
    elif kind in _reef_kinds():
        from .reefworld import draw_reef_item
        draw_reef_item(cv, kind, var)
    elif kind in _sea_kinds():
        from .seaworld import draw_sea_item
        draw_sea_item(cv, kind, var)
    elif kind in _hide_kinds():
        from .hideworld import draw_hide_item
        draw_hide_item(cv, kind, var)
    elif kind in _tiny_kinds():
        from .tinyworld import draw_tiny_item
        draw_tiny_item(cv, kind, var)
    else:
        cv.circ(0, -0.03, 0.06, (200, 200, 200), OL, 0.012)


def draw_bell(cv, var=0, swing=0.0):
    """big brass bell, base (rim) at y=0, ~0.62 m tall at scale 1 with the hanging loop on top.
    var 0 = shiny bell, 1 = bell with a soft FLOWER pad on the clapper (gentle ring), 2 = dented/upside down look not used."""
    gold = (236, 184, 52)
    cv.circ(0, -0.6, 0.06, None if False else gold, OL, 0.014, 14)
    cv.circ(0, -0.6, 0.03, (120, 90, 40), None, 0, 10)
    pts = [(-0.3, 0.0), (-0.26, -0.08), (-0.2, -0.3), (-0.16, -0.48), (-0.06, -0.55), (0.06, -0.55), (0.16, -0.48), (0.2, -0.3), (0.26, -0.08), (0.3, 0.0)]
    cv.poly(pts + [(0.3, 0.03), (-0.3, 0.03)], gold, OL, 0.016)
    cv.line([(-0.27, -0.05), (0.27, -0.05)], shade(gold, 0.75), 0.03)
    cv.line([(-0.19, -0.32), (0.19, -0.32)], shade(gold, 0.8), 0.02)
    cv.ell(-0.1, -0.36, 0.04, 0.12, (255, 236, 150), None, 0, 0.2)
    # clapper
    cx = math.sin(swing) * 0.06
    if var == 1:
        for k in range(6):
            a = k * math.pi / 3
            cv.circ(cx + math.cos(a) * 0.06, 0.09 + math.sin(a) * 0.05, 0.05, (250, 130, 180) if k % 2 else (252, 230, 90), OL, 0.008, 10)
        cv.circ(cx, 0.09, 0.04, (255, 255, 255), OL, 0.008, 10)
    else:
        cv.circ(cx, 0.08, 0.055, shade(gold, 0.7), OL, 0.012, 12)


CAR_COLS = [(230, 60, 60), (60, 120, 220), (250, 196, 40), (90, 190, 110), (240, 240, 236), (160, 90, 200)]


def draw_car(cv, var=0):
    """small cartoon car seen from the side, facing RIGHT, ~3.4 m long, base on the ground"""
    c = CAR_COLS[var % len(CAR_COLS)]
    cv.poly([(-1.7, -0.3), (1.7, -0.3), (1.75, -0.85), (1.2, -0.95), (0.7, -1.45), (-0.9, -1.45), (-1.4, -0.95), (-1.75, -0.85)], c, OL, 0.03)
    cv.poly([(0.55, -0.98), (0.95, -0.98), (0.6, -1.36), (0.05, -1.36), (0.05, -0.98)], (170, 214, 236), OL, 0.015)
    cv.poly([(-0.85, -0.98), (-0.08, -0.98), (-0.08, -1.36), (-0.75, -1.36)], (170, 214, 236), OL, 0.015)
    _driver(cv, 0.42, -1.0)
    cv.circ(1.66, -0.72, 0.09, (255, 236, 150), OL, 0.01, 10)
    cv.poly([(-1.75, -0.6), (-1.6, -0.6), (-1.6, -0.75), (-1.75, -0.75)], (230, 40, 40), None, 0)
    cv.line([(-0.1, -0.8), (0.15, -0.8)], shade(c, 0.6), 0.04)
    for wx in (-1.05, 1.05):
        cv.circ(wx, -0.3, 0.3, (40, 40, 46), OL, 0.02, 16)
        cv.circ(wx, -0.3, 0.13, (190, 190, 196), None, 0, 10)


def draw_truck(cv, var=0):
    """vegetable truck facing RIGHT (~5.2 m): cab on the right, open bed (floor at 0.9 m, sides up to 1.45 m) full of
    pumpkins (var 0) or empty (var 1). Riders sit IN the bed (draw the truck in front of them)."""
    cab = (60, 150, 90)
    cv.poly([(1.1, -0.45), (2.6, -0.45), (2.6, -1.3), (2.2, -2.1), (1.1, -2.1)], cab, OL, 0.03)
    cv.poly([(1.35, -1.35), (2.25, -1.35), (2.0, -1.9), (1.35, -1.9)], (170, 214, 236), OL, 0.015)
    _driver(cv, 1.75, -1.38)
    cv.circ(2.55, -0.85, 0.1, (255, 236, 150), OL, 0.01, 10)
    cv.poly([(-2.6, -0.45), (1.1, -0.45), (1.1, -0.9), (-2.6, -0.9)], (90, 90, 96), OL, 0.02)
    if var == 0:
        for j in range(9):
            x = -2.3 + j * 0.42
            cv.push(); cv.tr(x, -1.3 - 0.1 * (j % 2)); cv.sc(1.3); draw_item(cv, 'pumpkin'); cv.pop()
    wood = (190, 140, 80)
    cv.poly([(-2.6, -0.85), (1.1, -0.85), (1.1, -1.45), (-2.6, -1.45)], wood, OL, 0.025)
    for j in range(5):
        x = -2.6 + j * 0.92
        cv.line([(x, -0.85), (x, -1.45)], shade(wood, 0.75), 0.03)
    cv.line([(-2.6, -1.15), (1.1, -1.15)], shade(wood, 0.8), 0.02)
    for wx in (-1.7, 1.8):
        cv.circ(wx, -0.38, 0.38, (40, 40, 46), OL, 0.02, 16)
        cv.circ(wx, -0.38, 0.16, (190, 190, 196), None, 0, 10)


def draw_icecream_truck(cv, var=0):
    """Pando's ice cream truck facing RIGHT (~5.6 m long, 3.0 m high + a giant cone on the roof).
    Serving window on the side x -2.2..0.0, y -1.45..-2.55 (the freezer inside is frosty blue). var 0 = empty cab,
    1 = Pando driving (panda head in the cab window). Draw 'truck_counter' in front of a character standing in the window."""
    pink, white = (250, 160, 190), (252, 250, 246)
    cv.poly([(-2.8, -0.45), (1.2, -0.45), (1.2, -3.0), (-2.8, -3.0)], white, OL, 0.035)
    cv.poly([(-2.8, -0.45), (1.2, -0.45), (1.2, -1.2), (-2.8, -1.2)], pink, OL, 0.03)
    for k in range(9):
        x = -2.8 + k * 0.45
        cv.ell(x + 0.22, -1.2, 0.23, 0.14, pink, None, 0)
    # serving window: frosty freezer inside
    cv.poly([(-2.2, -1.45), (0.0, -1.45), (0.0, -2.55), (-2.2, -2.55)], (150, 205, 240), OL, 0.03)
    for k in range(5):
        cv.circ(-2.0 + k * 0.5, -2.45, 0.09, (240, 250, 255), None, 0, 10)
    cv.poly([(-2.35, -2.55), (0.15, -2.55), (0.3, -2.85), (-2.5, -2.85)], (110, 190, 240), OL, 0.025)
    cv.text(-1.1, -0.85, 'ICE CREAM', 0.32, (255, 255, 255))
    # giant cone on the roof
    cv.poly([(-1.0, -3.0), (-0.4, -3.0), (-0.7, -3.0)], None, OL, 0.0)
    cv.poly([(-0.95, -3.55), (-0.45, -3.55), (-0.7, -3.0)], (220, 170, 100), OL, 0.02)
    cv.circ(-0.7, -3.75, 0.3, (250, 190, 210), OL, 0.02)
    cv.circ(-0.7, -4.05, 0.22, (250, 240, 200), OL, 0.02)
    cv.circ(-0.65, -4.3, 0.07, (220, 40, 60), OL, 0.01, 10)
    # cab
    cv.poly([(1.2, -0.45), (2.8, -0.45), (2.8, -1.35), (2.4, -2.3), (1.2, -2.3)], pink, OL, 0.03)
    cv.poly([(1.45, -1.4), (2.45, -1.4), (2.2, -2.05), (1.45, -2.05)], (170, 214, 236), OL, 0.015)
    if var == 1:
        x, y = 1.9, -1.42
        cv.circ(x, y - 0.27, 0.17, (250, 250, 246), OL, 0.012, 16)
        for sx in (-1, 1):
            cv.circ(x + sx * 0.13, y - 0.42, 0.06, (30, 30, 34), None, 0, 10)
            cv.ell(x + sx * 0.06 + 0.02, y - 0.29, 0.045, 0.055, (30, 30, 34), None, 0, 10)
        cv.circ(x + 0.07, y - 0.21, 0.025, (30, 30, 34), None, 0, 8)
    cv.circ(2.75, -0.85, 0.1, (255, 236, 150), OL, 0.01, 10)
    cv.poly([(-2.9, -0.45), (2.9, -0.45), (2.9, -0.62), (-2.9, -0.62)], (200, 200, 206), OL, 0.015)
    for wx in (-1.9, 1.9):
        cv.circ(wx, -0.38, 0.38, (40, 40, 46), OL, 0.02, 16)
        cv.circ(wx, -0.38, 0.16, (190, 190, 196), None, 0, 10)


def draw_truck_counter(cv, var=0):
    """the part of the ice cream truck IN FRONT of a character standing in the serving window (lower body panel +
    the counter shelf). Same anchor as icecream_truck."""
    pink, white = (250, 160, 190), (252, 250, 246)
    cv.poly([(-2.3, -0.62), (0.1, -0.62), (0.1, -1.45), (-2.3, -1.45)], white, None, 0)
    cv.poly([(-2.3, -0.62), (0.1, -0.62), (0.1, -1.2), (-2.3, -1.2)], pink, None, 0)
    for k in range(5):
        cv.ell(-2.07 + k * 0.45, -1.2, 0.23, 0.14, pink, None, 0)
    cv.text(-1.1, -0.85, 'ICE CREAM', 0.32, (255, 255, 255))
    cv.poly([(-2.35, -1.38), (0.15, -1.38), (0.15, -1.5), (-2.35, -1.5)], (240, 240, 244), OL, 0.02)
    cv.line([(-2.2, -1.45), (0.0, -1.45)], OL, 0.03)


def _driver(cv, x, y):
    """head + shoulders of a driver seen through a side window (bottom of the window at y)"""
    cv.poly([(x - 0.17, y), (x + 0.17, y), (x + 0.13, y - 0.12), (x - 0.13, y - 0.12)], (80, 120, 200), None, 0)
    cv.circ(x, y - 0.24, 0.12, (232, 190, 150), OL, 0.01, 12)
    cv.poly(ell_pts(x, y - 0.27, 0.13, 0.12, 0, 12, math.pi, 2 * math.pi), (60, 40, 30), None, 0)
    cv.circ(x + 0.05, y - 0.25, 0.015, OL, None, 0, 6)


def draw_big_kite(cv, var=0):
    """Pando's huge patchwork kite (blanket + bamboo), ~2.2 m tall, anchor = bridle point at the bottom.
    var 0 = plain patchwork, var 1 = joined 'panda-dragon' kite with glowing lanterns (night)"""
    cols = [(240, 90, 90), (90, 170, 240), (250, 210, 60), (120, 200, 110)]
    top, rt, bot, lf = (0, -2.3), (0.95, -1.45), (0, 0.0), (-0.95, -1.45)
    c = (0, -1.45)
    for j, (a, b) in enumerate(((top, rt), (rt, bot), (bot, lf), (lf, top))):
        cv.poly([a, b, c], cols[j], None, 0)
    cv.poly([top, rt, bot, lf], None, OL, 0.03)
    # stitches
    for (a, b) in ((top, bot), (lf, rt)):
        cv.line([a, b], (120, 90, 60), 0.05)
    for k in range(6):
        u = 0.1 + k * 0.15
        x, y = lerp(top[0], rt[0], u), lerp(top[1], rt[1], u)
        cv.line([(x - 0.03, y - 0.03), (x + 0.03, y + 0.03)], (250, 250, 240), 0.012)
    # panda face sticker in the middle
    cv.circ(0, -1.45, 0.3, (250, 250, 246), OL, 0.015, 20)
    for sx in (-1, 1):
        cv.circ(sx * 0.22, -1.7, 0.09, (40, 40, 46), None, 0, 12)
        cv.ell(sx * 0.11, -1.47, 0.07, 0.09, (40, 40, 46), None, 0, sx * 0.4)
        cv.circ(sx * 0.11, -1.48, 0.025, (255, 255, 255), None, 0, 8)
    cv.ell(0, -1.33, 0.05, 0.035, (40, 40, 46), None, 0)
    tail = qbez((0, 0.0), (0.5, 0.8), (-0.2, 1.8), 16)
    cv.line(tail, (90, 90, 96), 0.015)
    for j in range(2, 16, 3):
        x, y = tail[j]
        cc = cols[j % 4]
        cv.poly([(x, y), (x - 0.13, y - 0.08), (x - 0.13, y + 0.08)], cc, OL, 0.008)
        cv.poly([(x, y), (x + 0.13, y - 0.08), (x + 0.13, y + 0.08)], cc, OL, 0.008)
    if var == 1:
        # dragon head + lanterns along the edges (the joined team kite)
        cv.push(); cv.tr(1.3, -1.6); cv.sc(0.9); _dragon_head(cv); cv.pop()
        for (x, y) in ((0, -2.3), (0.95, -1.45), (-0.95, -1.45), (0.5, -0.8), (-0.5, -0.8), (0.5, -2.0), (-0.5, -2.0)):
            cv.circ(x, y + 0.12, 0.09, (255, 210, 90), OL, 0.01, 12)


def _dragon_head(cv):
    g = (60, 170, 90)
    cv.ell(0, 0, 0.42, 0.3, g, OL, 0.02)
    cv.poly([(0.2, -0.05), (0.75, 0.02), (0.72, 0.18), (0.25, 0.2)], g, OL, 0.02)
    cv.poly([(0.3, 0.12), (0.72, 0.14), (0.7, 0.2), (0.32, 0.2)], (240, 90, 90), None, 0)
    for sx in (-0.15, 0.1):
        cv.poly([(sx, -0.25), (sx - 0.1, -0.55), (sx + 0.08, -0.28)], (250, 210, 60), OL, 0.012)
    cv.circ(0.15, -0.06, 0.08, (255, 255, 255), OL, 0.01, 12)
    cv.circ(0.17, -0.06, 0.035, (20, 20, 24), None, 0, 8)
    for k in range(4):
        cv.poly([(-0.3 + k * 0.12, -0.25), (-0.24 + k * 0.12, -0.38), (-0.18 + k * 0.12, -0.24)], (250, 120, 60), None, 0)


def draw_dragon_kite(cv, var=0):
    """Kaalu's big shiny green dragon kite (anchor = bridle point, kite body is ~1.8 m wide), long wavy tail.
    var 1 = torn / crumpled (after getting stuck)"""
    cv.push()
    if var == 1:
        cv.rot(0.5)
    cv.tr(0, -0.9)
    _dragon_head(cv)
    g = (60, 170, 90)
    for k in range(5):
        x = -0.5 - k * 0.38
        y = 0.05 + math.sin(k * 1.3) * 0.12
        cv.circ(x, y, 0.22 - k * 0.025, g if k % 2 else shade(g, 1.15), OL, 0.014, 14)
        cv.poly([(x, y - 0.2), (x - 0.06, y - 0.32), (x + 0.06, y - 0.2)], (250, 120, 60), None, 0)
    cv.poly([(-2.3, 0.0), (-2.7, -0.2), (-2.6, 0.15)], (250, 120, 60), OL, 0.012)
    cv.pop()
    cv.line([(0, 0), (0.0, -0.75)], (120, 120, 126), 0.01)


def draw_cable_car(cv):
    """classic hill-street cable car facing RIGHT, ~6.4 m long: red lower body, cream upper, open ends with brass poles,
    wooden roof, bell on the front. Floor/step at 0.45 m. Riders stand on the step (draw 'cable_front' in front of them)."""
    red, cream, roof = (200, 50, 46), (246, 232, 196), (120, 84, 54)
    cv.poly([(-3.2, -0.25), (3.2, -0.25), (3.2, -1.25), (-3.2, -1.25)], red, OL, 0.03)
    cv.poly([(-1.6, -1.25), (1.6, -1.25), (1.6, -2.75), (-1.6, -2.75)], cream, OL, 0.025)
    for k in range(4):
        x = -1.45 + k * 0.78
        cv.poly([(x, -1.45), (x + 0.6, -1.45), (x + 0.6, -2.35), (x, -2.35)], (170, 214, 236), OL, 0.014)
    cv.poly([(-3.4, -2.75), (3.4, -2.75), (3.2, -3.1), (-3.2, -3.1)], roof, OL, 0.025)
    cv.poly([(-3.0, -3.1), (3.0, -3.1), (2.8, -3.25), (-2.8, -3.25)], shade(roof, 0.85), OL, 0.016)
    for x in (-3.0, -2.2, 2.2, 3.0):
        cv.line([(x, -1.25), (x, -2.75)], (230, 196, 70), 0.06)
    cv.poly([(-0.9, -2.82), (0.9, -2.82), (0.9, -3.05), (-0.9, -3.05)], (40, 60, 110), OL, 0.012)
    cv.text(0.0, -2.94, 'HILL ST', 0.16, (250, 240, 200))
    cv.line([(-3.25, -0.5), (3.25, -0.5)], (120, 84, 50), 0.12)
    cv.circ(3.05, -0.95, 0.13, (255, 236, 150), OL, 0.012, 12)
    cv.circ(2.75, -2.95, 0.14, (240, 200, 70), OL, 0.012, 12)
    for wx in (-2.3, -1.4, 1.4, 2.3):
        cv.circ(wx, -0.2, 0.22, (40, 40, 46), OL, 0.02, 14)
        cv.circ(wx, -0.2, 0.08, (180, 180, 190), None, 0, 8)
    cv.poly([(-0.6, -1.0), (0.6, -1.0), (0.6, -1.15), (-0.6, -1.15)], (250, 210, 70), None, 0)


BALLOON_STRIPES = [((250, 90, 70), (250, 200, 60)), ((70, 150, 230), (250, 250, 250)), ((120, 200, 90), (250, 120, 160))]


def draw_air_balloon(cv, var=0):
    """hot-air balloon: wicker basket (base y=0, rim at 1.1 m, 2 m wide) + ropes + big striped envelope (centre ~5.6 m up,
    radius 2.6). var 0-2 colours, +10 = burner flame on"""
    c1, c2 = BALLOON_STRIPES[var % 10 % 3]
    for sx in (-1, 1):
        cv.line([(sx * 0.95, -1.1), (sx * 1.3, -3.6)], (110, 90, 70), 0.025)
    cv.poly([(-0.6, -3.4), (0.6, -3.4), (0.5, -3.75), (-0.5, -3.75)], (90, 90, 96), OL, 0.012)
    if var >= 10:
        cv.poly([(-0.25, -3.75), (0.25, -3.75), (0.0, -4.6)], (255, 170, 50), None, 0)
        cv.poly([(-0.12, -3.75), (0.12, -3.75), (0.0, -4.3)], (255, 240, 150), None, 0)
    cy = -6.2
    body = [(-1.4, -3.8)] + [(math.cos(a) * 2.6, cy + math.sin(a) * 2.7) for a in [math.pi * (0.85 + 1.3 * k / 30) for k in range(31)]] + [(1.4, -3.8)]
    cv.poly(body, c1, OL, 0.03)
    # vertical stripes as lens shapes
    for k in (-1.3, 0.0, 1.3):
        cv.poly([(k * 0.55 - 0.25, -3.85)] + [(k * 1.0 + math.sin(a) * 0.55 - 0.0, cy + math.cos(a) * -2.65) for a in [math.pi * (-0.5 + j / 16) for j in range(17)]] +
                [(k * 0.55 + 0.25, -3.85)], c2, None, 0)
    cv.poly(body, None, OL, 0.03)
    cv.ell(-0.9, cy - 1.2, 0.5, 0.8, shade(c1, 1.25), None, 0, 0.4)
    cv.poly([(-1.4, -3.8), (1.4, -3.8), (0.6, -3.45), (-0.6, -3.45)], shade(c1, 0.8), OL, 0.016)
    wk = (176, 130, 76)
    cv.poly([(-0.9, 0.0), (0.9, 0.0), (1.0, -1.1), (-1.0, -1.1)], wk, OL, 0.02)



def _barrel(cv, var=0):
    c = (170, 116, 66)
    cv.poly([(-0.42, 0.0), (0.42, 0.0), (0.48, -0.42), (0.42, -0.85), (-0.42, -0.85), (-0.48, -0.42)], c, OL, 0.02)
    for y in (-0.12, -0.72):
        cv.line([(-0.44, y), (0.44, y)], (90, 90, 96), 0.04)
    for x in (-0.22, 0.0, 0.22):
        cv.line([(x, -0.02), (x, -0.83)], shade(c, 0.8), 0.012)
    cv.ell(0, -0.85, 0.42, 0.09, shade(c, 1.1), OL, 0.015)


def draw_sail_ship(cv, var=0, night=False):
    """the cake ship from outside, sailing RIGHT, ~13 m long, waterline at y=0: brown hull with a yellow stripe and
    portholes, 2 masts with cream sails (cake emblem), red flags, crow's nest. var 1 = sails reefed (in a storm),
    var 2 = anchored (sails down). night: lit portholes + mast lantern"""
    hull = (130, 82, 48) if not night else (80, 56, 50)
    cv.poly([(-6.5, -2.0), (6.8, -2.0), (5.6, 0.3), (-5.6, 0.3)], hull, OL, 0.06)
    cv.poly([(4.8, -2.0), (7.4, -2.6), (6.8, -2.0)], hull, OL, 0.05)
    cv.line([(-6.3, -1.5), (6.6, -1.5)], (240, 200, 70), 0.14)
    for k in range(6):
        x = -4.6 + k * 1.8
        cv.circ(x, -0.8, 0.22, (255, 220, 130) if night else (170, 214, 236), OL, 0.04, 12)
    cv.poly([(-6.6, -2.0), (-4.6, -2.0), (-4.6, -2.9), (-6.6, -2.9)], shade(hull, 1.1), OL, 0.05)
    sc = (246, 238, 214) if not night else (170, 170, 186)
    for (mx, H) in ((-1.8, 11.0), (2.8, 9.5)):
        cv.line([(mx, -2.0), (mx, -H)], (110, 76, 46), 0.18)
        if var == 0:
            cv.poly([(mx - 2.6, -H + 1.0), (mx + 2.6, -H + 1.0), (mx + 2.3, -3.2), (mx - 2.3, -3.2)], sc, OL, 0.05)
            cv.poly([(mx - 0.6, -H / 2 - 1.4), (mx + 0.6, -H / 2 - 1.4), (mx + 0.6, -H / 2 - 0.6), (mx - 0.6, -H / 2 - 0.6)], (250, 190, 200), OL, 0.03)
            cv.poly([(mx - 0.45, -H / 2 - 1.4), (mx + 0.45, -H / 2 - 1.4), (mx + 0.45, -H / 2 - 1.9), (mx - 0.45, -H / 2 - 1.9)], (250, 220, 120), OL, 0.03)
        elif var == 1:
            cv.poly([(mx - 2.4, -H + 1.0), (mx + 2.4, -H + 1.0), (mx + 2.2, -H + 0.4), (mx - 2.2, -H + 0.4)], sc, OL, 0.04)
        else:
            cv.line([(mx - 2.5, -H + 1.0), (mx + 2.5, -H + 1.0)], (110, 76, 46), 0.1)
        cv.poly([(mx, -H), (mx + 1.3, -H + 0.3), (mx, -H + 0.6)], (230, 60, 60), OL, 0.02)
    cv.poly(ell_pts(-1.8, -7.0, 0.6, 0.18, 0, 16), (150, 104, 62), OL, 0.03)
    cv.line([(-1.8, -11.0), (6.9, -2.4)], (110, 90, 70), 0.04)
    cv.line([(-1.8, -11.0), (-6.4, -2.9)], (110, 90, 70), 0.04)
    if night:
        cv.circ(-1.5, -4.5, 0.2, (255, 230, 150), None, 0, 10)
    # bow wave
    for k in range(4):
        cv.circ(5.8 + k * 0.4, 0.1 - k * 0.05, 0.25 - k * 0.04, (240, 250, 255), None, 0, 10)


def draw_big_cake(cv, var=0):
    """the giant birthday cake on a plate, base y=0, ~1.4 m tall when complete.
    var = layers done: 0 empty plate, 1 sponge base, 2 + chocolate layer, 3 + strawberry layer, 4 + top with '100' + candles
    (5 = candles blown out)"""
    cv.ell(0, 0.02, 0.95, 0.12, (240, 240, 246), OL, 0.02)
    y = 0.0
    layers = [((250, 220, 150), 0.42, 0.8), ((110, 66, 40), 0.36, 0.68), ((250, 170, 190), 0.32, 0.56), ((255, 250, 244), 0.28, 0.44)]
    for k, (c, h, w) in enumerate(layers[:min(var, 4)]):
        cv.poly([(-w, y), (w, y), (w, y - h), (-w, y - h)], c, OL, 0.02)
        for j in range(7):
            x = -w + j * w * 2 / 6
            cv.circ(x, y - h, 0.06, (255, 250, 250) if k != 1 else (90, 50, 30), None, 0, 8)
        if k == 2:
            for j in range(5):
                x = -w * 0.8 + j * w * 0.4
                cv.poly([(x - 0.05, y - h - 0.02), (x + 0.05, y - h - 0.02), (x, y - h + 0.08)], (230, 50, 60), OL, 0.006)
        y -= h
    if var >= 4:
        cv.text(0, -1.2, '100', 0.22, (220, 60, 60))
        for k in range(5):
            x = -0.3 + k * 0.15
            cv.poly([(x - 0.02, y), (x + 0.02, y), (x + 0.02, y - 0.22), (x - 0.02, y - 0.22)], [(240, 80, 80), (80, 160, 240), (250, 200, 60)][k % 3], None, 0)
            if var == 4:
                cv.poly([(x - 0.03, y - 0.22), (x + 0.03, y - 0.22), (x, y - 0.33)], (255, 190, 60), None, 0)
