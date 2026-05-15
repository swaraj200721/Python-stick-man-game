from tkinter import *
import random
import time

# Move collision helpers to global scope or fix class structure
def within_x(co1, co2):
    return (co1.x1 > co2.x1 and co1.x1 < co2.x2) or \
           (co1.x2 > co2.x1 and co1.x2 < co2.x2) or \
           (co2.x1 > co1.x1 and co2.x1 < co1.x2)

def within_y(co1, co2):
    return (co1.y1 > co2.y1 and co1.y1 < co2.y2) or \
           (co1.y2 > co2.y1 and co1.y2 < co2.y2) or \
           (co2.y1 > co1.y1 and co2.y1 < co1.y2)

def collided_left(co1, co2):
    if within_y(co1, co2):
        if co1.x1 <= co2.x2 and co1.x1 >= co2.x1:
            return True
    return False

def collided_right(co1, co2):
    if within_y(co1, co2):
        if co1.x2 >= co2.x1 and co1.x2 <= co2.x2:
            return True
    return False

def collided_top(co1, co2):
    if within_x(co1, co2):
        if co1.y1 <= co2.y2 and co1.y1 >= co2.y1:
            return True
    return False

def collided_bottom(y, co1, co2):
    if within_x(co1, co2):
        y_calc = co1.y2 + y
        if y_calc >= co2.y1 and y_calc <= co2.y2:
            return True
    return False

class Game:
    def __init__(self):
        self.tk = Tk()
        self.tk.title("The Man Races for the EXIT")
        self.tk.resizable(0,0)
        self.tk.wm_attributes("-topmost", 1)
        self.canvas = Canvas(self.tk, width=500, height=500, highlightthickness=0)
        self.canvas.pack() # Added pack so the canvas actually shows up
        self.tk.update()
        self.canvas_height = 500
        self.canvas_width = 500
        
        # Note: Background images must exist in your folder
        self.bg = PhotoImage(file="background.gif")
        self.bg2 = PhotoImage(file="background2.gif")

        self.alternate = True
        w = self.bg.width()
        h = self.bg.height()
        for x in range(0, 5):
            for y in range(0, 5):
                if self.alternate:
                    self.canvas.create_image(x * w, y * h, image=self.bg, anchor='nw')
                    self.alternate = False
                else:
                    self.canvas.create_image(x * w, y * h, image=self.bg2, anchor='nw')
                    self.alternate = True
        self.sprites = []
        self.running = True

    def mainloop(self): # Moved outside __init__
        while True:
            if self.running:
                for sprite in self.sprites:
                    sprite.move()
            self.tk.update_idletasks()
            self.tk.update()
            time.sleep(0.01)

class Coords:
    def __init__(self, x1=0, y1=0, x2=0, y2=0):
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2

class Sprite:
    def __init__(self, game):
        self.game = game
        self.endgame = False
        self.coordinates = None
    def move(self):
        pass
    def coords(self):
        return self.coordinates

class PlatfromSprite(Sprite):
    def __init__(self, game, photo_image, x, y, width, height):
        super().__init__(game)
        self.photo_image = photo_image
        self.image = game.canvas.create_image(x, y, image=self.photo_image, anchor='nw')
        self.coordinates = Coords(x, y, x + width, y + height)

class DoorSprite(Sprite):
    def __init__(self, game, photo_image, x, y, width, height):
        super().__init__(game)
        self.photo_image = photo_image
        self.image = game.canvas.create_image(x, y, image=self.photo_image, anchor='nw')
        self.coordinates = Coords(x, y, x + (width/2), y + height)
        self.endgame = True

