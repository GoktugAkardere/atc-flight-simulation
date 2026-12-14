import pygame
import math
import os
import random
from aircraft import Aircraft
from weather import WeatherSystem
from runways import RunwayManager
from ui import UIManager, SoundManager, RED

BG_COLOR = (10, 15, 30)

def get_high_score():
    if not os.path.exists("highscore.txt"): return 0
    try:
        with open("highscore.txt", "r") as f: return int(f.read().strip())
    except: return 0

def save_high_score(score):
    with open("highscore.txt", "w") as f: f.write(str(score))

def main():
    pygame.init()
    logical_size = (1000, 750)
    screen = pygame.display.set_mode(logical_size, pygame.SCALED)
    pygame.display.set_caption("Air Traffic Control Simulation V4")
    clock = pygame.time.Clock()

    ui_manager = UIManager()
    weather = WeatherSystem()
    sound = SoundManager()
    runway_mgr = RunwayManager()
    popups = []  # ekranda yükselip kaybolan yazılar: [metin, x, y, kalan_kare, renk]

    current_state = "MENU"
    endless_unlocked = True  # Endless mod baştan açık
    game_mode = "CAREER"
    current_day = 1
    day_targets = {1: 5, 2: 10, 3: 15, 4: 20, 5: 30}
    day_landed_count = 0
    money = 0
    upgrades = {"precision_radar": False, "wind_shield": False, "autopilot_assist": False, "time_bender": False}

    bullet_time_charges = 3
    is_bullet_time_active = False
    bullet_time_timer = 0
    day_banner_timer = 0
    in_shop_menu = False

    aircraft_list = []
    selected_aircraft = None
    score = 0
    high_score = get_high_score()
    game_over = False
    game_over_reason = ""

    base_spawn_rate = 4000
    current_spawn_rate = base_spawn_rate
    spawn_event = pygame.USEREVENT + 1
    wind_change_event = pygame.USEREVENT + 2
    storm_event = pygame.USEREVENT + 3
    is_fullscreen = False

    def spawn_level():
        # Kariyerde gün sayısı, endless modda tüm tipler açık
        return current_day if (game_mode == "CAREER" and isinstance(current_day, int)) else 99

    running = True
    while running:
        clock.tick(60)
        time_factor = 0.25 if current_state == "GAME" and is_bullet_time_active else 1.0
        if is_bullet_time_active:
            bullet_time_timer -= 1
            if bullet_time_timer <= 0: is_bullet_time_active = False

        if current_state == "GAME" and not in_shop_menu and day_banner_timer <= 0:
            if any(ac.fuel < 50 for ac in aircraft_list) and not game_over: sound.play('alarm')
            else: sound.stop_alarm()
        else: sound.stop_alarm()

        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            elif event.type == spawn_event and current_state == "GAME" and not game_over and not in_shop_menu and day_banner_timer <= 0:
                aircraft_list.append(Aircraft(spawn_level()))
            
            # Fırtına hücreleri
            elif event.type == storm_event and current_state == "GAME" and not game_over and not in_shop_menu and day_banner_timer <= 0:
                weather.maybe_spawn_storm(spawn_level())

            # Dinamik Rüzgar Sistemi
            elif event.type == wind_change_event and current_state == "GAME" and not game_over and not in_shop_menu and day_banner_timer <= 0:
                weather.update_wind()
                if game_mode == "CAREER":
                    max_wind = 0.2 + (current_day * 0.15)
                    weather.wind_speed = random.uniform(0.05, max_wind)
                else:
                    weather.wind_speed = random.uniform(0.4, 1.0)
                    
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                if current_state == "MENU":
                    if ui_manager.menu_rects["career"].collidepoint(mx, my):
                        game_mode, current_day, day_landed_count, money = "CAREER", 1, 0, 0
                        for k in upgrades: upgrades[k] = False
                        score, base_spawn_rate = 0, 4000
                        current_spawn_rate = base_spawn_rate
                        pygame.time.set_timer(spawn_event, current_spawn_rate)
                        pygame.time.set_timer(wind_change_event, 8000)
                        weather.update_wind()
                        weather.wind_speed = random.uniform(0.1, 0.3)
                        aircraft_list, selected_aircraft, game_over, in_shop_menu, day_banner_timer, current_state = [Aircraft(spawn_level())], None, False, False, 120, "GAME"
                        weather.clear_storms(); runway_mgr.reset(spawn_level()); popups.clear(); pygame.time.set_timer(storm_event, 10000)
                        sound.play('select')
                    elif ui_manager.menu_rects["endless"].collidepoint(mx, my) and endless_unlocked:
                        game_mode, score, base_spawn_rate = "ENDLESS", 0, 4000
                        current_spawn_rate = base_spawn_rate
                        pygame.time.set_timer(spawn_event, current_spawn_rate)
                        pygame.time.set_timer(wind_change_event, 7000)
                        weather.update_wind()
                        weather.wind_speed = random.uniform(0.4, 1.0)
                        aircraft_list, selected_aircraft, game_over, in_shop_menu, day_banner_timer, current_state = [Aircraft(spawn_level())], None, False, False, 0, "GAME"
                        weather.clear_storms(); runway_mgr.reset(spawn_level()); popups.clear(); pygame.time.set_timer(storm_event, 9000)
                        sound.play('select')
                    elif ui_manager.menu_rects["quit"].collidepoint(mx, my): running = False
                elif current_state == "GAME" and in_shop_menu:
                    up_clicked = ui_manager.handle_shop_click(mx, my, money, upgrades)
                    if up_clicked:
                        money -= up_clicked.get("cost", 0)
                        upgrades[up_clicked["id"]] = True
                        sound.play('select')
                elif current_state == "GAME" and not game_over and day_banner_timer <= 0:
                    if event.button == 1:
                        clicked_any = False
                        for ac in aircraft_list:
                            if math.hypot(ac.x - mx, ac.y - my) < 15:
                                selected_aircraft, clicked_any = ac, True
                                sound.play('select'); break
                        if not clicked_any: selected_aircraft = None
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_f:
                    is_fullscreen = not is_fullscreen
                    screen = pygame.display.set_mode(logical_size, pygame.SCALED | pygame.FULLSCREEN) if is_fullscreen else pygame.display.set_mode(logical_size, pygame.SCALED)
                elif event.key == pygame.K_ESCAPE:
                    current_state = "MENU"
                    sound.stop_alarm()
                elif current_state == "GAME" and event.key == pygame.K_SPACE and not game_over and not in_shop_menu and day_banner_timer <= 0:
                    if upgrades["time_bender"] and bullet_time_charges > 0 and not is_bullet_time_active:
                        is_bullet_time_active, bullet_time_charges, bullet_time_timer = True, bullet_time_charges - 1, 300
                elif current_state == "GAME" and event.key == pygame.K_h and not game_over and not in_shop_menu and day_banner_timer <= 0:
                    if selected_aircraft and selected_aircraft in aircraft_list:
                        selected_aircraft.toggle_hold(); sound.play('select')
                elif current_state == "GAME" and in_shop_menu and event.key == pygame.K_n:
                    in_shop_menu, day_landed_count, bullet_time_charges = False, 0, 3
                    if isinstance(current_day, int) and current_day <= 5:
                        base_spawn_rate = max(2000, 4000 - (current_day * 400))
                        current_spawn_rate = base_spawn_rate
                        pygame.time.set_timer(spawn_event, current_spawn_rate)
                        pygame.time.set_timer(wind_change_event, 8000)
                    aircraft_list, selected_aircraft, day_banner_timer = [Aircraft(spawn_level())], None, 120
                    weather.clear_storms(); runway_mgr.reset(spawn_level()); popups.clear(); pygame.time.set_timer(storm_event, 10000)
                elif current_state == "GAME" and game_over and event.key == pygame.K_r:
                    current_state, game_over = "MENU", False

        if current_state == "GAME":
            if day_banner_timer > 0: day_banner_timer -= 1
            elif not game_over and not in_shop_menu:
                keys = pygame.key.get_pressed()
                if selected_aircraft and selected_aircraft in aircraft_list:
                    turn_speed = (3.5 if upgrades["autopilot_assist"] else 2.5) * selected_aircraft.turn_rate
                    if keys[pygame.K_LEFT]:
                        selected_aircraft.holding = False  # elle yön vermek beklemeyi bozar
                        selected_aircraft.heading = (selected_aircraft.heading - turn_speed) % 360
                    elif keys[pygame.K_RIGHT]:
                        selected_aircraft.holding = False
                        selected_aircraft.heading = (selected_aircraft.heading + turn_speed) % 360
                    if keys[pygame.K_UP]: selected_aircraft.change_speed(0.02)
                    elif keys[pygame.K_DOWN]: selected_aircraft.change_speed(-0.02)

                weather.update_storms(time_factor)
                closed_rw = runway_mgr.update(time_factor)
                if closed_rw:
                    sound.play('select')
                    popups.append([f"RWY {closed_rw.name} CLOSED", closed_rw.rect.centerx, closed_rw.rect.top - 10, 120, (255, 80, 80)])
                cleaned_list = []
                for ac in aircraft_list:
                    eff_wind_speed = weather.wind_speed * 0.1 if upgrades["wind_shield"] else weather.wind_speed
                    turb = weather.turbulence_at(ac.x, ac.y)
                    if upgrades["wind_shield"]: turb *= 0.6
                    ac.move(weather.wind_angle, eff_wind_speed, time_factor, turb)
                    if ac.fuel <= 0:
                        game_over, game_over_reason = True, f"CRASH: {ac.id} ran out of fuel!"
                        sound.play('collision'); sound.stop_alarm()
                        if score > high_score: save_high_score(score)
                    if not ac.is_out_of_bounds(): cleaned_list.append(ac)
                    elif ac == selected_aircraft: selected_aircraft = None
                aircraft_list = cleaned_list

                landed_aircraft = []
                for ac in aircraft_list:
                    # Pist/helipad kontrolü: açık mı, uçak tipi uygun mu, yön doğru mu
                    site = runway_mgr.try_land(ac)
                    if site:
                            landed_aircraft.append(ac)
                            score, day_landed_count = score + 1, day_landed_count + 1
                            sound.play('landing')
                            gained = ac.reward
                            notes = []
                            if ac.fuel < 50:
                                gained += 250; notes.append("MAYDAY")
                            # Rüzgâra karşı iniş bonusu (uçağın burnu rüzgârın geldiği yöne bakıyorsa)
                            w = math.radians(weather.wind_angle)
                            h = math.radians(ac.heading)
                            if weather.wind_speed > 0.15 and (math.sin(h) * math.cos(w) - math.cos(h) * math.sin(w)) < -0.5:
                                gained += 50; notes.append("HEADWIND")
                            money += gained
                            txt = f"+${gained}" + (f" {' '.join(notes)}" if notes else "")
                            popups.append([txt, ac.x, ac.y - 10, 90, (120, 255, 150)])
                            if game_mode == "ENDLESS":
                                current_spawn_rate = max(1200, base_spawn_rate - (score * 150))
                                pygame.time.set_timer(spawn_event, current_spawn_rate)
                            if score > high_score: high_score = score; save_high_score(high_score)
                for ac in landed_aircraft:
                    if ac == selected_aircraft: selected_aircraft = None
                    aircraft_list.remove(ac)

                if game_mode == "CAREER" and current_day in day_targets:
                    if day_landed_count >= day_targets[current_day]:
                        money += 500
                        if current_day == 5:
                            game_mode, current_day, endless_unlocked, current_state = "ENDLESS", "MAX", True, "MENU"
                        else:
                            current_day += 1; in_shop_menu = True

        if current_state == "MENU": ui_manager.draw_main_menu(screen, endless_unlocked)
        elif current_state == "GAME":
            screen.fill(BG_COLOR)
            if in_shop_menu: ui_manager.draw_shop_menu(screen, money, upgrades)
            else:
                ui_manager.draw_radar_rings(screen); weather.draw_storms(screen); runway_mgr.draw(screen, ui_manager.font)
                if not game_over and day_banner_timer <= 0:
                    for i in range(len(aircraft_list)):
                        for j in range(i + 1, len(aircraft_list)):
                            ac1, ac2 = aircraft_list[i], aircraft_list[j]
                            dist = math.hypot(ac1.x - ac2.x, ac1.y - ac2.y)
                            if dist < 33 + ac1.radius + ac2.radius:
                                pygame.draw.circle(screen, RED, (int(ac1.x), int(ac1.y)), 30, 1)
                                pygame.draw.circle(screen, RED, (int(ac2.x), int(ac2.y)), 30, 1)
                            if dist < ac1.radius + ac2.radius:
                                game_over, game_over_reason = True, f"COLLISION between {ac1.id} and {ac2.id}!"
                                sound.play('collision'); sound.stop_alarm()
                                if score > high_score: save_high_score(score)
                for ac in aircraft_list: ac.draw(screen, ac == selected_aircraft, ui_manager.font, upgrades["precision_radar"])
                # Ödül / olay yazıları
                for p in popups:
                    surf = ui_manager.font.render(p[0], True, p[4])
                    surf.set_alpha(min(255, int(p[3] * 4)))
                    screen.blit(surf, surf.get_rect(center=(int(p[1]), int(p[2]))))
                    p[2] -= 0.4; p[3] -= 1
                popups[:] = [p for p in popups if p[3] > 0]
                runway_mgr.draw_status(screen, ui_manager.font)
                t_val = day_targets.get(current_day, 0) if isinstance(current_day, int) else 0
                ui_manager.draw_hud_v2(screen, score, high_score, current_day, day_landed_count, t_val, money, game_mode, bullet_time_charges, is_bullet_time_active, upgrades)
                weather.draw_wind_indicator(screen, 1000 - 60, 50, ui_manager.font)
                ui_manager.draw_aircraft_legend(screen, spawn_level())
                if day_banner_timer > 0: ui_manager.draw_day_banner(screen, current_day)
                if game_over: ui_manager.draw_game_over(screen, game_over_reason)
        pygame.display.flip()
    sound.stop_alarm(); pygame.quit()

if __name__ == "__main__": main()
