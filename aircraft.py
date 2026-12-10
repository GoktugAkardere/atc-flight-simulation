import pygame
import random
import math

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 750
FUEL_BURN = 0.035  # kare başına yakıt tüketimi (eskiden 0.05)

# --- UÇAK TİPLERİ ---
# speed: (min, max) hız | fuel: (min, max) yakıt | turn: dönüş çarpanı
# radius: çarpışma yarıçapı | reward: iniş ödülü ($) | min_level: hangi günden itibaren gelir
# weight: doğma olasılığı | any_heading: True ise piste her yönden inebilir
AIRCRAFT_TYPES = {
    "JET": {
        "name": "Airliner", "prefixes": ["TK", "PC", "XQ"],
        "speed": (1.2, 1.8), "fuel": (95, 160), "turn": 1.0,
        "radius": 6, "reward": 100, "min_level": 1, "weight": 50,
        "color": (0, 255, 100), "any_heading": False,
    },
    "LIGHT": {
        "name": "Cessna", "prefixes": ["N", "TC"],
        "speed": (0.7, 1.0), "fuel": (80, 125), "turn": 1.5,
        "radius": 4, "reward": 80, "min_level": 1, "weight": 25,
        "color": (120, 220, 255), "any_heading": False,
    },
    "HEAVY": {
        "name": "Heavy (A380)", "prefixes": ["UAE", "THY", "QTR"],
        "speed": (0.9, 1.2), "fuel": (130, 190), "turn": 0.55,
        "radius": 9, "reward": 200, "min_level": 2, "weight": 15,
        "color": (200, 140, 255), "any_heading": False,
    },
    "HELI": {
        "name": "Helicopter", "prefixes": ["HL", "MED"],
        "speed": (0.5, 0.8), "fuel": (85, 135), "turn": 2.0,
        "radius": 5, "reward": 60, "min_level": 2, "weight": 10,
        "color": (255, 255, 120), "any_heading": True,
    },
    "FIGHTER": {
        "name": "Fighter Jet", "prefixes": ["TUAF", "HAWK"],
        "speed": (2.2, 2.7), "fuel": (80, 120), "turn": 1.4,
        "radius": 5, "reward": 250, "min_level": 3, "weight": 8,
        "color": (255, 140, 0), "any_heading": False,
    },
}


def pick_aircraft_type(level):
    """Verilen gün/seviyeye uygun bir uçak tipi seçer (ENDLESS için büyük bir sayı ver)."""
    pool = [(k, t["weight"]) for k, t in AIRCRAFT_TYPES.items() if level >= t["min_level"]]
    keys, weights = zip(*pool)
    return random.choices(keys, weights=weights, k=1)[0]


