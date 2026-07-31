import pygame
import random
import math

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 750

class Aircraft:
    def __init__(self):
        self.id = f"{random.choice(['TK', 'PC', 'XQ'])}-{random.randint(100, 999)}"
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
        self.speed = random.uniform(1.2, 1.8)
        
        # YAKIT DÜZELTMESİ: Daha düşük yakıt ile MAYDAY gerilimi aktif!
        self.fuel = random.randint(45, 110)
        self.trail = []

    def move(self, wind_angle, wind_speed, time_factor):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 25:
            self.trail.pop(0)
        rad = math.radians(self.heading)
        self.x += math.sin(rad) * self.speed * time_factor
        self.y -= math.cos(rad) * self.speed * time_factor
        w_rad = math.radians(wind_angle)
        self.x += math.cos(w_rad) * wind_speed * time_factor
        self.y += math.sin(w_rad) * wind_speed * time_factor
        self.fuel -= 0.05 * time_factor

    def is_out_of_bounds(self):
        return self.x < -150 or self.x > 1150 or self.y < -150 or self.y > 900

    def draw(self, surface, is_selected, font, precision_radar_owned=False):
        trail_len = len(self.trail)
        max_visible_trail = trail_len if precision_radar_owned else min(5, trail_len)
        for i in range(max_visible_trail):
            pos = self.trail[trail_len - 1 - i]
            alpha = int(255 * (1 - i / max_visible_trail))
            size = max(2, 4 - (i // 5)) if precision_radar_owned else 2
            t_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            color = (255, 50, 50, alpha) if self.fuel < 50 else (0, 255, 100, alpha)
            pygame.draw.circle(t_surf, color, (size, size), size)
            surface.blit(t_surf, (int(pos[0]) - size, int(pos[1]) - size))
            
        color = (255, 50, 50) if self.fuel < 50 else ((255, 215, 0) if is_selected else (0, 255, 100))
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), 5)
        rad = math.radians(self.heading)
        pygame.draw.line(surface, color, (int(self.x), int(self.y)), (int(self.x + math.sin(rad) * 15), int(self.y - math.cos(rad) * 15)), 2)
        
        if is_selected:
            pygame.draw.circle(surface, (255, 215, 0), (int(self.x), int(self.y)), 15, 1)
            
        surface.blit(font.render(self.id, True, (255, 255, 255)), (int(self.x) + 8, int(self.y) - 18))
        surface.blit(font.render(f"HDG: {int(self.heading):03d}", True, (200, 200, 200)), (int(self.x) + 8, int(self.y) - 3))
        
        f_val = max(0, int(self.fuel))
        f_color = (255, 50, 50) if self.fuel < 50 else (0, 255, 100)
        
        if self.fuel < 50 and pygame.time.get_ticks() % 600 < 300:
            fuel_text = f"FUEL: {f_val} [MAYDAY]"
        else:
            fuel_text = f"FUEL: {f_val}"
            
        surface.blit(font.render(fuel_text, True, f_color), (int(self.x) + 8, int(self.y) + 12))
