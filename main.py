import sys
import pygame

pygame.init()
WIDTH, HEIGHT = pygame.display.Info().current_w, pygame.display.Info().current_h
window = pygame.display.set_mode((WIDTH, HEIGHT), flags=pygame.FULLSCREEN | pygame.DOUBLEBUF)

from math import *
from player import Player
from rocket import rocket, part, rocketUI
from planet import *

rockets = []
inRocket = -1
zoom = 20
map = False
pathMult = 1

temp = [part("capsule", canvas=(0, 0)),
        part("tank_large", canvas=(0, 4)),
        part("tank_small", canvas=(0, 10)),
        part("engine_1", canvas=(0, 12))]
#rockets.append(rocket(temp))

flyUI = rocketUI()

planets = []

def drawResources(font):
    global window, player

    pygame.draw.rect(window, (75, 75, 75), (WIDTH-220, 0, 220, 350))
    pygame.draw.rect(window, (60, 60, 60), (WIDTH-220, 0, 220, 350), width=5)

    resources = player.resources

    window.blit(planks_icon, (1400, 20))
    window.blit(stone_icon, (1400, 65))
    window.blit(coal_icon, (1400, 110))
    window.blit(brick_icon, (1400, 155))
    window.blit(iron_icon, (1400, 200))
    if resources[5]>0: window.blit(bucket_full, (1400, 245))
    else: window.blit(bucket_empty, (1400, 245))
    window.blit(hydrogen_icon, (1400, 290))

    text = font.render(str(resources[0]), True, (255, 255, 255))
    window.blit(text, (1460, 30))
    text = font.render(str(resources[1]), True, (255, 255, 255))
    window.blit(text, (1460, 75))
    text = font.render(str(resources[2]), True, (255, 255, 255))
    window.blit(text, (1460, 120))
    text = font.render(str(resources[3]), True, (255, 255, 255))
    window.blit(text, (1460, 165))
    text = font.render(str(resources[4]), True, (255, 255, 255))
    window.blit(text, (1460, 210))
    text = font.render(str(resources[5]), True, (255, 255, 255))
    window.blit(text, (1460, 255))
    text = font.render(str(resources[6]), True, (255, 255, 255))
    window.blit(text, (1460, 300))

def drawUI(font):
    global window, player, inRocket, rockets, planets, flyUI
    
    pygame.draw.rect(window, (75, 75, 75), (0, 0, 250, 245))
    pygame.draw.rect(window, (60, 60, 60), (0, 0, 250, 245), width=5)

    drawResources(font)

    if inRocket>-1:
        text = font.render("rotation: "+str(round(degrees(rockets[inRocket].rotAngle))), True, (255, 255, 255))
        window.blit(text, (10, 65))
        text = font.render("velocity: "+str(round(rockets[inRocket].vel)), True, (255, 255, 255))
        window.blit(text, (10, 110))
        text = font.render("x: "+str(round(rockets[inRocket].x)), True, (255, 255, 255))
        window.blit(text, (10, 155))
        text = font.render("y: "+str(round(rockets[inRocket].y)), True, (255, 255, 255))
        window.blit(text, (10, 200))

        text = font.render(str(round(rockets[inRocket].fuelPercentage*100)) + " %", True, (255, 255, 255))
        window.blit(text, (1365, 675))

        text = font.render(rockets[inRocket].getSelectedText(), True, (255, 255, 255))
        window.blit(text, (1300, 600))

        flyUI.draw(window, pygame.time.get_ticks() / 1000.0)
    else:
        text = font.render(("Planet: " + str(planets[player.planetIndex].name)), True, (255, 255, 255))
        window.blit(text, (10, 65))
        text = font.render(("x: " + str(round(degrees(player.Rot)))), True, (255, 255, 255))
        window.blit(text, (10, 110))
        text = font.render(("y: " + str(round(player.y))), True, (255, 255, 255))
        window.blit(text, (10, 155))
        
def drawPlanets(font):
    global window, player, zoom, planets, pathMult

    pX, pY = player.universalPos

    for p in planets:
        if abs(p.x-pX)/zoom <= WIDTH//2+p.skyRadius and abs(p.y-pY)/zoom <= HEIGHT//2+p.skyRadius:
            p.universalDraw(window, pX, pY, zoom, font)

def drawRockets():
    global window, player, rockets, WIDTH, HEIGHT
    pX, pY = player.universalPos

    for r in rockets:
        if abs(r.x-pX)/20 <= WIDTH//2+r.centre[0] and abs(r.y-pY)/20 <= HEIGHT//2+r.centre[1]:
            r.draw(window, player, WIDTH, HEIGHT)

