import pygame
import random
import math

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 750
WHITE = (255, 255, 255)


def _heading_in(h, lo, hi):
    """lo-hi aralığında mı? (0'ı geçen aralıklar için de çalışır, örn. 345-15)"""
    h %= 360
    return lo <= h <= hi if lo <= hi else (h >= lo or h <= hi)


class Runway:
    """Bir pist. orientation 'H' (yatay, 09/27) veya 'V' (dikey, 36/18)."""

    def __init__(self, name, rect, orientation, min_level=1, banned_types=()):
        self.name = name
        self.rect = rect
        self.orientation = orientation
        self.min_level = min_level
        self.banned_types = set(banned_types)
        self.closed_timer = 0
        self.close_reason = ""

    @property
    def is_closed(self):
        return self.closed_timer > 0

    def heading_ok(self, heading):
        if self.orientation == 'H':
            return _heading_in(heading, 75, 105) or _heading_in(heading, 255, 285)
        return _heading_in(heading, 345, 15) or _heading_in(heading, 165, 195)

    def accepts(self, ac):
        """Bu uçak şu an bu piste inebilir mi?"""
        if self.is_closed or ac.type_key in self.banned_types:
            return False
        if not self.rect.collidepoint(ac.x, ac.y):
            return False
        return ac.any_heading or self.heading_ok(ac.heading)

    # ---------------- çizim ----------------
    def draw_approach(self, surface, font):
        """ILS yaklaşma hattı, koni ve MM/OM işaretleri."""
        rw = self.rect
        col_line = (70, 120, 160) if not self.is_closed else (110, 60, 60)
        col_cone = (40, 70, 100) if not self.is_closed else (70, 40, 40)
        for side in (-1, 1):
            if self.orientation == 'H':
                start = rw.left if side < 0 else rw.right
                for d in range(20, 330, 16):
                    x1 = start + side * d
                    pygame.draw.line(surface, col_line, (x1, rw.centery), (x1 + side * 8, rw.centery), 1)
                far = start + side * 320
                pygame.draw.line(surface, col_cone, (start, rw.centery), (far, rw.centery - 40), 1)
                pygame.draw.line(surface, col_cone, (start, rw.centery), (far, rw.centery + 40), 1)
                for dist, nm in ((110, "MM"), (240, "OM")):
                    mx = start + side * dist
                    pygame.draw.line(surface, col_line, (mx, rw.centery - 6), (mx, rw.centery + 6), 1)
                    t = font.render(nm, True, col_line)
                    surface.blit(t, t.get_rect(center=(mx, rw.centery + 16)))
            else:
                start = rw.top if side < 0 else rw.bottom
                length = 260 if side < 0 else 160
                for d in range(20, length, 16):
                    y1 = start + side * d
                    pygame.draw.line(surface, col_line, (rw.centerx, y1), (rw.centerx, y1 + side * 8), 1)
                far = start + side * length
                pygame.draw.line(surface, col_cone, (rw.centerx, start), (rw.centerx - 30, far), 1)
                pygame.draw.line(surface, col_cone, (rw.centerx, start), (rw.centerx + 30, far), 1)

    def draw(self, surface, font):
        rw = self.rect
        horiz = self.orientation == 'H'
        pygame.draw.rect(surface, (42, 45, 50), rw)
        pygame.draw.rect(surface, (210, 210, 210), rw, 1)
        n1, n2 = self.name.split("/")

        if horiz:
            for end_x in (rw.left + 3, rw.right - 9):
                for k in range(4):
                    yy = rw.top + 3 + k * 4
                    pygame.draw.line(surface, WHITE, (end_x, yy), (end_x + 6, yy), 2)
            surface.blit(pygame.transform.rotate(font.render(n1, True, WHITE), -90), (rw.left + 12, rw.top + 2))
            surface.blit(pygame.transform.rotate(font.render(n2, True, WHITE), 90), (rw.right - 26, rw.top + 2))
            for x in range(rw.left + 32, rw.right - 34, 14):
                pygame.draw.line(surface, WHITE, (x, rw.centery), (x + 7, rw.centery), 1)
            for x in range(rw.left, rw.right + 1, 16):
                pygame.draw.circle(surface, (255, 240, 180), (x, rw.top - 2), 1)
                pygame.draw.circle(surface, (255, 240, 180), (x, rw.bottom + 1), 1)
        else:
            for end_y in (rw.top + 3, rw.bottom - 9):
                for k in range(4):
                    xx = rw.left + 3 + k * 4
                    pygame.draw.line(surface, WHITE, (xx, end_y), (xx, end_y + 6), 2)
            t1 = font.render(n1, True, WHITE); t2 = font.render(n2, True, WHITE)
            surface.blit(pygame.transform.rotate(t1, 180), t1.get_rect(center=(rw.centerx, rw.top + 20)))
            surface.blit(t2, t2.get_rect(center=(rw.centerx, rw.bottom - 20)))
            for y in range(rw.top + 32, rw.bottom - 34, 14):
                pygame.draw.line(surface, WHITE, (rw.centerx, y), (rw.centerx, y + 7), 1)
            for y in range(rw.top, rw.bottom + 1, 16):
                pygame.draw.circle(surface, (255, 240, 180), (rw.left - 2, y), 1)
                pygame.draw.circle(surface, (255, 240, 180), (rw.right + 1, y), 1)

        # Kısıt etiketi (ör. "NO HEAVY")
        if self.banned_types:
            lbl = font.render("SHORT - NO HEAVY", True, (200, 140, 255))
            pos = (rw.right + 6, rw.centery - 7) if not horiz else (rw.centerx - lbl.get_width() // 2, rw.top - 18)
            surface.blit(lbl, pos)

        # Kapalı pist: kırmızı X ve yanıp sönen yazı
        if self.is_closed:
            pygame.draw.line(surface, (255, 50, 50), rw.topleft, rw.bottomright, 3)
            pygame.draw.line(surface, (255, 50, 50), rw.topright, rw.bottomleft, 3)
            if pygame.time.get_ticks() % 800 < 500:
                secs = int(self.closed_timer / 60) + 1
                t = font.render(f"RWY {self.name} CLOSED {secs}s", True, (255, 80, 80))
                if horiz:
                    surface.blit(t, t.get_rect(center=(rw.centerx, rw.top - 30)))
                else:
                    surface.blit(t, (rw.right + 6, rw.centery + 10))


class Helipad:
    """Hastane helipadi: yalnızca helikopterler, her yönden iner."""

    def __init__(self, center, min_level=2):
        self.center = center
        self.radius = 14
        self.min_level = min_level
        self.name = "H"

    def accepts(self, ac):
        if ac.type_key != "HELI":
            return False
        return math.hypot(ac.x - self.center[0], ac.y - self.center[1]) < self.radius

    def draw(self, surface, font):
        x, y = self.center
        pygame.draw.circle(surface, (40, 45, 55), (x, y), self.radius)
        pygame.draw.circle(surface, (255, 255, 120), (x, y), self.radius, 2)
        h = font.render("H", True, (255, 255, 120))
        surface.blit(h, h.get_rect(center=(x, y)))
        # Hastane binası
        pygame.draw.rect(surface, (70, 80, 95), pygame.Rect(x - 22, y + 16, 44, 14))
        pygame.draw.line(surface, (255, 60, 60), (x, y + 18), (x, y + 28), 2)
        pygame.draw.line(surface, (255, 60, 60), (x - 5, y + 23), (x + 5, y + 23), 2)
        lbl = font.render("HOSPITAL (HELI)", True, (255, 255, 120))
        surface.blit(lbl, lbl.get_rect(center=(x, y + 42)))


CLOSE_REASONS = ["disabled aircraft", "bird strike check", "debris on runway", "snow removal", "lighting failure"]


class RunwayManager:
    """Pistleri, helipadi ve pist kapanma olaylarını yönetir."""

    def __init__(self):
        main_rect = pygame.Rect((SCREEN_WIDTH - 160) // 2, (SCREEN_HEIGHT - 20) // 2, 160, 20)
        self.runways = [
            Runway("09/27", main_rect, 'H', min_level=1),
            Runway("36/18", pygame.Rect(740, 400, 20, 140), 'V', min_level=3, banned_types=("HEAVY",)),
        ]
        self.helipad = Helipad((300, 470), min_level=2)
        self.level = 1
        self.closure_check_timer = 60 * 20

    def reset(self, level):
        self.level = level
        for r in self.runways:
            r.closed_timer = 0
        self.closure_check_timer = 60 * 20  # ilk kapanma en erken 20 sn sonra

    def active_runways(self):
        return [r for r in self.runways if self.level >= r.min_level]

    def helipad_active(self):
        return self.level >= self.helipad.min_level

    def update(self, time_factor):
        """Kapanma sayaçlarını işletir; ara sıra rastgele bir pisti kapatır. Kapanan pistin adını döndürür."""
        for r in self.runways:
            if r.closed_timer > 0:
                r.closed_timer = max(0, r.closed_timer - time_factor)
        if self.level < 2:
            return None
        self.closure_check_timer -= time_factor
        if self.closure_check_timer > 0:
            return None
        self.closure_check_timer = 60 * 30  # her 30 sn'de bir zar at
        active = self.active_runways()
        open_rw = [r for r in active if not r.is_closed]
        # Aynı anda tüm pistleri kapatma (tek pistliyse ara sıra o da kapanabilir)
        if len(open_rw) < len(active) or random.random() > 0.35:
            return None
        rw = random.choice(open_rw)
        rw.closed_timer = random.randint(60 * 12, 60 * 20)
        rw.close_reason = random.choice(CLOSE_REASONS)
        return rw

    def try_land(self, ac):
        """Uçak bir pist/helipada inebiliyorsa o yeri döndürür, yoksa None."""
        if self.helipad_active() and self.helipad.accepts(ac):
            return self.helipad
        for r in self.active_runways():
            if r.accepts(ac):
                return r
        return None

    def draw(self, surface, font):
        for r in self.active_runways():
            r.draw_approach(surface, font)
        # Ana pistin taksiyolu / apron / terminal
        rw = self.runways[0].rect
        apron = pygame.Rect(rw.centerx - 45, rw.bottom + 16, 90, 22)
        pygame.draw.rect(surface, (38, 44, 52), apron)
        pygame.draw.rect(surface, (70, 80, 95), pygame.Rect(apron.left + 10, apron.bottom, 70, 10))
        tw_y = rw.bottom + 9
        pygame.draw.line(surface, (55, 62, 70), (rw.left + 8, tw_y), (rw.right - 8, tw_y), 4)
        for x in (rw.left + 12, rw.centerx, rw.right - 12):
            pygame.draw.line(surface, (55, 62, 70), (x, rw.bottom), (x, tw_y), 4)
        pygame.draw.line(surface, (200, 180, 40), (rw.left + 8, tw_y), (rw.right - 8, tw_y), 1)
        # İkinci pist açıksa ana taksiyoluna bağla
        if len(self.active_runways()) > 1:
            r2 = self.runways[1].rect
            pygame.draw.lines(surface, (55, 62, 70), False,
                              [(rw.right - 8, tw_y), (r2.left - 10, tw_y), (r2.left - 10, r2.top + 30), (r2.left, r2.top + 30)], 4)
        for r in self.active_runways():
            r.draw(surface, font)
        if self.helipad_active():
            self.helipad.draw(surface, font)

    def draw_status(self, surface, font):
        """Ekranın üst ortasında kapalı pist uyarısı (NOTAM)."""
        y = 12
        for r in self.active_runways():
            if r.is_closed:
                t = font.render(f"NOTAM: RWY {r.name} CLOSED - {r.close_reason.upper()}", True, (255, 90, 90))
                rect = t.get_rect(center=(SCREEN_WIDTH // 2, y + 8))
                bg = pygame.Surface((rect.width + 16, rect.height + 6), pygame.SRCALPHA)
                bg.fill((60, 0, 0, 170))
                surface.blit(bg, (rect.left - 8, rect.top - 3))
                surface.blit(t, rect)
                y += 24
