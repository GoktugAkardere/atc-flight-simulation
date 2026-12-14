import pygame
import os

WHITE = (255, 255, 255)
GREEN = (0, 255, 100)
YELLOW = (255, 215, 0)
ORANGE = (255, 140, 0)
RED = (255, 50, 50)
GRAY = (100, 110, 120)
DARK_GRAY = (30, 40, 50)
LIGHT_BLUE = (100, 200, 255)
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 750

class SoundManager:
    def __init__(self):
        pygame.mixer.init()
        self.sounds = {}
        sound_files = {'select': 'select.wav', 'landing': 'landing.wav', 'alarm': 'alarm.wav', 'collision': 'collision.wav'}
        for name, file in sound_files.items():
            if os.path.exists(file):
                try: self.sounds[name] = pygame.mixer.Sound(file)
                except: pass
        self.alarm_playing = False

    def play(self, name):
        if name in self.sounds:
            if name == 'alarm' and not self.alarm_playing:
                self.sounds['alarm'].play(-1)
                self.alarm_playing = True
            elif name != 'alarm':
                self.sounds[name].play()

    def stop_alarm(self):
        if 'alarm' in self.sounds and self.alarm_playing:
            self.sounds['alarm'].stop()
            self.alarm_playing = False

class UIManager:
    def __init__(self):
        pygame.font.init()
        self.font = pygame.font.SysFont("Arial", 14)
        self.large_font = pygame.font.SysFont("Arial", 36)
        self.huge_font = pygame.font.SysFont("Arial", 64)
        self.runway_rect = pygame.Rect((SCREEN_WIDTH - 160) // 2, (SCREEN_HEIGHT - 20) // 2, 160, 20)
        self.shop_items = [
            {"id": "precision_radar", "name": "Precision Radar", "cost": 1500, "desc": "Extends aircraft tail trails"},
            {"id": "wind_shield", "name": "Wind Shield System", "cost": 2500, "desc": "Reduces wind drift and storm turbulence"},
            {"id": "autopilot_assist", "name": "Autopilot Assistant", "cost": 4000, "desc": "Increases keyboard steering speed & sharpness"},
            {"id": "time_bender", "name": "Time Bender Radio", "cost": 3000, "desc": "Unlocks SPACE key capability to slow time (3 charges/day)"}
        ]
        self.shop_rects = {}
        self.menu_rects = {}
        self.background = None
        self.sweep_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)

    def draw_main_menu(self, surface, endless_unlocked):
        self.draw_radar_rings(surface)
        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((5, 10, 20, 170))
        surface.blit(dim, (0, 0))
        t_lbl = self.huge_font.render("AIR TRAFFIC CONTROL", True, WHITE)
        s_lbl = self.font.render("SIMULATION V4.0", True, LIGHT_BLUE)
        surface.blit(t_lbl, t_lbl.get_rect(center=(SCREEN_WIDTH // 2, 200)))
        surface.blit(s_lbl, s_lbl.get_rect(center=(SCREEN_WIDTH // 2, 250)))

        career_rect = pygame.Rect((SCREEN_WIDTH - 250) // 2, 360, 250, 45)
        endless_rect = pygame.Rect((SCREEN_WIDTH - 250) // 2, 425, 250, 45)
        quit_rect = pygame.Rect((SCREEN_WIDTH - 250) // 2, 490, 250, 45)
        self.menu_rects = {"career": career_rect, "endless": endless_rect, "quit": quit_rect}

        pygame.draw.rect(surface, (25, 35, 55), career_rect)
        pygame.draw.rect(surface, LIGHT_BLUE, career_rect, 1)
        c_lbl = self.font.render("PLAY CAREER MODE", True, WHITE)
        surface.blit(c_lbl, c_lbl.get_rect(center=career_rect.center))

        if endless_unlocked:
            pygame.draw.rect(surface, (25, 35, 55), endless_rect)
            pygame.draw.rect(surface, ORANGE, endless_rect, 1)
            e_lbl = self.font.render("PLAY ENDLESS MODE", True, WHITE)
        else:
            pygame.draw.rect(surface, (20, 20, 25), endless_rect)
            pygame.draw.rect(surface, RED, endless_rect, 1)
            e_lbl = self.font.render("ENDLESS MODE [LOCKED]", True, GRAY)
        surface.blit(e_lbl, e_lbl.get_rect(center=endless_rect.center))

        pygame.draw.rect(surface, (25, 35, 55), quit_rect)
        pygame.draw.rect(surface, GRAY, quit_rect, 1)
        q_lbl = self.font.render("QUIT GAME", True, WHITE)
        surface.blit(q_lbl, q_lbl.get_rect(center=quit_rect.center))

    def draw_day_banner(self, surface, day_num):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        surface.blit(overlay, (0, 0))
        b_lbl = self.huge_font.render(f"DAY {day_num}", True, YELLOW)
        s_lbl = self.large_font.render("SHIFT STARTING...", True, WHITE)
        surface.blit(b_lbl, b_lbl.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30)))
        surface.blit(s_lbl, s_lbl.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40)))

    # ------------------------------------------------------------------
    #  GERÇEKÇİ RADAR ARKA PLANI
    # ------------------------------------------------------------------
    def _build_background(self):
        """Statik arka planı (arazi, kıyı, grid, menzil halkaları, waypoint'ler) bir kez çizer."""
        import random as _r
        import math as _m
        rng = _r.Random(42)  # her açılışta aynı harita
        W, H = SCREEN_WIDTH, SCREEN_HEIGHT
        cx, cy = W // 2, H // 2
        bg = pygame.Surface((W, H))

        # Deniz: hafif dikey degrade
        for y in range(H):
            k = y / H
            bg.fill((int(6 + 4 * k), int(14 + 6 * k), int(28 + 10 * k)), pygame.Rect(0, y, W, 1))

        # Kara kütlesi: dalgalı kıyı şeridi (sol ve üst taraf kara, sağ alt deniz)
        coast = []
        for i in range(0, 41):
            t = i / 40
            base_x = 80 + t * 1100
            base_y = -60 + t * 980
            off = _m.sin(t * 9.0) * 45 + _m.sin(t * 23.0) * 18 + rng.uniform(-8, 8)
            coast.append((base_x + off * 0.7, base_y - off))
        land_poly = [(-50, -50), (W + 300, -50)] + [p for p in reversed(coast)] + [(-50, H + 300)]
        pygame.draw.polygon(bg, (16, 30, 28), land_poly)
        # İç bölgede daha yüksek arazi (kontur katmanları)
        for layer, col in enumerate([(19, 35, 31), (22, 40, 34), (26, 46, 38)]):
            shrink = (layer + 1) * 60
            inner = []
            for (x, y) in reversed(coast):
                inner.append((x - shrink * 0.9, y - shrink * 0.9))
            pygame.draw.polygon(bg, col, [(-50, -50), (W + 300 - shrink * 2, -50)] + inner + [(-50, H + 300 - shrink * 2)])
        pygame.draw.lines(bg, (45, 85, 70), False, coast, 2)

        # Göller
        for (lx, ly, rw, rh) in [(170, 180, 70, 38), (330, 90, 45, 26)]:
            pygame.draw.ellipse(bg, (10, 22, 38), pygame.Rect(lx, ly, rw, rh))
            pygame.draw.ellipse(bg, (40, 75, 65), pygame.Rect(lx, ly, rw, rh), 1)

        # Şehir ışıkları (kümeler)
        for (sx, sy, n, spread) in [(260, 470, 70, 45), (640, 150, 55, 40), (150, 330, 35, 30), (420, 600, 25, 25)]:
            for _ in range(n):
                px = int(rng.gauss(sx, spread)); py = int(rng.gauss(sy, spread * 0.7))
                if 0 <= px < W and 0 <= py < H:
                    b = rng.randint(60, 140)
                    bg.set_at((px, py), (b, int(b * 0.85), int(b * 0.5)))

        # Otoyollar
        pygame.draw.lines(bg, (40, 48, 44), False, [(0, 520), (180, 480), (260, 470), (cx - 60, cy + 60), (cx - 20, cy + 30)], 2)
        pygame.draw.lines(bg, (40, 48, 44), False, [(640, 150), (560, 260), (cx + 10, cy - 30)], 2)

        # Koordinat grid'i
        grid = pygame.Surface((W, H), pygame.SRCALPHA)
        for gx in range(0, W, 50):
            pygame.draw.line(grid, (80, 140, 120, 18), (gx, 0), (gx, H))
        for gy in range(0, H, 50):
            pygame.draw.line(grid, (80, 140, 120, 18), (0, gy), (W, gy))
        bg.blit(grid, (0, 0))

        # Menzil halkaları + NM etiketleri
        ring_col = (40, 110, 80)
        for i, radius in enumerate([100, 200, 300, 400], start=1):
            pygame.draw.circle(bg, ring_col, (cx, cy), radius, 1)
            lbl = self.font.render(f"{i * 5} NM", True, (60, 140, 100))
            bg.blit(lbl, (cx + int(radius * 0.707) + 3, cy - int(radius * 0.707) - 14))

        # Pusula çentikleri (dış halka)
        for deg in range(0, 360, 5):
            r = _m.radians(deg)
            r1 = 345 if deg % 30 else 335
            p1 = (cx + _m.sin(r) * r1, cy - _m.cos(r) * r1)
            p2 = (cx + _m.sin(r) * 352, cy - _m.cos(r) * 352)
            pygame.draw.line(bg, (50, 120, 90), p1, p2, 1)
            if deg % 30 == 0:
                t = self.font.render(f"{deg:03d}", True, (70, 150, 110))
                tp = (cx + _m.sin(r) * 322, cy - _m.cos(r) * 322)
                bg.blit(t, t.get_rect(center=tp))

        # Waypoint'ler (hayali isimler)
        for (wx, wy, name) in [(150, 120, "ESKAR"), (600, 190, "BOLUT"), (130, 640, "KARYA"),
                               (870, 620, "DENZA"), (500, 80, "TOROS"), (420, 675, "AYDIN")]:
            pygame.draw.polygon(bg, (110, 170, 200), [(wx, wy - 6), (wx - 5, wy + 4), (wx + 5, wy + 4)], 1)
            bg.blit(self.font.render(name, True, (110, 170, 200)), (wx + 8, wy - 7))
        # VOR istasyonu
        vx, vy = cx - 230, cy - 150
        hexp = [(vx + 7 * _m.cos(_m.radians(a)), vy + 7 * _m.sin(_m.radians(a))) for a in range(0, 360, 60)]
        pygame.draw.polygon(bg, (150, 200, 230), hexp, 1)
        pygame.draw.circle(bg, (150, 200, 230), (vx, vy), 1)
        bg.blit(self.font.render("VOR ANK 113.5", True, (150, 200, 230)), (vx + 10, vy - 7))

        # Kenarlarda hafif vinyet (CRT etkisi)
        vig = pygame.Surface((W, H), pygame.SRCALPHA)
        for i in range(40):
            a = int(90 * (1 - i / 40) ** 2)
            pygame.draw.rect(vig, (0, 0, 0, a), pygame.Rect(i, i, W - 2 * i, H - 2 * i), 1)
        bg.blit(vig, (0, 0))
        return bg

    def draw_radar_rings(self, surface):
        """Arka planı ve dönen radar taramasını çizer."""
        import math as _m
        if self.background is None:
            self.background = self._build_background()
        surface.blit(self.background, (0, 0))

        # Dönen tarama ışını (bir tur ~4 saniye)
        cx, cy = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
        angle = (pygame.time.get_ticks() / 4000.0 * 360.0) % 360
        self.sweep_surf.fill((0, 0, 0, 0))
        for i in range(30):
            a = _m.radians(angle - i * 1.2)
            alpha = int(55 * (1 - i / 30))
            end = (cx + _m.sin(a) * 400, cy - _m.cos(a) * 400)
            pygame.draw.line(self.sweep_surf, (80, 255, 160, alpha), (cx, cy), end, 3)
        a = _m.radians(angle)
        pygame.draw.line(self.sweep_surf, (120, 255, 190, 120), (cx, cy), (cx + _m.sin(a) * 400, cy - _m.cos(a) * 400), 1)
        surface.blit(self.sweep_surf, (0, 0))

    def draw_hud_v2(self, surface, score, high_score, current_day, day_landed, day_target, money, game_mode, charges, is_active, upgrades):
        surface.blit(self.font.render(f"SCORE: {score}", True, WHITE), (20, 20))
        surface.blit(self.font.render(f"BUDGET: ${money}", True, GREEN), (20, 45))
        if game_mode == "ENDLESS":
            surface.blit(self.font.render(f"HIGH SCORE: {high_score}", True, YELLOW), (20, 70))
            surface.blit(self.font.render("MODE: ENDLESS UNLOCKED", True, ORANGE), (20, 95))
        else:
            surface.blit(self.font.render(f"MODE: CAREER (DAY {current_day})", True, LIGHT_BLUE), (20, 70))
            surface.blit(self.font.render(f"SHIFT PROGRESS: {day_landed} / {day_target} LANDED", True, WHITE), (20, 95))

        if upgrades.get("time_bender", False):
            ability_lbl = self.font.render("TIME BENDER ACTIVE (0.25x SPEED)" if is_active else f"TIME BENDER CHARGES: {charges}", True, RED if is_active else GREEN)
        else:
            ability_lbl = self.font.render("TIME BENDER: LOCKED", True, GRAY)
        surface.blit(ability_lbl, (20, 130))

        sys_x, sys_y = SCREEN_WIDTH - 220, SCREEN_HEIGHT - 120
        surface.blit(self.font.render("ACTIVE SYSTEMS:", True, GRAY), (sys_x, sys_y))
        offset_y = 20
        for uid, uname in [("precision_radar", "[+] Precision Radar"), ("wind_shield", "[+] Wind Shield 30%"), ("autopilot_assist", "[+] Autopilot Assist")]:
            if upgrades.get(uid, False):
                surface.blit(self.font.render(uname, True, GREEN), (sys_x, sys_y + offset_y))
                offset_y += 20
        if offset_y == 20:
            surface.blit(self.font.render("None (Shop Empty)", True, GRAY), (sys_x, sys_y + offset_y))
        surface.blit(self.font.render("Left/Right: Steer | Up/Down: Speed | H: Hold | SPACE: Slow Time | F: Fullscreen | ESC: Menu", True, GRAY), (20, SCREEN_HEIGHT - 35))

    def draw_aircraft_legend(self, surface, level):
        """Sağ üstte, o gün açık olan uçak tiplerini gösteren küçük açıklama."""
        from aircraft import AIRCRAFT_TYPES
        types = [(k, t) for k, t in AIRCRAFT_TYPES.items() if level >= t["min_level"]]
        x, y = SCREEN_WIDTH - 190, 125
        box = pygame.Rect(x - 10, y - 8, 185, 22 + len(types) * 18)
        bg = pygame.Surface(box.size, pygame.SRCALPHA)
        bg.fill((20, 30, 45, 170))
        surface.blit(bg, box.topleft)
        pygame.draw.rect(surface, (60, 75, 95), box, 1)
        surface.blit(self.font.render("TRAFFIC TYPES", True, GRAY), (x, y - 4))
        for i, (key, t) in enumerate(types):
            ty = y + 16 + i * 18
            pygame.draw.circle(surface, t["color"], (x + 5, ty + 8), 5)
            note = " (any HDG)" if t["any_heading"] else ""
            surface.blit(self.font.render(f"{t['name']} ${t['reward']}{note}", True, WHITE), (x + 16, ty))

    def draw_shop_menu(self, surface, current_money, upgrades):
        surface.blit(self.large_font.render("SHIFT COMPLETED - TOWER SHOP", True, GREEN), (50, 50))
        surface.blit(self.font.render(f"Available Budget: ${current_money}", True, WHITE), (50, 100))
        start_y = 160
        self.shop_rects.clear()
        for item in self.shop_items:
            item_id = item["id"]
            is_owned = upgrades.get(item_id, False)
            box_rect = pygame.Rect(50, start_y, 600, 75)
            self.shop_rects[item_id] = box_rect
            if is_owned:
                pygame.draw.rect(surface, (15, 45, 25), box_rect)
                pygame.draw.rect(surface, GREEN, box_rect, 2)
                st, sc = "OWNED", GREEN
            elif current_money >= item["cost"]:
                pygame.draw.rect(surface, (25, 35, 55), box_rect)
                pygame.draw.rect(surface, LIGHT_BLUE, box_rect, 1)
                st, sc = f"BUY (${item['cost']})", LIGHT_BLUE
            else:
                pygame.draw.rect(surface, (25, 25, 30), box_rect)
                pygame.draw.rect(surface, RED, box_rect, 1)
                st, sc = f"LOCKED (${item['cost']})", RED
            surface.blit(self.font.render(item["name"], True, WHITE), (70, start_y + 15))
            surface.blit(self.font.render(item["desc"], True, GRAY), (70, start_y + 40))
            surface.blit(self.font.render(st, True, sc), (530, start_y + 28))
            start_y += 95
        surface.blit(self.font.render("Press N to start the next shift", True, YELLOW), (50, start_y + 20))

    def handle_shop_click(self, mx, my, current_money, upgrades):
        for item in self.shop_items:
            item_id = item["id"]
            if item_id in self.shop_rects and self.shop_rects[item_id].collidepoint(mx, my):
                if not upgrades.get(item_id, False) and current_money >= item["cost"]: return item
        return None

    def draw_game_over(self, surface, reason):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        go_lbl = self.large_font.render("GAME OVER", True, RED)
        surface.blit(go_lbl, go_lbl.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50)))
        r_lbl = self.font.render(reason, True, WHITE)
        surface.blit(r_lbl, r_lbl.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10)))
        rst_lbl = self.font.render("Press R to restart or ESC to return to menu", True, LIGHT_BLUE)
        surface.blit(rst_lbl, rst_lbl.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50)))
