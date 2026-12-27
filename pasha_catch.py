# -*- coding: utf-8 -*-
"""Пародийная аркада «Паша Техник: лови!» — pygame.
Установка: py -m pip install -r requirements.txt
Запуск: py pasha_catch.py
Управление: ← → или A/D, пробел — пауза, Enter — заново, Esc — выход.
"""
import math, random, sys
from pathlib import Path
import pygame

W, H, FPS = 1000, 700, 60
RECORD = Path.home() / ".pasha_catch_record.txt"

def read_record():
    try: return int(RECORD.read_text(encoding="utf-8"))
    except (OSError, ValueError): return 0

def write_record(n):
    try: RECORD.write_text(str(n), encoding="utf-8")
    except OSError: pass

def text(dst, value, font, color, center):
    img=font.render(value,True,color); dst.blit(img,img.get_rect(center=center))

def background(dst,t):
    dst.fill((91,183,237))
    for x,y in ((160,145),(520,105),(830,175)):
        x+=int(math.sin(t*.25+x)*10)
        pygame.draw.circle(dst,(239,249,255),(x,y),26)
        pygame.draw.circle(dst,(239,249,255),(x+25,y+8),22)
        pygame.draw.circle(dst,(239,249,255),(x-24,y+10),19)
        pygame.draw.rect(dst,(239,249,255),(x-24,y+4,73,25))
    for x in range(-20,W+40,72):
        base=510+int(math.sin(x*.03)*17)
        pygame.draw.polygon(dst,(45,130,102),[(x,base),(x+35,base-125),(x+70,base)])
        pygame.draw.polygon(dst,(37,112,91),[(x+12,base-35),(x+35,base-103),(x+58,base-35)])
    pygame.draw.rect(dst,(91,166,66),(0,510,W,H-510))
    pygame.draw.rect(dst,(62,132,54),(0,510,W,12))
    for x in range(15,W,34):
        y=525+x*7%140; pygame.draw.line(dst,(150,207,93),(x,y),(x-4,y-9),2)

def draw_pasha(dst,x,y,flash=False):
    pygame.draw.line(dst,(40,43,52),(x-10,y+82),(x-25,y+116),15)
    pygame.draw.line(dst,(40,43,52),(x+20,y+82),(x+36,y+116),15)
    pygame.draw.ellipse(dst,(28,30,36),(x-47,y+107,35,13))
    pygame.draw.ellipse(dst,(28,30,36),(x+21,y+107,37,13))
    pygame.draw.ellipse(dst,(67,78,100),(x-39,y+22,78,82))
    pygame.draw.ellipse(dst,(92,104,130),(x-24,y+35,48,58))
    pygame.draw.circle(dst,(65,72,91),(x,y+13),37)
    pygame.draw.ellipse(dst,(222,177,145),(x-25,y-20,53,65))
    pygame.draw.arc(dst,(42,38,42),(x-27,y-29,57,42),math.pi,2*math.pi,9)
    pygame.draw.rect(dst,(48,47,58),(x-29,y-23,61,15),border_radius=7)
    pygame.draw.line(dst,(55,42,39),(x-15,y-2),(x-4,y-4),3)
    pygame.draw.line(dst,(55,42,39),(x+8,y-4),(x+19,y-2),3)
    pygame.draw.circle(dst,(30,30,34),(x-9,y+5),3); pygame.draw.circle(dst,(30,30,34),(x+13,y+5),3)
    pygame.draw.ellipse(dst,(190,137,112),(x+1,y+8,10,12))
    pygame.draw.polygon(dst,(65,48,43),[(x-22,y+24),(x-10,y+32),(x+4,y+27),(x+19,y+32),(x+27,y+19),(x+23,y+42),(x+8,y+48),(x-10,y+43),(x-22,y+36)])
    pygame.draw.arc(dst,(245,218,196),(x-5,y+20,24,15),.2,2.8,2)
    pygame.draw.line(dst,(76,87,109),(x+15,y+43),(x+52,y+62),13)
    pygame.draw.line(dst,(76,87,109),(x+30,y+51),(x+58,y+57),11)
    basket=(239,169,66) if flash else (174,105,48)
    pygame.draw.ellipse(dst,(93,58,33),(x+34,y+48,82,34))
    pygame.draw.rect(dst,basket,(x+39,y+49,72,31),border_radius=8)
    for bx in range(x+49,x+105,13): pygame.draw.line(dst,(111,68,35),(bx,y+51),(bx,y+77),2)
    pygame.draw.ellipse(dst,(230,174,97),(x+36,y+73,78,13),3)