def drawRocketIcons():
    global window, player, rockets, WIDTH, HEIGHT, zoom, planets, pathMult, inRocket
    pX, pY = player.universalPos
    for i, r in enumerate(rockets):
        r.drawIcon(window, pX, pY, WIDTH, HEIGHT, zoom, planets, pathMult, i==inRocket)

def tick(font):
    global window

    #update planets in space
    for p in planets: p.forces(planets)
    for p in planets: p.move()

    #update rockets
    for r in rockets:
        r.gravity(planets)
        r.move()
        r.checkTerrainCollision(planets)

    for r in rockets:
        r.tick()

    #set player position in space
    if inRocket>-1:
        player.setRelPos(planets, rockets[inRocket])
    else: 
        player.setRelPos(planets)
    
    #update current planet
    if (inRocket>-1 and not rockets[inRocket].inSpace) or inRocket<0:
        planets[player.planetIndex].tick(player, window, map, inRocket>-1)

    #draw
    if map:
        window.blit(space_background, (0, 0))
        drawPlanets(font)
        drawRocketIcons()

        pygame.draw.circle(window, (255, 0, 0), (WIDTH//2, HEIGHT//2), 3)
    else:
        if (inRocket>-1 and rockets[inRocket].inSpace):
            window.blit(space_background, (0, 0))

        drawRockets()

    drawUI(font)

def handleEvent(e):
    global rockets, player, inRocket, map, zoom, pathMult

    if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
        pygame.quit()
        sys.exit()

    if inRocket>-1: flyUI.manageEvent(e, rockets[inRocket])
    else:
        if e.type == pygame.MOUSEBUTTONDOWN:
            for i, r in enumerate(rockets):
                x, y = planets[player.planetIndex].x + cos(-player.Rot)*player.y, planets[player.planetIndex].y + sin(-player.Rot)*player.y
                dist = sqrt((r.x-x)**2 + (r.y-y)**2)
                if dist <= 100:
                    inRocket = i
        if inRocket<0:
            product = planets[player.planetIndex].handleEvents(e, player)
            if product:
                rockets.append(product)
                inRocket = len(rockets)-1

    if e.type == pygame.MOUSEWHEEL and map:
        if pygame.key.get_pressed()[pygame.K_LSHIFT]:
            pathMult -= e.y
            pathMult = max(min(pathMult, 250), 20)
        else:
            zoom -= e.y*zoom/20
            zoom = max(min(zoom, 60000), 20)

    if e.type == pygame.KEYDOWN and e.key == pygame.K_m:
        map = not map

    if e.type == pygame.KEYDOWN and e.key == pygame.K_n:
        if inRocket > -1:
            if not rockets[inRocket].inSpace:
                inRocket = -1

    if e.type == pygame.KEYDOWN:
        if e.key == pygame.K_LEFTBRACKET:
            pathMult /= 1.5
            if pathMult < 0.5: pathMult = 0
        if e.key == pygame.K_RIGHTBRACKET:
            pathMult *= 1.5
            if pathMult < 0.5: pathMult = 0.5

def main():
    global rockets, player, inRocket, map, zoom, pathMult, window

    player = Player()
    initImages()
    planets.append(Sol())
    planets.append(Earth(player))
    planets.append(Moon())

    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 48)

    pygame.mouse.set_visible(False)

    while True:
        for e in pygame.event.get():
            handleEvent(e)
                
        if inRocket>-1: flyUI.manageMotion(rockets[inRocket])

        tick(font)

        if inRocket>-1: pygame.mouse.set_visible(True)
    
        fps = int(clock.get_fps())
        text = font.render(f"FPS: {fps}", True, (255, 255, 255))
        window.blit(text, (10, 20))

        clock.tick(60)

        pygame.display.flip()

@staticmethod
def initImages():
    global stone_icon, planks_icon, coal_icon, brick_icon, iron_icon
    global bucket_empty, bucket_full, hydrogen_icon, space_background

    stone_icon = load_image("resources/icons/stone_icon.png")
    planks_icon = load_image("resources/icons/planks_icon.png")
    coal_icon = load_image("resources/icons/coal.png")
    brick_icon = load_image("resources/icons/brick.png")
    iron_icon = load_image("resources/icons/iron.png")
    bucket_empty = load_image("resources/icons/bucket_empty.png")
    bucket_full = load_image("resources/icons/bucket_full.png")
    hydrogen_icon = load_image("resources/icons/hydrogen.png")
    space_background = load_image("resources/space_background.png", False)

    player.set_images()

@staticmethod
def load_image(path, transparent=True):
    file = pygame.image.load(path)
    temp = pygame.Surface(file.get_size())
    temp.blit(file, (0, 0))
    if transparent: temp.set_colorkey((0, 0, 0))
    return temp

if __name__ == "__main__" : main()

