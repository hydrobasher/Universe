from opensimplex import OpenSimplex
import numpy as np
import pygame
from math import *
from Features import *
import random
from rocket import rocket

G = 300

class Planet:
    def __init__(s, player):
        s.WIDTH, s.HEIGHT = pygame.display.get_window_size()

        s.UIs = []
        s.currentUI = -1

        s.features = []
        s.holding = False
        s.hasOcean = False
        s.isMoon = False

        s.relAngle = 6/s.RADIUS

        s.Index = lambda r: round(-r/(pi*2)*s.size)%s.size
        
        s.image = pygame.Surface((s.skyRadius*2, s.skyRadius*2), pygame.SRCALPHA)
        s.image.blit(pygame.image.load("resources/"+str(s.name)+".png"), (0, 0))
        s.image.set_colorkey((0, 0, 0))

        if player: player.set_widthAsAngle(s.RADIUS*s.ZOOM)

    def generate(s, seed, scale, octaves, persistence, lacunarity, mult, getHeights=False):
        s.planet = []
        s.terrain_Heights = np.zeros(s.size)
        noise_generator = OpenSimplex(seed=seed)

        s.terrain_Heights = np.zeros(s.size)
        s.chunks = []

        #Use noise to generate terrain_Heights
        for octave in range(octaves):
            frequency = lacunarity ** octave
            amplitude = persistence ** octave
            for i in range(s.size):
                dir = i*(pi*2)/s.size
                x = cos(dir)*s.RADIUS
                y = sin(dir)*s.RADIUS
                s.terrain_Heights[i] += noise_generator.noise2(x/scale*frequency, y/scale*frequency) *amplitude

        #Convert terrain_Heights to a circle(planet)
        for i, t in enumerate(s.terrain_Heights):
            dir = i*(pi*2)/s.size
            x = cos(dir)*(t*mult+s.RADIUS)
            y = sin(dir)*(t*mult+s.RADIUS)

            s.terrain_Heights[i] *= mult
            s.terrain_Heights[i] += s.RADIUS

            s.planet.append((x, y))

        if getHeights:
            msg = "generating " + str(s.name) + "..."
            print(msg)
            imgValues = np.zeros(s.RADIUS**2 * 4)
            for octave in range(octaves):
                frequency = lacunarity ** octave
                amplitude = persistence ** octave
                for x in range(s.RADIUS*2):
                    percent = round(x/(s.RADIUS*2) * 10000)/100
                    if percent % 1 == 0:
                        msg = "octave " + str(octave) + ": " + str(round(percent)+1) + "%"
                        print(msg)

                    for y in range(s.RADIUS*2):
                        imgValues[x*s.RADIUS*2 + y] += noise_generator.noise2((x-s.RADIUS)/scale*frequency,\
                                                                            (y-s.RADIUS)/scale*frequency) *amplitude

            return imgValues
        
        #Divide planet into chunks
        c_bot = min(s.terrain_Heights) - s.HEIGHT//2/s.ZOOM
        for i in range(s.num_chunks):
            index = i*int(s.size/s.num_chunks)
            temp = []

            dir = (index-1)*(pi*2)/s.size
            temp.append((cos(dir)*c_bot, sin(dir)*c_bot))

            temp.append(s.planet[index-1])

            for i in range(int(s.size/s.num_chunks)):
                temp.append(s.planet[index+i])

            dir = (index+int(s.size/s.num_chunks))*(pi*2)/s.size
            temp.append((cos(dir)*c_bot, sin(dir)*c_bot))

            s.chunks.append(temp)

    def generateFeatures(s, min, max, list):
        next_rot = min + random.random()*(max-min)
        while next_rot<pi*2:
            if next_rot >= pi*2-min: break 

            next_index = -round(next_rot/(pi*2)*s.size) % s.size

            next_y = s.terrain_Heights[next_index] - 0.2

            if next_y>s.RADIUS or not s.hasOcean:
                rand = random.random()
                type = False
                for l in list:
                    if l[1]>=rand:
                        type = l[0]
                        break
                
                widthAngle = asin(100/(s.RADIUS*s.ZOOM))
                begin, end = s.Index(next_rot+widthAngle), s.Index(next_rot-widthAngle)
                diff = s.terrain_Heights[end]*s.ZOOM-s.terrain_Heights[begin]*s.ZOOM
                tangent = atan2(diff, s.RADIUS*s.ZOOM*widthAngle*2)
                
                s.features.append(type(next_rot, next_y, tangent))

            next_rot = next_rot + min + random.random()*(max-min)

    def addFeature(s, rot, img):
        rot = rot%(pi*2)
        index = -round(rot/(pi*2)*s.size) % s.size
        y = s.terrain_Heights[index] - 0.2

        for f in s.features:
            if abs(f.Rot-rot)<s.relAngle: return False

        if img == CSImg:
            s.features.append(craftingStation(rot, y))
        elif img == FImg:
            s.features.append(furnace(rot, y))
        elif img == RImg:
            s.features.append(refinery(rot, y))
        elif img == EImg:
            s.features.append(electrolyser(rot, y))
        elif img == WSImg:
            s.features.append(workshop(rot, y))
        else: return False

        return True

    def tickEntities(s):
        for f in s.features:
            f.tick()

    def checkCollision(s, player):
        i = s.Index(player.Rot)
        player.checkCollision(s.terrain_Heights[i]*s.ZOOM, s.RADIUS*s.ZOOM, s.hasOcean)
        a = s.relAngle * 750
        
        d = player.direction
        if player.hit:
            end, step = (player.Rot*1000+a, 1) if d==0 else (player.Rot*1000-a, -1)
            for i in range(round(player.Rot*1000), round(end), step):
                angle = i/1000
                for i, f in enumerate(s.features):
                    if f.active and player.tool==f.tool:
                        if d==0: close = (f.Rot>=player.Rot and f.Rot<=angle) or (angle>=pi*2 and f.Rot<=angle%(pi*2))
                        else: close = (f.Rot<=player.Rot and f.Rot>=angle) or (angle<=0 and f.Rot>=angle+(pi*2))
                        if close:
                            type = f.hit()
                            if type>=0: player.resources[type] = player.resources[type] + 1
                            else: s.currentUI = i
                            return
    
    def getTerrainHeight(s, angle):
        return s.terrain_Heights[s.Index(angle)]*s.ZOOM

    def drawTerrain(s, window, player):
        #Sky
        window.fill(s.colors[0])

        #Ocean
        if s.hasOcean:
            temp = [(t[0]*s.ZOOM+s.WIDTH//2, t[1]*s.ZOOM+s.HEIGHT//2+player.y) for t in s.ocean_polygon]
            pygame.draw.polygon(window, s.colors[2], temp)
        
        angle = -player.Rot
        rotation_matrix = np.array([
            [cos(angle+pi/2), -sin(angle+pi/2)],
            [sin(angle+pi/2), cos(angle+pi/2)]])
        
        #Chunks
        min, max = (int(angle/(2*pi) * s.num_chunks)-2)%s.num_chunks, (int(angle/(2*pi) * s.num_chunks)+1)%s.num_chunks
        i = min
        while True:
            if i == max: break
            chunk = np.dot(s.chunks[i], rotation_matrix)
            chunk = [(t[0]*s.ZOOM+s.WIDTH//2, t[1]*s.ZOOM+s.HEIGHT//2+player.y) for t in chunk]

            pygame.draw.polygon(window, s.colors[1], chunk)

            i = (i+1)%s.num_chunks

    def drawEntities(s, window, player, inRocket):
        a = s.relAngle * 15
        for f in s.features:
            angle = player.Rot-f.Rot
            if not(abs(angle)>a and abs(angle)<(pi*2 - a)):
                x = sin(angle)*f.y*s.ZOOM + s.WIDTH//2
                y = -cos(angle)*f.y*s.ZOOM + player.y + s.HEIGHT//2
                window.blit(pygame.transform.rotate(f.image, degrees(f.rotAngle)), (x-f.Width/2, y-f.Height))
        
        if not inRocket:
            #Player
            begin, end = s.Index(player.Rot-player.widthAsAngle), s.Index(player.Rot+player.widthAsAngle)
            player.updateImage(s.terrain_Heights[begin]*s.ZOOM, s.terrain_Heights[end]*s.ZOOM, s.RADIUS*s.ZOOM)
            x, y = s.WIDTH//2-player.Width/2, s.HEIGHT//2-player.Height
            window.blit(pygame.transform.rotate(player.image, degrees(player.rotAngle)), (x, y))
            #Tool
            (x, y) = player.updateToolImage(x, y)
            window.blit(pygame.transform.rotate(player.tool_image, degrees(player.rotAngle)), (x, y))

            #Holding
            if s.holding:
                x, y = pygame.mouse.get_pos()
                w, h = s.holding.get_size()
                window.blit(s.holding, (x-w//2, y-h//2))

    def drawUI(s, window):
        for f in s.features:
            f.tickUI()

        if s.currentUI>-1: s.features[s.currentUI].drawUI(window, pygame.time.get_ticks() / 1000.0)

    def handleEvents(s, e, player):
        r = False
        if s.currentUI>-1:
            player.resources, product, exit = s.features[s.currentUI].manageEvent(e, player.resources)
            if isinstance(product, int) and product<0: 
                if product==-2: s.holding = FImg
                elif product==-3: s.holding = RImg
                elif product==-4: s.holding = EImg
                elif product==-5: s.holding = WSImg
            elif isinstance(product, rocket):
                product.setPos(s.x + cos(-player.Rot)*player.y, s.y + sin(-player.Rot)*player.y)
                product.vel = s.vel
                product.dir = s.dir

                r = product

            if exit or product<0: s.currentUI = -1

        if s.holding and e.type==pygame.MOUSEBUTTONDOWN:
            x, y = pygame.mouse.get_pos()
            x, y = x-s.WIDTH//2, y-s.HEIGHT//2+player.y
            rot = atan2(y, x) - pi/2 + player.Rot

            if s.addFeature(rot, s.holding): s.holding = False

        return r

    def tick(s, player, window, map, inRocket):
        if s.currentUI<0:
            mouse = pygame.mouse.get_pressed() if not s.holding else [0, 0, 0]
            if not inRocket: player.handleEvents(pygame.key.get_pressed(), mouse)

            s.tickEntities()
            if not inRocket: s.checkCollision(player)
            if not map: s.drawTerrain(window, player)
            if not map: s.drawEntities(window, player, inRocket)

        if not map: s.drawUI(window)

    def img(s, heights, groundLevel=0):
        print("building " + str(s.name) + " image")
        r = s.skyRadius
        image = pygame.Surface((r*2, r*2), pygame.SRCALPHA)

        if s.colors[0] != (0, 0, 0):
            sky = s.colors[0]
            for i in range(s.RADIUS, s.skyRadius, 1):
                a = 230/(s.skyRadius-s.RADIUS) * (s.skyRadius - i) + 25
                pygame.draw.circle(image, (sky[0], sky[1], sky[2], a), (r, r), i, 2)

            pygame.draw.circle(image, s.colors[0], (r, r), s.RADIUS)

        pygame.draw.circle(image, s.colors[2], (r, r), s.RADIUS)
        
        pol = [(p[0]+r, p[1]+r) for p in s.planet]
        pygame.draw.polygon(image, s.colors[1], pol)

        for x in range(0, s.RADIUS*2):
            for y in range(0, s.RADIUS*2):
                if heights[x*s.RADIUS*2 + y] >= groundLevel:
                    if round(sqrt((x-s.RADIUS)**2 + (y-s.RADIUS)**2)) < s.RADIUS:
                        pos = (x-s.RADIUS+r, y-s.RADIUS+r)
                        pygame.draw.line(image, s.colors[2], pos, pos)

        path = "resources/" + str(s.name) + ".png"
        pygame.image.save(image, path)
        print("done generating " + str(s.name))

    def universalDraw(s, window, pX, pY, zoom, font):
        img = pygame.transform.scale_by(s.image, s.ZOOM/zoom)
        x, y = (s.x-pX)/(zoom)+s.WIDTH//2, (s.y-pY)/(zoom)+s.HEIGHT//2
        r = s.skyRadius*s.ZOOM/zoom
        window.blit(img, (x-r, y-r))

        if not (s.isMoon and zoom>=1000):
            text = font.render(str(s.name), True, (255, 255, 255))
            window.blit(text, (x-text.get_height(), y+r))
            pygame.draw.circle(window, s.colors[1], (x, y), 5)

    def forces(s, planets):
        velx = cos(s.dir)*s.vel
        vely = sin(s.dir)*s.vel

        for p in planets:
            if p != s:
                grav_strength = (G * p.mass)/((s.x - p.x)**2 + (s.y - p.y)**2)
                grav_dir = atan2(-(s.y-p.y), -(s.x-p.x))

                velx += cos(grav_dir)*grav_strength
                vely += sin(grav_dir)*grav_strength

        s.vel = sqrt(velx**2 + vely**2)
        s.dir = atan2(vely, velx)

    def move(s):
        s.y += sin(s.dir)*s.vel
        s.x += cos(s.dir)*s.vel

    def setTemp(s, pathMult):
        s.tempVel, s.tempDir, s.tempX, s.tempY = s.vel*pathMult, s.dir, s.x, s.y

    def tempForces(s, planets, tempG):
        velx = cos(s.tempDir)*s.tempVel
        vely = sin(s.tempDir)*s.tempVel

        for p in planets:
            if p != s:
                grav_strength = (tempG * p.mass)/((s.x - p.x)**2 + (s.y - p.y)**2)
                grav_dir = atan2(-(s.y-p.y), -(s.x-p.x))

                velx += cos(grav_dir)*grav_strength
                vely += sin(grav_dir)*grav_strength

        s.tempVel = sqrt(velx**2 + vely**2)
        s.tempDir = atan2(vely, velx)

    def tempMove(s):
        s.tempY += sin(s.tempDir)*s.tempVel
        s.tempX += cos(s.tempDir)*s.tempVel

class Earth(Planet):
    def __init__(s, player=False, generateImg=False):
        s.RADIUS = 300
        s.ZOOM = 20
        s.size = 3600
        s.skyRadius = 400
        s.name = "Earth"

        s.x, s.y = 10**7, 0
        s.mass = 36000
        s.dir = pi/2
        s.vel = 100

        s.colors = ((135, 206, 235), (25, 110, 0), (0, 0, 70))

        if generateImg:
            super().img(super().generate(45, 150, 3, 0.3, 2.5, 30, True))
            return

        super().__init__(player)
        s.hasOcean = True

        s.generate(45, 150, 3, 0.3, 2.5, 30)

    def generate(s, seed, scale, octaves, persistence, lacunarity, mult):
        s.num_chunks = 36
        super().generate(seed, scale, octaves, persistence, lacunarity, mult)

        #Generate ocean polygon
        s.ocean_polygon = []
        minimum = min(s.terrain_Heights)
        
        temp = asin(s.WIDTH*0.6 / (s.ZOOM*s.RADIUS))*2
        temp = ceil(temp/(pi*2) * s.size)
        for i in range(temp):
            dir = (i-temp/2)*(pi*2)/s.size - pi/2
            x = cos(dir)*s.RADIUS
            y = sin(dir)*s.RADIUS
            s.ocean_polygon.append((x, y))

        for i in range(temp, 0, -1):
            dir = (i-temp/2)*(pi*2)/s.size - pi/2
            x = cos(dir)*minimum
            y = sin(dir)*minimum
            s.ocean_polygon.append((x, y))

        #Add crafting station
        s.addFeature(0.175, CSImg)

        #Add Features
        list = [(Tree, 0.5),
                (Rock, 1)]
        s.generateFeatures(0.1, 0.25, list)

    def checkCollision(s, player):
        if player.hit and player.inWater and player.tool==-1: 
            player.resources[5] = 1
            return

        super().checkCollision(player)

    def drawTerrain(s, window, player):
        super().drawTerrain(window, player)

class Moon(Planet):
    def __init__(s, player=False, generateImg=False):
        s.RADIUS = 100
        s.ZOOM = 20
        s.size = 3600
        s.skyRadius = 200
        s.name = "Moon"

        s.x, s.y = 10**7+10**5, 0
        s.mass = 1500
        s.dir = pi/2
        s.vel = 100+10

        s.colors = ((0, 0, 0), (70, 70, 70), (30, 30, 30))

        if generateImg:
            super().img(super().generate(42, 30, 3, 0.3, 2.5, 5, True))
            return

        super().__init__(player)
        s.hasOcean = False
        s.isMoon = True

        s.generate(42, 30, 3, 0.3, 2.5, 5)

    def generate(s, seed, scale, octaves, persistence, lacunarity, mult):
        s.num_chunks = 12
        super().generate(seed, scale, octaves, persistence, lacunarity, mult)

        #Add crafting station
        s.addFeature(0, CSImg)

        #Add Features
        list = [(Rock, 1)]
        s.generateFeatures(0.7, 1, list)

    def checkCollision(s, player):
        super().checkCollision(player)

    def drawTerrain(s, window, player):
        super().drawTerrain(window, player)

class Sol(Planet):
    def __init__(s, player=False, generateImg=False):
        s.RADIUS = 1000
        s.ZOOM = 20
        s.size = 3600
        s.skyRadius = 1100
        s.name = "Sol"

        s.x, s.y = 0, 0
        s.mass = 36*10**7
        s.dir = 0
        s.vel = 0

        s.colors = ((0, 0, 0), (255, 170, 20), (230, 95, 0))

        if generateImg:
            super().img(super().generate(40, 300, 1, 0.1, 2.5, 0.5, True), 0.3)
            return

        super().__init__(player)
        s.hasOcean = False

        s.generate(40, 300, 1, 0.1, 2.5, 0.5)

    def generate(s, seed, scale, octaves, persistence, lacunarity, mult):
        s.num_chunks = 12
        super().generate(seed, scale, octaves, persistence, lacunarity, mult)

    def checkCollision(s, player):
        super().checkCollision(player)

    def drawTerrain(s, window, player):
        super().drawTerrain(window, player)

if __name__ == "__main__":
    #Earth(generateImg=True)
    Moon(generateImg=True)
    #Sol(generateImg=True)