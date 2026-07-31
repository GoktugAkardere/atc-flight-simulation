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
            {"id": "wind_shield", "name": "Wind Shield System", "cost": 2500, "desc": "Reduces wind drift effect by 30%"},
            {"id": "autopilot_assist", "name": "Autopilot Assistant", "cost": 4000, "desc": "Increases keyboard steering speed & sharpness"},
            {"id": "time_bender", "name": "Time Bender Radio", "cost": 3000, "desc": "Unlocks SPACE key capability to slow time (3 charges/day)"}
        ]
        self.shop_rects = {}
        self.menu_rects = {}

    def draw_main_menu(self, surface, endless_unlocked):
        surface.fill((10, 15, 30))
        t_lbl = self.huge_font.render("AIR TRAFFIC CONTROL", True, WHITE)
        s_lbl = self.font.render("SIMULATION V3.0", True, LIGHT_BLUE)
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

    def draw_radar_rings(self, surface):
        for radius in [100, 200, 300, 400]:
            pygame.draw.circle(surface, (20, 35, 60), (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2), radius, 1)

    def draw_runway(self, surface):
        pygame.draw.rect(surface, DARK_GRAY, self.runway_rect)
        pygame.draw.rect(surface, WHITE, self.runway_rect, 2)
        for x in range(self.runway_rect.left + 10, self.runway_rect.right - 10, 20):
            pygame.draw.line(surface, WHITE, (x, self.runway_rect.centery), (x + 10, self.runway_rect.centery), 2)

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
        surface.blit(self.font.render("SPACE: Slow Time | F: Fullscreen | ESC: Main Menu | Arrows: Steer selected", True, GRAY), (20, SCREEN_HEIGHT - 35))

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
