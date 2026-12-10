import pygame
import random
import math

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 750


class StormCell:
    """Radarda yavaşça kayan fırtına hücresi. İçinden geçen uçaklar sarsılır ve fazla yakıt yakar."""

    def __init__(self):
        cx, cy = SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2
        # Pistin üstünde doğmasın
        while True:
            self.x = random.uniform(80, SCREEN_WIDTH - 80)
            self.y = random.uniform(80, SCREEN_HEIGHT - 80)
            if math.hypot(self.x - cx, self.y - cy) > 170:
                break
        self.radius = random.randint(45, 85)
        self.max_life = random.randint(60 * 25, 60 * 45)   # 25-45 saniye
        self.life = self.max_life
        self.drift = random.uniform(0.6, 1.2)
        self.surface = self._render()

    def _render(self):
        """Düzensiz kenarlı bulut görüntüsünü bir kez çizer (yeşil dış, sarı orta, kırmızı çekirdek)."""
        size = self.radius * 2 + 20
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        c = size // 2
        blobs = [(c + random.uniform(-0.45, 0.45) * self.radius,
                  c + random.uniform(-0.45, 0.45) * self.radius,
                  random.uniform(0.45, 0.65) * self.radius) for _ in range(7)]
        for scale, color in ((1.0, (40, 200, 80, 55)), (0.7, (230, 210, 40, 70)), (0.4, (230, 50, 40, 90))):
            for bx, by, br in blobs:
                bx2 = c + (bx - c) * scale
                by2 = c + (by - c) * scale
                pygame.draw.circle(surf, color, (int(bx2), int(by2)), max(3, int(br * scale)))
        return surf

    def alpha(self):
        # İlk ve son 3 saniyede yavaşça belirip kaybolur
        fade = 180
        age = self.max_life - self.life
        if age < fade:
            return age / fade
        if self.life < fade:
            return self.life / fade
        return 1.0

    def update(self, wind_angle, wind_speed, time_factor):
        w = math.radians(wind_angle)
        self.x += math.cos(w) * wind_speed * self.drift * 0.35 * time_factor
        self.y += math.sin(w) * wind_speed * self.drift * 0.35 * time_factor
        self.life -= time_factor

    def intensity_at(self, x, y):
        """0 (dışarıda) - 1 (çekirdekte) arası türbülans şiddeti."""
        d = math.hypot(x - self.x, y - self.y)
        if d >= self.radius:
            return 0.0
        return (1 - d / self.radius) * self.alpha()

    def draw(self, surface):
        img = self.surface
        img.set_alpha(int(255 * self.alpha()))
        surface.blit(img, img.get_rect(center=(int(self.x), int(self.y))))


class WeatherSystem:
    def __init__(self):
        self.wind_angle = random.randint(0, 359)
        self.wind_speed = 0.0
        self.storms = []

    def update_wind(self):
        # Rüzgarın yönü her güncellendiğinde yumuşakça değişir
        self.wind_angle = (self.wind_angle + random.randint(-45, 45)) % 360

    # --- Fırtınalar ---
    def clear_storms(self):
        self.storms = []

    def maybe_spawn_storm(self, level):
        """Seviyeye göre yeni fırtına ekler. 1. günde fırtına yok."""
        if level < 2:
            return
        max_storms = 1 if level == 2 else (2 if level <= 4 else 3)
        if len(self.storms) < max_storms and random.random() < 0.7:
            self.storms.append(StormCell())

    def update_storms(self, time_factor):
        for s in self.storms:
            s.update(self.wind_angle, self.wind_speed, time_factor)
        self.storms = [s for s in self.storms if s.life > 0]

    def turbulence_at(self, x, y):
        return min(1.0, sum(s.intensity_at(x, y) for s in self.storms))

    def draw_storms(self, surface):
        for s in self.storms:
            s.draw(surface)

    def draw_wind_indicator(self, surface, x, y, font):
        # Arka plan ve pusula çemberi
        pygame.draw.circle(surface, (30, 40, 50), (x, y), 30)
        pygame.draw.circle(surface, (100, 110, 120), (x, y), 30, 2)

        # Rüzgar yönü çizgisi
        rad = math.radians(self.wind_angle)
        # Okun ucu rüzgârın estiği yönü gösterir (uçakları sürüklediği yön)
        end_x = x + math.cos(rad) * 20
        end_y = y + math.sin(rad) * 20
        pygame.draw.line(surface, (0, 255, 100), (x, y), (end_x, end_y), 3)
        pygame.draw.circle(surface, (255, 50, 50), (int(end_x), int(end_y)), 4)

        # Hız metni
        speed_text = font.render(f"{self.wind_speed:.1f} kt", True, (255, 255, 255))
        text_rect = speed_text.get_rect(center=(x, y + 45))
        surface.blit(speed_text, text_rect)
