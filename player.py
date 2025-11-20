import pygame
import math

class Player:
    player_left, player_right, player_still = [], [], []
    Rot, y = 0, 0
    velY, velX = 0, 0
    onGround, inWater = True, False
    direction, frame_num, animation_tick = 0, 0, 20
    rotAngle = 0
    chosen_tool, tool = 1, 1
    tool_angle, tool_animation_tick = 0, 201
    hit = False
    planetIndex = 0
    walkSpeed = 0.001
    jumpGrav = 0.5

    #universalPos = (0, -1)
    #universalPos = (10**7+300, 0)
    universalPos = (10**7+300, 0)

    #wood, stone, coal, bricks, iron, water, hydrogen
    #resources = [250, 250, 250, 250, 250, 1, 100]
    resources = [500, 250, 50, 50, 0, 0, 0]

    def __init__(s): pass

    def set_images(s):
        s.Width, s.Height = 60, 88
        player_sheet = pygame.image.load("resources/sheets/sheet.png")
        item_sheet = pygame.image.load("resources/sheets/items.png")

        s.player_left.append(load_image(player_sheet, 415, 464, 60, 88))
        s.player_left.append(load_image(player_sheet, 415, 577, 60, 88))
        s.player_left.append(load_image(player_sheet, 415, 688, 60, 88))
        for left in s.player_left:
            s.player_right.append(pygame.transform.flip(left, True, False))
        s.player_still.append(load_image(player_sheet, 418, 353, 60, 88))
        s.player_still.append(pygame.transform.flip(s.player_still[0], True, False))

        s.axe_images = []
        s.axe_images.append(load_image(item_sheet, 708, 8, 64, 56))
        s.axe_images.append(pygame.transform.flip(s.axe_images[0], True, False))

        s.pickaxe_images = []
        s.pickaxe_images.append(load_image(item_sheet, 1068, 4, 64, 64))
        s.pickaxe_images.append(pygame.transform.flip(s.pickaxe_images[0], True, False))

    def set_widthAsAngle(s, planet_radius):
        s.widthAsAngle = math.asin((s.Width/2) / planet_radius)

    def checkCollision(s, terrain_height, radius, hasOcean):
        if s.onGround:
            s.velY = 0
            s.onGround = True
            s.y = terrain_height
        else:
            if s.inWater:
                s.velY += 0.05
                if s.velY > 2: s.velY = 2
            else:
                s.velY += s.jumpGrav
                
            new_y = s.y - s.velY
            if new_y >= terrain_height: s.y = new_y
            else: s.y = terrain_height

        s.onGround = int(s.y)<=int(terrain_height)
        s.inWater = int(s.y)<=int(radius-s.Height//2)

        if not hasOcean: s.inWater = False

    def handleEvents(s, keys, mouse):
        space, a, d, one, two = keys[pygame.K_SPACE], keys[pygame.K_a], keys[pygame.K_d], keys[pygame.K_1], keys[pygame.K_2]
        left, right = mouse[0], mouse[2]

        if space:
            if s.onGround:
                s.velY = -10
                s.onGround = False
            if s.inWater:
                s.velY = -2
                s.onGround = False
        if a and not d:
            s.velX = s.walkSpeed/2 if s.inWater else s.walkSpeed
            if s.direction!=0: 
                s.tool_angle = 0
                s.tool_animation_tick = 20
            s.direction = 0
        elif d and not a:
            s.velX = -s.walkSpeed/2 if s.inWater else -s.walkSpeed
            if s.direction!=1: 
                s.tool_angle = 0
                s.tool_animation_tick = 20
            s.direction = 1
        else:
            s.velX = 0

        if left:
            if s.tool==0: 
                s.tool_angle = 80 if s.direction==0 else 20
            s.tool = s.chosen_tool
        elif right: 
            s.tool = -1
            s.hit = True
        else: s.tool = 0

        if one and s.tool != 1: 
            s.chosen_tool=1
            s.tool_angle = 0
            s.tool_animation_tick = 20
        elif two and s.tool != 2:
            s.chosen_tool=2
            s.tool_angle = 0
            s.tool_animation_tick = 20

        s.Rot = (s.Rot+s.velX)%(math.pi*2)

    def updateImage(s, begin, end, r):
        s.animation_tick += 1

        if not s.onGround: s.rotAngle = 0

        if s.animation_tick<15 and s.inWater: return
        if s.animation_tick<10: return
        s.animation_tick = 0
        s.image = pygame.surface.Surface((60, 88))
        s.image.set_colorkey((0, 0, 0))

        if s.velX == 0 or not s.onGround:
            s.image.blit(s.player_still[s.direction], (0, 0))
        else:
            s.frame_num = (s.frame_num+1)%3
            if s.direction == 0:
                s.image.blit(s.player_left[s.frame_num], (0, 0))
            else:
                s.image.blit(s.player_right[s.frame_num], (0, 0))

        if s.onGround: s.rotAngle = math.atan2(begin-end, r*2*s.widthAsAngle)

    def updateToolImage(s, x, y):
        s.tool_animation_tick += 1
        s.hit = False

        if s.tool_animation_tick>=10:
            s.tool_animation_tick = 0
            s.tool_image = pygame.surface.Surface((110, 120))
            s.tool_image.set_colorkey((0, 0, 0))

            s.hit = False
            if s.tool>0:
                imgs = s.axe_images if s.chosen_tool == 1 else s.pickaxe_images
                if s.direction == 0:
                    s.tool_angle = (s.tool_angle+20)%120
                    if s.tool_angle == 0: s.hit = True
                    rotated_image, rect = rotate(imgs[1], s.tool_angle-45, (80, 85), (-32, -29))
                    s.tool_image.blit(rotated_image, rect)
                else:
                    s.tool_angle = (s.tool_angle-20)%120
                    if s.tool_angle == 100: s.hit = True
                    rotated_image, rect = rotate(imgs[0], s.tool_angle-45, (30, 85), (32, -29))
                    s.tool_image.blit(rotated_image, rect)

        x = x-55 if s.direction==0 else x
        y  = y-35 if s.direction==0 else y-30
        return (x, y)

    def setRelPos(s, planets, rocket=False):
        if rocket:
            s.universalPos = (rocket.x, rocket.y)
            s.planetIndex = rocket.nearestPlanet

            if not rocket.inSpace:
                s.y = rocket.dist
                s.Rot = rocket.Rot

            s.inWater = False
            s.onGround = False

        else:
            x, y = s.universalPos
            dist = math.sqrt((x-planets[0].x)**2 + (y-planets[0].y)**2)
            i = 0
            for index, p in enumerate(planets):
                dist_new = math.sqrt((x-p.x)**2 + (y-p.y)**2)
                if dist_new<dist:
                    i = index
                    dist = dist_new

            p = planets[i]
            x = math.cos(s.Rot) * s.y + p.x
            y = -math.sin(s.Rot) * s.y + p.y

            s.planetIndex = i

            s.universalPos = (x, y)

        s.walkSpeed = 0.3/planets[s.planetIndex].RADIUS
        s.jumpGrav = planets[s.planetIndex].mass/(planets[s.planetIndex].RADIUS**2)

        s.Rot = s.Rot % (math.pi*2)

def load_image(sheet, x, y, w, h):
    temp = pygame.Surface((w, h))
    temp.blit(sheet.subsurface(x, y, w, h), (0, 0))
    temp.set_colorkey((0, 0, 0))
    return temp

def rotate(surface, angle, pivot, off):
    offset = pygame.math.Vector2(off)
    rotated_image = pygame.transform.rotate(surface, -angle)
    rotated_offset = offset.rotate(angle)
    rect = rotated_image.get_rect(center=pivot+rotated_offset)
    return rotated_image, rect