class StickFigureSprite(Sprite):
    def __init__(self, game):
        super().__init__(game)
        # Ensure these files exist!
        self.images_left = [PhotoImage(file=f"figure-L{i}.gif") for i in range(1, 4)]
        self.images_right = [PhotoImage(file=f"figure-R{i}.gif") for i in range(1, 4)]
        
        self.image = game.canvas.create_image(200, 470, image=self.images_left[0], anchor='nw')
        self.x = -2
        self.y = 0
        self.current_image = 0
        self.current_image_add = 1
        self.jump_count = 0
        self.last_time = time.time()
        self.coordinates = Coords()
        
        game.canvas.bind_all('<KeyPress-Left>', self.turn_left)
        game.canvas.bind_all('<KeyPress-Right>', self.turn_right)
        game.canvas.bind_all('<space>', self.jump)

    def turn_left(self, evt):
        if self.y == 0: self.x = -2

    def turn_right(self, evt):
        if self.y == 0: self.x = 2

    def jump(self, evt):
        if self.y == 0:
            self.y = -4
            self.jump_count = 0

    def animate(self):
        if self.x != 0 and self.y == 0:
            if time.time() - self.last_time > 0.1:
                self.last_time = time.time()
                self.current_image += self.current_image_add
                if self.current_image >= 2: self.current_image_add = -1
                if self.current_image <= 0: self.current_image_add = 1
        
        if self.x < 0:
            img = self.images_left[2] if self.y != 0 else self.images_left[self.current_image]
            self.game.canvas.itemconfig(self.image, image=img)
        elif self.x > 0:
            img = self.images_right[2] if self.y != 0 else self.images_right[self.current_image]
            self.game.canvas.itemconfig(self.image, image=img)

    def coords(self):
        xy = self.game.canvas.coords(self.image)
        self.coordinates.x1 = xy[0]
        self.coordinates.y1 = xy[1]
        self.coordinates.x2 = xy[0] + 27
        self.coordinates.y2 = xy[1] + 30
        return self.coordinates

    def move(self):
        self.animate()
        if self.y < 0:
            self.jump_count += 1
            if self.jump_count > 20:
                self.y = 4
        
        if self.y > 0:
            self.jump_count -= 1
            
        co = self.coords()
        left = right = top = bottom = falling = True

        if self.y > 0 and co.y2 >= self.game.canvas_height:
            self.y = 0
            bottom = False
        elif self.y < 0 and co.y1 <= 0:
            self.y = 0
            top = False
            
        if self.x > 0 and co.x2 >= self.game.canvas_width:
            self.x = 0
            right = False
        elif self.x < 0 and co.x1 <= 0:
            self.x = 0
            left = False

        for sprite in self.game.sprites:
            if sprite == self: continue
            sprite_co = sprite.coords()
            
            if top and self.y < 0 and collided_top(co, sprite_co):
                self.y = -self.y
                top = False
            if bottom and self.y > 0 and collided_bottom(self.y, co, sprite_co):
                self.y = sprite_co.y1 - co.y2
                if self.y < 0: self.y = 0
                bottom = False
                top = False
            if bottom and falling and self.y == 0 and co.y2 < self.game.canvas_height and collided_bottom(1, co, sprite_co):
                falling = False
            if left and self.x < 0 and collided_left(co, sprite_co):
                self.x = 0
                left = False
                if sprite.endgame: self.game.running = False
            if right and self.x > 0 and collided_right(co, sprite_co):
                self.x = 0
                right = False
                if sprite.endgame: self.game.running = False

        if falling and bottom and self.y == 0 and co.y2 < self.game.canvas_height:
            self.y = 4
            
        self.game.canvas.move(self.image, self.x, self.y)

# Execution
g =Game()
# Define platfrom images/position for the game 
platfrom1 = PlatfromSprite(g,PhotoImage(file="platform1.gif"),\
                          0,480,100,10)
platfrom2 = PlatfromSprite(g, PhotoImage(file="platform1.gif"),\
                           15,440,100,10)
platfrom3 = PlatfromSprite(g, PhotoImage(file="platform1.gif"),\
                           300,400,100,10)
platfrom4 = PlatfromSprite(g, PhotoImage(file="platform1.gif"),\
                           300,160,100,10)                   
platfrom5 = PlatfromSprite(g, PhotoImage(file="platform1.gif"),\
                           175,350,66,10)
platfrom6 = PlatfromSprite(g, PhotoImage(file="platform2.gif"),\
                           50,300,66,10)
platfrom7 = PlatfromSprite(g, PhotoImage(file="platform2.gif"),\
                           170,120,66,10)
platfrom8 = PlatfromSprite(g, PhotoImage(file="platform2.gif"),\
                           45,60,66,10)
platfrom9 = PlatfromSprite(g, PhotoImage(file="platform2.gif"),\
                           170,250,32,10)
platfrom10 = PlatfromSprite(g, PhotoImage(file="platform3.gif"),\
                           230,200,32,10)

g.sprites.append(platfrom1)
g.sprites.append(platfrom2)
g.sprites.append(platfrom3)
g.sprites.append(platfrom4)
g.sprites.append(platfrom5)
g.sprites.append(platfrom6)
g.sprites.append(platfrom7)
g.sprites.append(platfrom8)
g.sprites.append(platfrom9)
g.sprites.append(platfrom10)

# Define door image/position for the game

door = DoorSprite(g,PhotoImage(file="door1.gif"),45,30,40,35)

#define stick figure sprite
sf =StickFigureSprite(g)
g.sprites.append(sf)

#Run Game
g.mainloop()