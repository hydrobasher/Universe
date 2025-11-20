import pygame
from math import *
import pygame_gui

G = 300

def load_image(sheet, x, y, w, h):
    x, y = x*15, y*15
    w, h = w*15, h*15
    temp = pygame.Surface((w, h))
    temp.blit(sheet.subsurface(x, y, w, h), (0, 0))
    temp.set_colorkey((0, 0, 0))
    return temp

parts = pygame.image.load("resources/sheets/part_sheet.png")
images = {"capsule": load_image(parts, 0, 0, 4, 4), 
          "tank_small": load_image(parts, 5, 0, 4, 2), 
          "tank_medium": load_image(parts, 5, 3, 4, 4), 
          "tank_large": load_image(parts, 5, 8, 4, 6), 
          "tank_narrow": load_image(parts, 5, 15, 3, 6),
          "engine_1": load_image(parts, 0, 5, 4, 6), 
          "engine_2": load_image(parts, 0, 12, 4, 4), 
          "engine_3": load_image(parts, 0, 17, 2, 3),
          "stage_separator": load_image(parts, 10, 0, 4, 1),
          "module": load_image(parts, 10, 2, 4, 2),
          "side_separator": load_image(parts, 10, 5, 1, 4),
          "solar_sail_closed": load_image(parts, 12, 5, 1, 5),
          "parachute": load_image(parts, 10, 11, 2, 1),
          "port": load_image(parts, 10, 13, 2, 1),
          "thrusters": load_image(parts, 10, 15, 1, 2),
          "leg_up": load_image(parts, 15, 0, 2, 6),
          "leg_down": load_image(parts, 14, 7, 6, 8)}

#0=wood, 1=stone, 2=coal, 3=bricks, 4=iron, 5=water, 6=hydrogen
costs = {"capsule": [(3, 15), (4, 5)], 
          "tank_small": [(4, 3), (6, 5)],
          "tank_medium": [(4, 4), (6, 10)],
          "tank_large": [(4, 5), (6, 15)], 
          "tank_narrow": [(4, 4), (6, 10)],
          "engine_1": [(4, 15)],
          "engine_2": [(4, 10)],
          "engine_3": [(4, 5)],
          "stage_separator": [(4, 2)],
          "module": [(4, 3)],
          "side_separator": [(4, 1)],
          "solar_sail_closed": [(4, 5)],
          "parachute": [(4, 1)],
          "port": [(4, 2)],
          "thrusters": [(4, 3)],
          "leg": [(4, 3)]}

masses = {"capsule": 50, 
          "tank_small": 20,
          "tank_medium": 40,
          "tank_large": 60, 
          "tank_narrow": 40,
          "engine_1": 50,
          "engine_2": 35,
          "engine_3": 20,
          "stage_separator": 5,
          "module": 50,
          "side_separator": 5,
          "solar_sail_closed": 10,
          "parachute": 5,
          "port": 5,
          "thrusters": 10,
          "leg": 10}

thrust = {"engine_1": 50, 
          "engine_2": 10000000,
          "engine_3": 10000000}

fuelUsage = {"engine_1": 0.5, 
          "engine_2": 0.4,
          "engine_3": 0.25}

fuelCapacity = {"tank_small": 1000100,
                "tank_medium": 1000200,
                "tank_large": 1000300,
                "tank_narrow": 1000200}