class Aircraft:
    def __init__(self, level=1, type_key=None):
        self.type_key = type_key or pick_aircraft_type(level)
        t = AIRCRAFT_TYPES[self.type_key]
        self.type_name = t["name"]
        self.turn_rate = t["turn"]
        self.radius = t["radius"]
        self.reward = t["reward"]
        self.base_color = t["color"]
        self.any_heading = t["any_heading"]

        self.id = f"{random.choice(t['prefixes'])}-{random.randint(100, 999)}"
        side = random.choice(['LEFT', 'RIGHT', 'TOP', 'BOTTOM'])
        if side == 'LEFT':
            self.x = 0
            self.y = random.randint(100, 650)
            self.heading = random.randint(45, 135)
        elif side == 'RIGHT':
            self.x = 1000
            self.y = random.randint(100, 650)
            self.heading = random.randint(225, 315)
        elif side == 'TOP':
            self.x = random.randint(100, 900)
            self.heading = random.randint(135, 225)
            self.y = 0
        else:
            self.x = random.randint(100, 900)
            self.heading = random.randint(315, 405) % 360
            self.y = 750
        self.speed = random.uniform(*t["speed"])
        # Hız komutu sınırları (yukarı/aşağı ok ile ayarlanır)
        self.min_speed = t["speed"][0] * 0.7
        self.max_speed = t["speed"][1] * 1.2
        # Holding (bekleme paterni)
        self.holding = False
        self.hold_dir = 1
        # Türbülans durumu (fırtına içinde mi?)
        self.in_storm = 0.0

        # Uçaklar artık yeterli yakıtla gelir; MAYDAY ancak uzun süre havada tutulursa olur
        self.fuel = random.randint(*t["fuel"])
        self.trail = []

    def can_land(self):
        """Pist üzerindeyken inişe uygun yönde mi? Helikopter her yönden inebilir."""
        if self.any_heading:
            return True
        return (75 <= self.heading <= 105) or (255 <= self.heading <= 285)

    def change_speed(self, delta):
        self.speed = max(self.min_speed, min(self.max_speed, self.speed + delta))

    def toggle_hold(self):
        self.holding = not self.holding
        if self.holding:
            # Ekran merkezine göre dış tarafa dönerek beklesin
            self.hold_dir = 1 if self.x < SCREEN_WIDTH / 2 else -1

    def move(self, wind_angle, wind_speed, time_factor, turbulence=0.0):
        if self.holding:
            # Sabit bir daire çiz: ~4 saniyede bir tur
            self.heading = (self.heading + self.hold_dir * 1.5 * time_factor) % 360
        self.in_storm = turbulence
        if turbulence > 0:
            # Fırtına: yön sapması
            self.heading = (self.heading + random.uniform(-1.8, 1.8) * turbulence * time_factor) % 360
        self.trail.append((self.x, self.y))
        if len(self.trail) > 25:
            self.trail.pop(0)
        rad = math.radians(self.heading)
        self.x += math.sin(rad) * self.speed * time_factor
        self.y -= math.cos(rad) * self.speed * time_factor
        w_rad = math.radians(wind_angle)
        # Ağır uçaklar rüzgardan daha az, hafif uçaklar daha çok etkilenir
        wind_mult = {"HEAVY": 0.6, "LIGHT": 1.4, "HELI": 1.2}.get(self.type_key, 1.0)
        self.x += math.cos(w_rad) * wind_speed * wind_mult * time_factor
        self.y += math.sin(w_rad) * wind_speed * wind_mult * time_factor
        burn = FUEL_BURN
        if self.holding:
            burn *= 1.3          # beklemede yakıt daha çok gider
        burn += 0.06 * turbulence  # fırtına ekstra yakıt yakar
        self.fuel -= burn * time_factor

    def is_out_of_bounds(self):
        return self.x < -150 or self.x > 1150 or self.y < -150 or self.y > 900

    def _draw_icon(self, surface, color):
        x, y = int(self.x), int(self.y)
        rad = math.radians(self.heading)
        fx, fy = math.sin(rad), -math.cos(rad)   # ileri yön
        rx, ry = math.cos(rad), math.sin(rad)    # sağ yön

        def pt(f, r):
            return (x + fx * f + rx * r, y + fy * f + ry * r)

        if self.type_key == "HEAVY":
            # Geniş kanatlı büyük gövde
            pygame.draw.circle(surface, color, (x, y), 8)
            pygame.draw.line(surface, color, pt(0, -14), pt(0, 14), 3)
            pygame.draw.line(surface, color, (x, y), pt(20, 0), 3)
        elif self.type_key == "LIGHT":
            # Küçük üçgen
            pygame.draw.polygon(surface, color, [pt(7, 0), pt(-5, -5), pt(-5, 5)])
            pygame.draw.line(surface, color, (x, y), pt(12, 0), 1)
        elif self.type_key == "HELI":
            # Rotor (X) + gövde
            spin = (pygame.time.get_ticks() // 40) % 360
            for a in (spin, spin + 90):
                ar = math.radians(a)
                pygame.draw.line(surface, color, (x - math.cos(ar) * 9, y - math.sin(ar) * 9),
                                 (x + math.cos(ar) * 9, y + math.sin(ar) * 9), 2)
            pygame.draw.circle(surface, color, (x, y), 4)
        elif self.type_key == "FIGHTER":
            # Ok başı / delta kanat
            pygame.draw.polygon(surface, color, [pt(10, 0), pt(-6, -7), pt(-2, 0), pt(-6, 7)])
            pygame.draw.line(surface, color, (x, y), pt(18, 0), 2)
        else:
            # Klasik yolcu jeti
            pygame.draw.circle(surface, color, (x, y), 5)
            pygame.draw.line(surface, color, (x, y), pt(15, 0), 2)

    def draw(self, surface, is_selected, font, precision_radar_owned=False):
        trail_len = len(self.trail)
        max_visible_trail = trail_len if precision_radar_owned else min(5, trail_len)
        for i in range(max_visible_trail):
            pos = self.trail[trail_len - 1 - i]
            alpha = int(255 * (1 - i / max_visible_trail))
            size = max(2, 4 - (i // 5)) if precision_radar_owned else 2
            t_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            color = (255, 50, 50, alpha) if self.fuel < 50 else (*self.base_color, alpha)
            pygame.draw.circle(t_surf, color, (size, size), size)
            surface.blit(t_surf, (int(pos[0]) - size, int(pos[1]) - size))

        color = (255, 50, 50) if self.fuel < 50 else ((255, 215, 0) if is_selected else self.base_color)
        self._draw_icon(surface, color)

        if is_selected:
            pygame.draw.circle(surface, (255, 215, 0), (int(self.x), int(self.y)), 15 + self.radius // 2, 1)

        surface.blit(font.render(f"{self.id} [{self.type_key}]", True, (255, 255, 255)), (int(self.x) + 10, int(self.y) - 18))
        status = ""
        if self.holding:
            status += " HOLD"
            pygame.draw.circle(surface, (120, 200, 255), (int(self.x), int(self.y)), 22, 1)
        if self.in_storm > 0 and pygame.time.get_ticks() % 400 < 250:
            status += " TURB"
        spd_kt = int(self.speed * 140)
        surface.blit(font.render(f"HDG {int(self.heading):03d}  SPD {spd_kt}{status}", True,
                                 (255, 200, 80) if status else (200, 200, 200)), (int(self.x) + 10, int(self.y) - 3))

        f_val = max(0, int(self.fuel))
        f_color = (255, 50, 50) if self.fuel < 50 else (0, 255, 100)

        if self.fuel < 50 and pygame.time.get_ticks() % 600 < 300:
            fuel_text = f"FUEL: {f_val} [MAYDAY]"
        else:
            fuel_text = f"FUEL: {f_val}"

        surface.blit(font.render(fuel_text, True, f_color), (int(self.x) + 10, int(self.y) + 12))
