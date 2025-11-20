import pygame
import random
from uiManager import UIManager

def load_image(sheet, x, y, w, h):
    temp = pygame.Surface((w, h))
    temp.blit(sheet.subsurface(x, y, w, h), (0, 0))
    temp.set_colorkey((0, 0, 0))
    return temp

Feature_sheet = pygame.image.load("resources/sheets/feature_sheet.png")
CSImg = pygame.transform.scale_by(load_image(Feature_sheet, 9, 144, 49, 56), 1.5)
FImg = pygame.transform.scale_by(load_image(Feature_sheet, 15, 10, 38, 84), 1.5)
EImg = pygame.transform.scale_by(load_image(Feature_sheet, 88, 145, 49, 56), 1.5)
WSImg = pygame.transform.scale_by(load_image(Feature_sheet, 5, 233, 58, 55), 1.5)
RImg = pygame.transform.scale_by(load_image(Feature_sheet, 162, 11, 44, 94), 1.5)

class Feature:
    active = True
    growth = 3
    growth_tick = 0
    type = -1
    tool = 0
    rotAngle = 0
    
    def __init__(s, Rot, y, original_image):       
        s.original_image = original_image
        s.original_image.set_colorkey((0, 0, 0))
        s.Width, s.Height = s.original_image.get_size()

        s.image = s.original_image

        s.Rot = Rot
        s.y = y

    def hit(s):
        s.growth -= 1
        s.growth_tick = 0
        if s.growth < 1:
            s.active = False

        s.image = pygame.transform.scale_by(s.original_image, ((s.growth+1)/4))
        s.Width, s.Height = s.image.get_size()
        return s.type

    def tick(s):
        if s.growth >= 3: return
        s.growth_tick += 1

        if s.growth_tick < 300: return
        s.growth_tick = 0

        s.growth += 1
        s.image = pygame.transform.scale_by(s.original_image, ((s.growth+1)/4))
        s.Width, s.Height = s.image.get_size()
        s.active = True

    def tickUI(s): return

class Tree(Feature):
    def __init__(s, Rot, y, rotAngle=0):
        i = random.randint(1, 10)
        path = "resources/trees/tree" + str(i) + ".png"
        file = pygame.image.load(path)
        
        original_image = pygame.Surface(file.get_size())
        original_image.blit(file, (0, 0))
        super().__init__(Rot, y, original_image)

        s.type = 0
        s.tool = 1

class Rock(Feature):
    def __init__(s, Rot, y, rotAngle=0):
        i = random.randint(1, 3)
        path = "resources/rocks/rock" + str(i) + ".png"
        file = pygame.image.load(path)
        indent = 1 if i==3 else 0.3
        
        original_image = pygame.Surface(file.get_size())
        original_image.blit(file, (0, 0))
        super().__init__(Rot, y-indent, original_image)
        s.rotAngle = rotAngle

        s.type = 1
        s.tool = 2

class UIFeature(Feature):
    def __init__(s, Rot, y, img, type):
        super().__init__(Rot, y, img)
        s.type = type

        s.UI = UIManager(abs(type))

    def hit(s): return s.type

    def tick(s): return

    def tickUI(s):
        s.UI.tick()

    def drawUI(s, window, ticks):
        s.UI.draw(window, ticks)

    def manageEvent(s, e, resources):
        return s.UI.manageEvent(e, resources)

class craftingStation(UIFeature):
    def __init__(s, Rot, y):        
        super().__init__(Rot, y, CSImg, -1)

        s.tool = -1

class furnace(UIFeature):
    def __init__(s, Rot, y):       
        super().__init__(Rot, y, FImg, -2)

        s.tool = -1

class refinery(UIFeature):
    def __init__(s, Rot, y):
        super().__init__(Rot, y, RImg, -3)

        s.tool = -1

class electrolyser(UIFeature):
    def __init__(s, Rot, y):
        super().__init__(Rot, y, EImg, -4)

        s.tool = -1

class workshop(UIFeature):
    def __init__(s, Rot, y):
        super().__init__(Rot, y, WSImg, -5)

        s.tool = -1