class part:
    def __init__(s, name, x=0, y=0, canvas=False, center=False):
        s.name = name
        if s.name=="leg": s.image = images["leg_up"]
        else: s.image = images[name]

        if s.name.startswith("tank"): s.fuel = fuelCapacity[s.name]

        if canvas:
            s.width, s.height = s.image.get_width()//15, s.image.get_height()//15
            if center:
                s.canvas = (canvas[0]-s.width//2, canvas[1]-s.height//2)
            else:
                s.canvas = canvas

            # canvas index*cell size + GUI offset + canvas offset 
            s.x = s.canvas[0]*15 + 400 + 250
            s.y = s.canvas[1]*15 + 50 + 25
        else:
            s.width, s.height = s.image.get_width(), s.image.get_height()
            s.x = x
            s.y = y

        s.cost = costs[name]

        s.orientation = 1
        s.open = False

    def setCanvas(s, canvas):
        s.canvas = canvas
        s.x = canvas[0]*15 + 400 + 250
        s.y = canvas[1]*15 + 50 + 25

    def flip(s, orientation):
        if s.orientation != orientation:
            s.orientation = orientation
            s.image = pygame.transform.flip(s.image, True, False)

    def openClose(s):
        s.open = not s.open
        if s.name == "leg":
            s.image = images["leg_up"] if not s.open else images["leg_down"]

class rocket:
    def __init__(s, parts):
        s.getsFuelFrom = {}

        s.mass = 0
        for i, p in enumerate(parts):
            s.mass += masses[p.name]

            if p.name.startswith("engine") or p.name.startswith("tank"):
                above = s.search(parts, p.canvas[0], p.canvas[1]-1, p.width, 1)
                if above >= 0 and parts[above].name.startswith("tank"):
                    s.getsFuelFrom[i] = above

        s.parts = []
        for p in parts:
            x, y = p.canvas[0]*15, p.canvas[1]*15
            s.parts.append(part(p.name, x, y))

        s.x, s.y = 10**7+300, 0

        s.rotAngle = 0
        s.inSpace = True
        s.enginesOn = False
        s.fuelPercentage = 0.0

        s.Rot = 0

        s.selected = 1
        
        s.dir = 0
        s.vel = 0

        minX, maxX, minY, maxY = 1000, -1000, 1000, -1000
        for p in s.parts:
            if p.x<minX: minX = p.x
            if p.y<minY: minY = p.y
            if p.x+p.width>maxX: maxX = p.x+p.width
            if p.y+p.height>maxY: maxY = p.y+p.height

        for p in s.parts:
            p.x -= minX
            p.y -= minY

        s.centre = ((maxX-minX)/2, (maxY-minY)/2)

    def search(s, parts, x, y, w, h):
        for i in range(y, y+h):
            for j in range(x, x+w):
                for k, p in enumerate(parts):
                    (pX, pY), pW, pH = p.canvas, p.width, p.height
                    if pY<=i and i<pY+pH and pX<=j and j<pX+pW:
                        return k
                    
        return -1

    def setPos(s, x, y):
        s.x, s.y = x, y

    def draw(s, window, player, w, h):
        img = pygame.Surface((s.centre[0]*2, s.centre[1]*2))
        img.set_colorkey((0, 0, 0))

        for i, p in enumerate(s.parts):
            img.blit(p.image, (p.x, p.y))
            if i==s.selected:
                pygame.draw.rect(img, (255, 0, 0), (p.x, p.y, p.width, p.height), 2)

        if s.inSpace:
            pX, pY = player.universalPos
            x = s.x - pX - s.centre[0] + w//2
            y = s.y - pY - s.centre[1] + h//2
            rotateBy = s.rotAngle
        else:
            angle = player.Rot-s.Rot
            x = sin(angle)*s.dist - s.centre[0] + w//2
            y = -cos(angle)*s.dist + player.y - s.centre[1] + h//2
            rotateBy = s.Rot+s.rotAngle

        img, rect = rotate(img, degrees(rotateBy), s.centre, (0, 0))
        window.blit(img, (rect[0]+x, rect[1]+y))

    def drawIcon(s, window, pX, pY, w, h, zoom, planets, pathMult, inRocket):
        if inRocket:
            orbit = s.getOrbit(planets, pathMult)
            orbit_pol = [(w//2, h//2)] + [((o[0]-pX)/zoom+w//2, (o[1]-pY)/zoom+h//2) for o in orbit]
            pygame.draw.lines(window, (255, 0, 0), False, orbit_pol, 3)
        
        x, y = s.x-pX, s.y-pY
        x, y = x/zoom+w//2, y/zoom+h//2
        angle = round(degrees(s.rotAngle))

        pol = []
        pol.append((x+cos(radians(angle))*15, y+sin(radians(angle))*15))
        pol.append((x+cos(radians(angle+150))*30, y+sin(radians(angle+150))*30))
        pol.append((x+cos(radians(angle+180))*15, y+sin(radians(angle+180))*15))
        pol.append((x+cos(radians(angle+210))*30, y+sin(radians(angle+210))*30))

        pygame.draw.polygon(window, (255, 255, 255), pol)

    def tick(s):
        velx = cos(s.dir)*s.vel
        vely = sin(s.dir)*s.vel

        engineForce = 0
        engineDir = 0

        if s.enginesOn:
            for i, p in enumerate(s.parts):
                try:
                    tank = s.parts[s.getsFuelFrom[i]]
                    if tank.fuel>0 and p.fuel<fuelCapacity[p.name]:
                        fueladded = min(fuelCapacity[p.name]- p.fuel, tank.fuel)
                        tank.fuel -= fueladded
                        p.fuel += fueladded
                except Exception: pass 

                try:
                    if p.open:
                        tank = s.parts[s.getsFuelFrom[i]]
                        if tank.fuel>=fuelUsage[p.name] * s.fuelPercentage:
                            tank.fuel -= fuelUsage[p.name] * s.fuelPercentage
                            engineForce += thrust[p.name] * s.fuelPercentage
                            engineDir = s.rotAngle
                        else:
                            tank.fuel = 0
                except Exception: pass

        if engineForce>0:
            velx += cos(engineDir)*engineForce/s.mass
            vely += sin(engineDir)*engineForce/s.mass

        s.vel = sqrt(velx**2 + vely**2)
        s.dir = atan2(vely, velx)

    def checkTerrainCollision(s, planets):
        s.dist = sqrt((s.x-planets[0].x)**2 + (s.y-planets[0].y)**2)
        i = 0
        for index, p in enumerate(planets):
            dist_new = sqrt((s.x-p.x)**2 + (s.y-p.y)**2)
            if dist_new<s.dist:
                i = index
                s.dist = dist_new

        p = planets[i]
        if s.dist<=p.skyRadius*p.ZOOM:
            s.inSpace = False

            dx, dy = s.x-p.x, s.y-p.y
            relAngle = atan2(dy, dx)
            height = p.getTerrainHeight(-relAngle)
            if s.dist<=height:
                s.x = cos(relAngle)*height + p.x
                s.y = sin(relAngle)*height + p.y

                s.dir = p.dir
                s.vel = p.vel

                s.dist = height

            s.Rot = -relAngle

        else: s.inSpace = True

        s.nearestPlanet = i

    def gravity(s, planets):
        velx = cos(s.dir)*s.vel
        vely = sin(s.dir)*s.vel

        for p in planets:
            dist = sqrt((s.x - p.x)**2 + (s.y - p.y)**2)
            grav_strength = (G * p.mass)/(dist**2)
            grav_dir = atan2(-(s.y-p.y), -(s.x-p.x))

            velx += cos(grav_dir)*grav_strength
            vely += sin(grav_dir)*grav_strength

        s.vel = sqrt(velx**2 + vely**2)
        s.dir = atan2(vely, velx)

    def getOrbit(s, planets, pathMult):
        tempG = G* (pathMult**2)

        orbit = []
        followX, followY, followVel, followDir = s.x, s.y, s.vel*pathMult, s.dir

        for p in planets:
            p.setTemp(pathMult)

        for i in range(100):
            for p in planets:
                p.tempForces(planets, tempG)

            for p in planets:
                p.tempMove()

            velx = cos(followDir)*followVel
            vely = sin(followDir)*followVel

            for p in planets:
                grav_strength = (tempG * p.mass)/((followX - p.x)**2 + (followY - p.y)**2)
                grav_dir = atan2(-(followY-p.y), -(followX-p.x))

                velx += cos(grav_dir)*grav_strength
                vely += sin(grav_dir)*grav_strength

            followVel = sqrt(velx**2 + vely**2)
            followDir = atan2(vely, velx)

            followY += sin(followDir)*followVel
            followX += cos(followDir)*followVel

            orbit.append((followX, followY))

        return orbit

    def move(s):
        s.y += sin(s.dir)*s.vel
        s.x += cos(s.dir)*s.vel

    def enginesOnOff(s):
        s.enginesOn = not s.enginesOn
        return s.enginesOn

    def setFuelPerc(s, percentage):
        s.fuelPercentage = percentage/100

    def changeSelected(s, inc):
        s.selected = (s.selected+inc) % len(s.parts)

    def getSelectedText(s):
        p = s.parts[s.selected]
        txt = p.name

        if p.name.startswith("engine"):
            if p.open: txt += ": ON"
            else: txt += ": OFF"
        elif p.name.startswith("tank"):
            txt += ": " + str(round(p.fuel))

        return txt

class rocketUI:
    def __init__(s):
        s.w, s.h = 1600, 900

        s.ui = pygame_gui.UIManager((s.w, s.h))

        s.btnEngine = s.btn("ENGINES OFF", 1400, 800, 150, 40)
        s.fuelSlider = s.slider(1400, 725, 300, 30)

    def btn(s, txt, x, y, w, h):
        rect = pygame.Rect(x-w//2, y-h//2, w, h)
        btn = pygame_gui.elements.UIButton(rect, txt, manager=s.ui)
        return btn
    
    def slider(s, x, y, w, h):
        rect = pygame.Rect(x-w//2, y-h//2, w, h)
        slider = pygame_gui.elements.UIHorizontalSlider(rect, 0, (0, 100), manager=s.ui, click_increment=1)
        return slider
    
    def manageEvent(s, e, r):
        s.ui.process_events(e)

        if e.type == pygame_gui.UI_BUTTON_PRESSED:
            if e.ui_element == s.btnEngine:
                temp = r.enginesOnOff()
                txt = "ENGINES ON" if temp else "ENGINES OFF"
                s.btnEngine.set_text(txt)

        if e.type == pygame_gui.UI_HORIZONTAL_SLIDER_MOVED:
            if e.ui_element == s.fuelSlider:
                r.setFuelPerc(s.fuelSlider.get_current_value())

        if e.type == pygame.KEYDOWN:
            if e.key==pygame.K_UP:
                r.changeSelected(1)
            elif e.key==pygame.K_DOWN:
                r.changeSelected(-1)
            elif e.key==pygame.K_RETURN:
                r.parts[r.selected].openClose()

    def manageMotion(s, r):
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]: r.rotAngle -= pi/50
        if keys[pygame.K_RIGHT]: r.rotAngle += pi/50
        r.rotAngle = r.rotAngle%(pi*2)

    def draw(s, window, ticks):
        s.ui.update(ticks)
        s.ui.draw_ui(window)

def rotate(surface, angle, pivot, off):
    offset = pygame.math.Vector2(off)
    rotated_image = pygame.transform.rotate(surface, -angle)
    rotated_offset = offset.rotate(angle)
    rect = rotated_image.get_rect(center=pivot+rotated_offset)
    return rotated_image, rect