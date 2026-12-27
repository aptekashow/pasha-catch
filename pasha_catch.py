# -*- coding: utf-8 -*-
"""Пародийная аркада «Паша Техник: лови!» — pygame.
Установка: py -m pip install pygame
Запуск: py pasha_catch.py
Управление: ← → или A/D, пробел — пауза, Enter — заново, Esc — выход.
"""
import math
import random
import sys
from pathlib import Path
import pygame

W, H, FPS = 1000, 700, 60
BASE_DIR = Path(__file__).resolve().parent
ASSET_DIR = BASE_DIR / "assets"
RECORD = Path.home() / ".pasha_catch_record.txt"

def read_record():
    try:
        return int(RECORD.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0

def write_record(n):
    try:
        RECORD.write_text(str(n), encoding="utf-8")
    except OSError:
        pass

def text(dst, value, font, color, center):
    img = font.render(value, True, color)
    dst.blit(img, img.get_rect(center=center))

def background(dst, t):
    dst.fill((91, 183, 237))
    for x, y in ((160, 145), (520, 105), (830, 175)):
        x += int(math.sin(t * .25 + x) * 10)
        pygame.draw.circle(dst, (239, 249, 255), (x, y), 26)
        pygame.draw.circle(dst, (239, 249, 255), (x+25, y+8), 22)
        pygame.draw.circle(dst, (239, 249, 255), (x-24, y+10), 19)
        pygame.draw.rect(dst, (239, 249, 255), (x-24, y+4, 73, 25))
    for x in range(-20, W+40, 72):
        base = 510 + int(math.sin(x*.03)*17)
        pygame.draw.polygon(dst, (45, 130, 102), [(x,base),(x+35,base-125),(x+70,base)])
        pygame.draw.polygon(dst, (37, 112, 91), [(x+12,base-35),(x+35,base-103),(x+58,base-35)])
    pygame.draw.rect(dst, (91, 166, 66), (0, 510, W, H-510))
    pygame.draw.rect(dst, (62, 132, 54), (0, 510, W, 12))
    for x in range(15, W, 34):
        y = 525 + x*7 % 140
        pygame.draw.line(dst, (150, 207, 93), (x,y), (x-4,y-9), 2)

def load_assets():
    pasha = pygame.image.load(ASSET_DIR / "pasha.png").convert_alpha()
    leaf = pygame.image.load(ASSET_DIR / "maple_leaf.png").convert_alpha()
    return pygame.transform.smoothscale(pasha, (240, 368)), pygame.transform.smoothscale(leaf, (64, 69))

def draw_pasha(dst, x, sprite, t, move=0.0, flash=False):
    # Плавное покачивание корпуса и наклон в сторону движения.
    bob = math.sin(t * 7.0) * 3.0
    angle = max(-5.0, min(5.0, -move * 0.018)) + math.sin(t * 3.5) * 1.2
    image = sprite.copy()
    if flash:
        tint = pygame.Surface(image.get_size(), pygame.SRCALPHA)
        tint.fill((255, 190, 70, 55))
        image.blit(tint, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
    image = pygame.transform.rotozoom(image, angle, 1.0)
    dst.blit(image, image.get_rect(center=(x, int(498 + bob)))))

def draw_item(dst, item, leaf_sprite):
    x, y = int(item["x"]), int(item["y"])
    kind = item["kind"]
    angle = item.get("angle", 0.0)
    if kind == "syringe":
        # Условная игровая пиктограмма, без реалистичных деталей.
        surf = pygame.Surface((58, 24), pygame.SRCALPHA)
        pygame.draw.rect(surf, (235,245,250), (10,5,34,13), border_radius=3)
        pygame.draw.rect(surf, (210,70,70), (12,7,10,9), border_radius=2)
        pygame.draw.rect(surf, (80,95,110), (44,8,7,7))
        pygame.draw.line(surf, (80,95,110), (51,11), (58,11), 2)
        pygame.draw.line(surf, (80,95,110), (5,3), (5,20), 2)
        pygame.draw.line(surf, (80,95,110), (5,11), (10,11), 2)
        surf = pygame.transform.rotate(surf, -25 + angle)
        dst.blit(surf, surf.get_rect(center=(x, y)))
    elif kind == "pill":
        surf = pygame.Surface((48, 34), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (90,65,55), (3,4,42,25))
        pygame.draw.ellipse(surf, (248,242,222), (5,6,38,21))
        pygame.draw.arc(surf, (220,75,85), (5,6,38,21), -math.pi/2, math.pi/2, 11)
        pygame.draw.line(surf, (180,170,150), (24,7), (24,26), 2)
        surf = pygame.transform.rotate(surf, angle)
        dst.blit(surf, surf.get_rect(center=(x, y)))
    else:
        sway = math.sin(item.get("phase", 0.0)) * 9
        surf = pygame.transform.rotate(leaf_sprite, angle)
        dst.blit(surf, surf.get_rect(center=(int(x+sway), y)))

def main():
    pygame.init()
    pygame.display.set_caption("Паша Техник: лови!")
    screen = pygame.display.set_mode((W,H))
    clock = pygame.time.Clock()
    pasha_sprite, leaf_sprite = load_assets()
    font = pygame.font.SysFont("arial", 29, bold=True)
    big = pygame.font.SysFont("arial", 56, bold=True)
    small = pygame.font.SysFont("arial", 21)
    px, py = W//2, 525
    objects = []
    particles = []
    score, lives, level = 0, 5, 1
    record = read_record()
    spawn, elapsed, flash = 0.0, 0.0, 0.0
    player_velocity = 0.0
    catch_pulse = 0.0
    paused = over = False
    t = 0.0
    running = True
    while running:
        dt = min(clock.tick(FPS)/1000, .04)
        t += dt
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    running = False
                elif e.key == pygame.K_SPACE and not over:
                    paused = not paused
                elif e.key == pygame.K_RETURN and over:
                    px, objects, particles, score, lives, level = W//2, [], [], 0, 5, 1
                    spawn = elapsed = flash = catch_pulse = 0.0
                    paused = over = False
        keys = pygame.key.get_pressed()
        if not paused and not over:
            elapsed += dt
            level = 1 + score//12
            old_px = px
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                px -= 440*dt
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                px += 440*dt
            px = max(100, min(W-125, px))
            player_velocity = (px - old_px) / max(dt, 0.001)
            spawn -= dt
            if spawn <= 0:
                lane = random.choice([145,380,620,855])
                objects.append({"x":lane+random.randint(-40,40),"y":145,
                                "vy":190+level*22+random.random()*45,
                                "kind":random.choice(["syringe","pill","leaf"]),
                                "angle":random.uniform(-18,18),
                                "spin":random.choice([-1,1])*random.uniform(55,125),
                                "phase":random.random()*math.tau})
                spawn = max(.34, 1.0-level*.065)
            catch = pygame.Rect(int(px-68), 525, 136, 58)
            for obj in objects[:]:
                obj["y"] += obj["vy"]*dt
                obj["angle"] += obj["spin"]*dt
                obj["phase"] += dt*5.0
                obj["x"] += math.sin(obj["phase"]*0.7)*18*dt
                hit = pygame.Rect(int(obj["x"]-22),int(obj["y"]-19),44,38)
                if catch.colliderect(hit):
                    objects.remove(obj)
                    score += 1
                    flash = .20
                    catch_pulse = .22
                    for _ in range(13):
                        a = random.random()*math.tau
                        speed = random.uniform(65, 210)
                        particles.append({"x":obj["x"],"y":obj["y"],
                                          "vx":math.cos(a)*speed,"vy":math.sin(a)*speed-45,
                                          "life":random.uniform(.28,.55),"max":.55,
                                          "r":random.randint(2,5)})
                elif obj["y"] > H-15:
                    objects.remove(obj)
                    lives -= 1
                    if lives <= 0:
                        over = True
                        if score > record:
                            record = score
                            write_record(record)
            flash = max(0, flash-dt)
            catch_pulse = max(0, catch_pulse-dt)
            for particle in particles[:]:
                particle["life"] -= dt
                particle["x"] += particle["vx"]*dt
                particle["y"] += particle["vy"]*dt
                particle["vy"] += 360*dt
                if particle["life"] <= 0:
                    particles.remove(particle)

        background(screen,t)
        for obj in objects:
            draw_item(screen,obj,leaf_sprite)
        for particle in particles:
            k = max(0.0, particle["life"]/particle["max"])
            radius = max(1, int(particle["r"]*k))
            pygame.draw.circle(screen,(255,220,95),(int(particle["x"]),int(particle["y"])),radius)
        draw_pasha(screen,int(px),pasha_sprite,t,player_velocity,flash>0)
        if catch_pulse > 0:
            radius = int(45 + (0.22-catch_pulse)*100)
            pygame.draw.circle(screen,(255,235,120),(int(px),548),radius,3)
        pygame.draw.rect(screen,(29,47,64),(15,15,W-30,58),border_radius=15)
        pygame.draw.rect(screen,(110,150,170),(15,15,W-30,58),2,border_radius=15)
        text(screen,f"Счёт: {score}",font,(255,255,255),(125,44))
        text(screen,f"Жизни: {lives}",font,(255,255,255),(485,44))
        text(screen,f"Уровень: {level}",font,(255,218,65),(850,44))
        text(screen,f"Рекорд: {record}",small,(255,255,255),(W-82,91))
        if paused or over:
            shade=pygame.Surface((W,H),pygame.SRCALPHA)
            shade.fill((0,0,0,150))
            screen.blit(shade,(0,0))
            if paused:
                text(screen,"ПАУЗА",big,(255,255,255),(W//2,H//2-25))
                text(screen,"Пробел — продолжить",font,(255,255,255),(W//2,H//2+40))
            else:
                text(screen,"ИГРА ОКОНЧЕНА",big,(255,255,255),(W//2,H//2-70))
                text(screen,f"Счёт: {score}   Рекорд: {record}",font,(255,218,65),(W//2,H//2))
                text(screen,"Enter — ещё раз   Esc — выход",small,(255,255,255),(W//2,H//2+55))
        pygame.display.flip()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
