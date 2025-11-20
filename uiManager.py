import pygame
import pygame_gui
from rocket import part, rocket

class UIManager:
    def __init__(s, type):
        s.WIDTH, s.HEIGHT = 1600, 900
        s.ui_manager = pygame_gui.UIManager((s.WIDTH, s.HEIGHT))
        s.type = type

        if s.type==1:
            s.GUIimage = pygame.image.load("resources/icons/craftingUI.png")

            #[wood, stone, coal, bricks, iron, product]
            s.craftRecipes = [[0, 25, 0, 0, 0, -2],
                              [0, 15, 0, 10, 0, -3],
                              [0, 0, 0, 20, 5, -4],
                              [0, 0, 0, 25, 10, -5]]

            s.btns = []
            s.btns.append(s.btn("CRAFT", s.WIDTH//2+300, 287, 100, 35))
            s.btns.append(s.btn("CRAFT", s.WIDTH//2+300, 387, 100, 35))
            s.btns.append(s.btn("CRAFT", s.WIDTH//2+300, 487, 100, 35))
            s.btns.append(s.btn("CRAFT", s.WIDTH//2+300, 587, 100, 35))
            s.exitButton = s.btn("RETURN", s.WIDTH//2, 687, 125, 50)
        elif type in (2, 3):
            if type==2: s.GUIimage = pygame.image.load("resources/icons/furnaceUI.png")
            elif type==3: s.GUIimage = pygame.image.load("resources/icons/refineryUI.png")
            s.btns = []
            s.btns.append(s.btn("ADD FUEL", 525, 475, 125, 35))
            s.btns.append(s.btn("ADD MATERIAL", 525, 275, 125, 35))
            s.btns.append(s.btn("TAKE MATERIAL", 950, 400, 140, 35))

            s.lbls = []
            s.lbls.append(s.label("0", 687, 537))
            s.lbls.append(s.label("0", 687, 337))
            s.lbls.append(s.label("0", 987, 337))

            wood = load_image("resources/icons/planks_icon.png")
            stone = load_image("resources/icons/stone_icon.png")
            bricks = load_image("resources/icons/brick.png")
            coal = load_image("resources/icons/coal.png")
            iron = load_image("resources/icons/iron.png")
            s.images = {"WOOD": wood, "STONE": stone, "BRICKS": bricks, "COAL": coal, "IRON": iron}

            if type==2:
                s.imgs = []
                s.imgs.append(s.img(wood, 650, 500))
                s.imgs.append(s.img(wood, 650, 300))
                s.imgs.append(s.img(coal, 950, 300))

                fuels = ["WOOD", "COAL"]
                materials = ["WOOD", "STONE"]
                s.result = "BRICKS"

                s.recipes = {"WOOD": "COAL", "STONE": "BRICKS"}
                s.fuelDuration = {"WOOD": 100, "COAL": 400}
                s.materialDuration = {"WOOD": 200, "STONE": 400}
            elif type==3:
                s.imgs = []
                s.imgs.append(s.img(coal, 650, 500))
                s.imgs.append(s.img(stone, 650, 300))
                s.imgs.append(s.img(iron, 950, 300))

                fuels = ["COAL"]
                materials = ["STONE"]
                s.result = "IRON"

                s.recipes = {"STONE": "IRON"}
                s.fuelDuration = {"COAL": 400}
                s.materialDuration = {"STONE": 1200}

            s.chooseFuel = s.menu(fuels, 0, 525, 525, 125, 30)
            s.chooseFuel.disable()

            s.chooseMaterial = s.menu(materials, 0, 525, 325, 125, 30)
            s.chooseMaterial.disable()

            s.exitButton = s.btn("RETURN", 800, 687, 125, 50)
            for i in s.imgs: i.hide()

            s.fuelTick = 0
            s.materialTick = 0
        elif type==4:
            s.GUIimage = pygame.image.load("resources/icons/electrolyserUI.png")
            s.btns = []
            s.btns.append(s.btn("ADD FUEL", 525, 495, 125, 35))
            s.btns.append(s.btn("ADD WATER", 525, 320, 125, 35))
            s.btns.append(s.btn("TAKE HYDROGEN", 950, 420, 140, 35))

            s.lbls = []
            s.lbls.append(s.label("0", 687, 557))
            s.lbls.append(s.label("0", 987, 357))

            wood = load_image("resources/icons/planks_icon.png")
            coal = load_image("resources/icons/coal.png")
            hydrogen = load_image("resources/icons/hydrogen.png")
            s.images = {"WOOD": wood, "COAL": coal, "HYDROGEN": hydrogen}

            s.imgs = []
            s.imgs.append(s.img(wood, 650, 520))
            s.imgs.append(s.img(hydrogen, 950, 320))

            fuels = ["WOOD", "COAL"]

            s.waterLevel = 0

            s.fuelDuration = {"WOOD": 100, "COAL": 400}

            s.chooseFuel = s.menu(fuels, 0, 525, 545, 125, 30)
            s.chooseFuel.disable()

            s.exitButton = s.btn("RETURN", 800, 687, 125, 50)
            for i in s.imgs: i.hide()

            s.fuelTick = 0
            s.waterTick = 0
        elif type==5:
            s.GUIimage = pygame.image.load("resources/icons/workshopUI.png")
            s.parts = []

            s.holding = False
            s.holdingOffset = (0, 0)

            menuOptions = ["MAIN", "TANKS", "ENGINES", "OTHER"]
            s.menu = s.menu(menuOptions, 0, 525, 100, 140, 40)

            s.sidebar = {"MAIN": [("capsule", (-8, 7)), ("parachute", (-8, 11)),
                                ("leg", (-8, 17))],
                    "TANKS": [("tank_small", (-8, 6)), ("tank_medium", (-8, 10)), 
                                ("tank_large", (-8, 16)), ("tank_narrow", (-8, 23))],
                    "ENGINES": [("engine_1", (-8, 8)), ("engine_2", (-8, 15)),
                                ("engine_3", (-8, 21)), ("thrusters", (-8, 27))],
                    "OTHER": [("stage_separator", (-8, 6)), ("port", (-8, 9)),
                                ("side_separator", (-8, 13)), ("solar_sail_closed", (-8, 18))],
                    "NONE": []}

            s.setSideBar("MAIN")

            s.buildButton = s.btn("BUILD", 525, 725, 125, 50)
            s.exitButton = s.btn("RETURN", 525, 800, 125, 50)
    
    def btn(s, txt, x, y, w, h):
        rect = pygame.Rect(x-w//2, y-h//2, w, h)
        btn = pygame_gui.elements.UIButton(rect, txt, manager=s.ui_manager)
        return btn

    def menu(s, list, i, x, y, w, h):
        rect = pygame.Rect(x-w//2, y-h//2, w, h)
        m = pygame_gui.elements.UIDropDownMenu(list, list[i], relative_rect=rect, manager=s.ui_manager)
        return m
      
    def label(s, txt, x, y):
        w, h = 100, 20
        rect = pygame.Rect(x-w//2, y-h//2, w, h)
        lbl = pygame_gui.elements.UILabel(rect, txt, s.ui_manager)
        return lbl

    def img(s, img, x, y):
        w, h = 50, 50
        rect = pygame.Rect(x-w//2, y-h//2, w, h)
        image = pygame_gui.elements.UIImage(rect, img, s.ui_manager)
        return image

    def manageEvent(s, e, resources):
        s.ui_manager.process_events(e)
        product = 0
        exit = False

        if s.type == 1:
            if e.type == pygame_gui.UI_BUTTON_PRESSED:
                if e.ui_element == s.btns[0]: resources, product = s.craft(0, resources)
                elif e.ui_element == s.btns[1]: resources, product = s.craft(1, resources)
                elif e.ui_element == s.btns[2]: resources, product = s.craft(2, resources)
                elif e.ui_element == s.btns[3]: resources, product = s.craft(3, resources)
                elif e.ui_element == s.exitButton: exit = s.exit()
        elif s.type in (2, 3):
            if e.type == pygame_gui.UI_BUTTON_PRESSED:
                if e.ui_element == s.btns[0]: resources = s.addFuel(s.chooseFuel.selected_option, resources)
                elif e.ui_element == s.btns[1]: resources = s.addMaterial(s.chooseMaterial.selected_option, resources)
                elif e.ui_element == s.btns[2]: resources = s.takeMaterial(s.result, resources, int(s.lbls[2].text))
                elif e.ui_element == s.exitButton: exit = s.exit()
            elif e.type == pygame_gui.UI_DROP_DOWN_MENU_CHANGED:
                if e.ui_element == s.chooseFuel: 
                    s.imgs[0].set_image(s.images[s.chooseFuel.selected_option])
                elif e.ui_element == s.chooseMaterial: 
                    s.imgs[1].set_image(s.images[s.chooseMaterial.selected_option])
        elif s.type == 4:
            if e.type == pygame_gui.UI_BUTTON_PRESSED:
                if e.ui_element == s.btns[0]: resources = s.addFuel(s.chooseFuel.selected_option, resources)
                elif e.ui_element == s.btns[1]: resources = s.addWater(resources)
                elif e.ui_element == s.btns[2]: resources = s.takeMaterial("HYDROGEN", resources, int(s.lbls[1].text))
                elif e.ui_element == s.exitButton: exit = s.exit()
            elif e.type == pygame_gui.UI_DROP_DOWN_MENU_CHANGED:
                if e.ui_element == s.chooseFuel: 
                    s.imgs[0].set_image(s.images[s.chooseFuel.selected_option])
        elif s.type == 5:
            if e.type == pygame.MOUSEBUTTONDOWN and pygame.mouse.get_pressed()[0]:
                if s.holding:
                    x, y = round((s.holding.x-400-250)/15), round((s.holding.y-50-25)/15)
                    temp = s.clear(x, y, s.holding.width, s.holding.height, resources)
                    if temp:
                        clear = True
                        for i in s.holding.cost:
                            resources[i[0]] = resources[i[0]] - i[1]
                            if resources[i[0]]<0:
                                clear=False
                        
                        if clear:
                            resources = temp
                            s.holding.setCanvas((x, y))
                            s.parts.append(s.holding)
                        else:
                            for i in s.holding.cost:
                                resources[i[0]] = resources[i[0]] + i[1]
                    s.holding = False
                else:
                    x, y = pygame.mouse.get_pos()
                    cell = ((x-400-250)//15, (y-50-25)//15)
                    i = s.search(cell)
                    if i>=0:
                        s.holding = s.parts.pop(i)
                        s.holdingOffset = (x-s.holding.x, y-s.holding.y)
                        for i in s.holding.cost:
                            if cell[0]>=0: resources[i[0]] = resources[i[0]] + i[1]
                        s.setSideBar(s.menu.selected_option)
            elif e.type == pygame_gui.UI_DROP_DOWN_MENU_CHANGED:
                s.holding = False
                s.setSideBar(s.menu.selected_option)
            elif e.type == pygame.KEYDOWN and s.holding:
                if e.key == pygame.K_RIGHT: s.holding.flip(1)
                elif e.key == pygame.K_LEFT: s.holding.flip(0)
                elif e.key == pygame.K_RETURN: s.holding.openClose()

            if e.type == pygame_gui.UI_BUTTON_PRESSED:
                if e.ui_element == s.exitButton:
                    resources = s.clear(0, 0, 35, 50, resources)
                    s.holding = False
                    exit = s.exit()
                elif e.ui_element == s.buildButton:
                    s.holding = False
                    exit = s.exit()
                    s.setSideBar("NONE")
                    product = rocket(s.parts)
                    s.clear(0, 0, 35, 50, resources)

        return resources, product, exit

    def tick(s):
        if s.type in (2, 3):
            s.burn(s.chooseFuel.selected_option, s.chooseMaterial.selected_option)
        
        elif s.type==4:
            s.electrolyse(s.chooseFuel.selected_option)

    def burn(s, fuel, material):
        numF, numM, numR = int(s.lbls[0].text), int(s.lbls[1].text), int(s.lbls[2].text)
        burnF, burnM = False, False

        if numF>0 and numM>0 and (s.recipes[material] == s.result or numR==0): 
            s.fuelTick += 1
            s.materialTick += 1
        else:
            if numF<1: s.fuelTick = 0
            if numM<1: s.materialTick = 0
            return

        if s.fuelTick>s.fuelDuration[fuel]:
            s.fuelTick = 0
            burnF = True

        if s.materialTick>s.materialDuration[material]:
            s.materialTick = 0
            burnM = True

        if burnF: s.lbls[0].set_text(str(numF-1))
        if burnM: 
            s.lbls[1].set_text(str(numM-1))
            s.result = s.recipes[material]
            s.imgs[2].set_image(s.images[s.result])
            s.lbls[2].set_text(str(numR+1))

    def electrolyse(s, fuel):
        numF, numR = int(s.lbls[0].text), int(s.lbls[1].text)

        if numF<1 or s.waterLevel<1: return
        s.fuelTick += 1
        s.waterTick += 1

        if s.fuelTick>s.fuelDuration[fuel]:
            s.fuelTick = 0
            s.lbls[0].set_text(str(numF-1))

        if s.waterTick>1000:
            s.waterTick = 0
            s.waterLevel -= 10
            s.lbls[1].set_text(str(numR+1))

    def hideImages(s):
        if s.type in (2, 3, 4):
            if int(s.lbls[0].text)>0: 
                s.chooseFuel.disable()
                s.imgs[0].show()
            else: 
                s.chooseFuel.enable()
                s.imgs[0].hide()
                
            if int(s.lbls[-1].text)>0:
                s.imgs[-1].show()
            else: 
                s.imgs[-1].hide()

        if s.type in (2, 3):
            if int(s.lbls[1].text)>0:
                s.chooseMaterial.disable()
                s.imgs[1].show()
            else: 
                s.chooseMaterial.enable()
                s.imgs[1].hide()

    def draw(s, window, ticks):
        pygame.mouse.set_visible(True)

        s.ui_manager.update(ticks)
        window.blit(s.GUIimage, (s.WIDTH//2-s.GUIimage.get_size()[0]//2, s.HEIGHT//2-s.GUIimage.get_size()[1]//2))
        if s.type in (2, 3, 4): s.hideImages()
        if s.type==4: s.drawWater(window)
        if s.type==5: s.drawParts(window)
        s.ui_manager.draw_ui(window)

    def drawWater(s, window):
        pygame.draw.rect(window, (50, 75, 200), (600, 395-int(s.waterLevel), 100, int(s.waterLevel)))

    def craft(s, num, resources): 
        require = s.craftRecipes[num]
        craft = True
        product = 0
        for i in range(0, len(require)-1):
            if resources[i]<require[i]: craft = False

        if craft:
            for i in range(0, len(require)-1):
                resources[i] = resources[i]-require[i]

            product = require[-1]

        return resources, product

    def addFuel(s, type, resources):
        if type == "WOOD" and resources[0]>0: 
            resources[0] -= 1
            s.lbls[0].set_text(str(int(s.lbls[0].text)+1))
        elif type == "COAL" and resources[2]>0: 
            resources[2] -= 1
            s.lbls[0].set_text(str(int(s.lbls[0].text)+1))

        return resources

    def addMaterial(s, type, resources):
        if type == "WOOD" and resources[0]>0: 
            resources[0] -= 1
            s.lbls[1].set_text(str(int(s.lbls[1].text)+1))
        elif type == "STONE" and resources[2]>0: 
            resources[1] -= 1
            s.lbls[1].set_text(str(int(s.lbls[1].text)+1))

        return resources
    
    def takeMaterial(s, type, resources, num):
        if type == "COAL":
            resources[2] += num
        elif type == "BRICKS":
            resources[3] += num
        elif type == "IRON":
            resources[4] += num
        elif type == "HYDROGEN":
            resources[6] += num

        s.lbls[-1].set_text("0")

        return resources

    def addWater(s, resources):
        if resources[5]>0:
            resources[5] = 0
            s.waterLevel = min(s.waterLevel+30, 150)

        return resources

    def search(s, cell):
        for i, p in enumerate(s. parts):
            if p.canvas[0]<=cell[0]<p.canvas[0]+p.width \
                and p.canvas[1]<=cell[1]<p.canvas[1]+p.height:

                return i
        
        return -1

    def clear(s, x, y, w, h, resources):
        if x<0 or y<0 or x+w>35 or y+h>50:
            return False
        
        rect = pygame.Rect(x, y, w, h)
        
        remove = []
        for i, p in enumerate(s.parts):
            partRect = pygame.Rect(p.canvas, (p.width, p.height))

            if rect.colliderect(partRect): 
                remove.append(i)

        for r in remove:
            for i in s.parts[r].cost:
                resources[i[0]] = resources[i[0]] + i[1]

        s.parts = [p for i, p in enumerate(s.parts) if i not in remove]

        return resources

    def setSideBar(s, txt):
        remove = []
        for i, p in enumerate(s.parts):
            if p.canvas[0]<0:
                remove.append(i)

        s.parts = [p for i, p in enumerate(s.parts) if i not in remove]

        toAdd = s.sidebar[txt]
        for t in toAdd:
            s.parts.append(part(t[0], canvas=t[1], center=True))

    def drawParts(s, window):
        if s.holding:
            s.holding.x = pygame.mouse.get_pos()[0] - s.holdingOffset[0]
            s.holding.y = pygame.mouse.get_pos()[1] - s.holdingOffset[1]

        for p in s.parts:
            window.blit(p.image, (p.x, p.y))

        if s.holding:
            window.blit(s.holding.image, (s.holding.x, s.holding.y))

    def exit(s):
        pygame.mouse.set_visible(False)
        return True

def load_image(path):
    file = pygame.image.load(path)
    temp = pygame.Surface(file.get_size())
    temp.blit(file, (0, 0))
    temp.set_colorkey((0, 0, 0))
    return temp