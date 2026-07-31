import pygame
import random
import math

class WeatherSystem:
    def __init__(self):
        self.wind_angle = random.randint(0, 359)
        self.wind_speed = 0.0

    def update_wind(self):
        # Rüzgarın yönü her güncellendiğinde yumuşakça değişir
        self.wind_angle = (self.wind_angle + random.randint(-45, 45)) % 360

    def draw_wind_indicator(self, surface, x, y, font):
        # Arka plan ve pusula çemberi
        pygame.draw.circle(surface, (30, 40, 50), (x, y), 30)
        pygame.draw.circle(surface, (100, 110, 120), (x, y), 30, 2)
        
        # Rüzgar yönü çizgisi
        rad = math.radians(self.wind_angle)
        end_x = x + math.sin(rad) * 20
        end_y = y - math.cos(rad) * 20
        pygame.draw.line(surface, (0, 255, 100), (x, y), (end_x, end_y), 3)
        pygame.draw.circle(surface, (255, 50, 50), (int(end_x), int(end_y)), 4)
        
        # Hız metni
        speed_text = font.render(f"{self.wind_speed:.1f} kt", True, (255, 255, 255))
        text_rect = speed_text.get_rect(center=(x, y + 45))
        surface.blit(speed_text, text_rect)