def draw_item(dst,item):
    x,y=int(item["x"]),int(item["y"]); kind=item["kind"]
    if kind=="syringe":
        surf=pygame.Surface((58,24),pygame.SRCALPHA)
        pygame.draw.rect(surf,(235,245,250),(10,5,34,13),border_radius=3)
        pygame.draw.rect(surf,(210,70,70),(12,7,10,9),border_radius=2)
        pygame.draw.rect(surf,(80,95,110),(44,8,7,7))
        pygame.draw.line(surf,(80,95,110),(51,11),(58,11),2)
        pygame.draw.line(surf,(80,95,110),(5,3),(5,20),2)
        pygame.draw.line(surf,(80,95,110),(5,11),(10,11),2)
        dst.blit(pygame.transform.rotate(surf,-25),(x-29,y-12))
    elif kind=="pill":
        pygame.draw.ellipse(dst,(90,65,55),(x-20,y-12,42,25))
        pygame.draw.ellipse(dst,(248,242,222),(x-18,y-10,38,21))
        pygame.draw.arc(dst,(220,75,85),(x-18,y-10,38,21),-math.pi/2,math.pi/2,11)
        pygame.draw.line(dst,(180,170,150),(x+1,y-9),(x+1,y+9),2)
    else:
        pts=[(x,y-22),(x+7,y-10),(x+19,y-14),(x+14,y-2),(x+25,y+4),(x+10,y+8),(x+7,y+21),(x,y+12),(x-8,y+21),(x-10,y+8),(x-25,y+4),(x-14,y-2),(x-19,y-14),(x-7,y-10)]
        pygame.draw.polygon(dst,(40,145,72),pts); pygame.draw.polygon(dst,(24,95,50),pts,2)
        pygame.draw.line(dst,(220,224,125),(x,y+13),(x,y-17),2)

def main():
    pygame.init(); pygame.display.set_caption("Паша Техник: лови!")
    screen=pygame.display.set_mode((W,H)); clock=pygame.time.Clock()
    font=pygame.font.SysFont("arial",29,bold=True); big=pygame.font.SysFont("arial",56,bold=True); small=pygame.font.SysFont("arial",21)
    px=W//2; objects=[]; score=0; lives=5; level=1; record=read_record()
    spawn=elapsed=flash=t=0.0; paused=over=False; running=True
    while running:
        dt=min(clock.tick(FPS)/1000,.04); t+=dt
        for e in pygame.event.get():
            if e.type==pygame.QUIT: running=False
            elif e.type==pygame.KEYDOWN:
                if e.key==pygame.K_ESCAPE: running=False
                elif e.key==pygame.K_SPACE and not over: paused=not paused
                elif e.key==pygame.K_RETURN and over:
                    px=W//2; objects=[]; score=0; lives=5; level=1; spawn=elapsed=flash=0.; paused=over=False
        keys=pygame.key.get_pressed()
        if not paused and not over:
            elapsed+=dt; level=1+score//12
            if keys[pygame.K_LEFT] or keys[pygame.K_a]: px-=440*dt
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]: px+=440*dt
            px=max(100,min(W-125,px)); spawn-=dt
            if spawn<=0:
                lane=random.choice([145,380,620,855])
                objects.append({"x":lane+random.randint(-40,40),"y":145,"vy":190+level*22+random.random()*45,"kind":random.choice(["syringe","pill","leaf"])})
                spawn=max(.34,1.-level*.065)
            catch=pygame.Rect(int(px+32),570,92,30)
            for obj in objects[:]:
                obj["y"]+=obj["vy"]*dt; hit=pygame.Rect(int(obj["x"]-20),int(obj["y"]-18),40,36)
                if catch.colliderect(hit): objects.remove(obj); score+=1; flash=.14
                elif obj["y"]>H-15:
                    objects.remove(obj); lives-=1
                    if lives<=0:
                        over=True
                        if score>record: record=score; write_record(record)
            flash=max(0.,flash-dt)
        background(screen,t)
        for obj in objects: draw_item(screen,obj)
        draw_pasha(screen,int(px),525,flash>0)
        pygame.draw.rect(screen,(29,47,64),(15,15,W-30,58),border_radius=15)
        pygame.draw.rect(screen,(110,150,170),(15,15,W-30,58),2,border_radius=15)
        text(screen,f"Счёт: {score}",font,(255,255,255),(125,44))
        text(screen,f"Жизни: {lives}",font,(255,255,255),(485,44))
        text(screen,f"Уровень: {level}",font,(255,218,65),(850,44))
        text(screen,f"Рекорд: {record}",small,(255,255,255),(W-82,91))
        if paused or over:
            shade=pygame.Surface((W,H),pygame.SRCALPHA); shade.fill((0,0,0,150)); screen.blit(shade,(0,0))
            if paused:
                text(screen,"ПАУЗА",big,(255,255,255),(W//2,H//2-25)); text(screen,"Пробел — продолжить",font,(255,255,255),(W//2,H//2+40))
            else:
                text(screen,"ИГРА ОКОНЧЕНА",big,(255,255,255),(W//2,H//2-70)); text(screen,f"Счёт: {score}   Рекорд: {record}",font,(255,218,65),(W//2,H//2))
                text(screen,"Enter — ещё раз   Esc — выход",small,(255,255,255),(W//2,H//2+55))
        pygame.display.flip()
    pygame.quit(); sys.exit()

if __name__=="__main__": main()
