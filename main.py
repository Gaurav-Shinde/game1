import os
import pygame as pg

if not pg.font:
    print("Warning, fonts disabled")
if not pg.mixer:
    print("Warning, sound disabled")

main_dir = os.path.split(os.path.abspath(__file__))[0]
data_dir = os.path.join(main_dir, "data")

def load_image(name, colorkey=None, scale=1):
    fullname = os.path.join(data_dir, name)
    image = pg.image.load(fullname)
    
    size = image.get_size()
    size = (size[0]*scale, size[1]*scale)
    image = pg.transform.scale(image, size)

    image = image.convert()
    if colorkey is not None:
        if colorkey == -1:
            colorkey = image.get_at((0,0))
        image.set_colorkey(colorkey, pg.RLEACCEL)
    return image, image.get_rect()

def load_sound(name):

    # prevent sound errors if unavailable
    class NoneSound:
        def play(self):
            pass
    # no audio handling, then audio doesn't work
    if not pg.mixer or not pg.mixer.get_init():
        return NoneSound()
    
    #Load sound file as sound object
    fullname = os.path.join(data_dir,name)
    sound = pg.mixer.Sound(fullname)
    return sound

class Fist(pg.sprite.Sprite):
    def __init__(self):
        pg.sprite.Sprite.__init__(self)
        self.image, self.rect = load_image("fist.jpg", -1, 0.02)
        self.image = pg.transform.rotate(self.image, -90)
        self.fist_offset = (-235, -80)
        self.punching = False
    # Move fist based on mouse
    def update(self):
        pos = pg.mouse.get_pos()
        self.rect.topleft = pos
        self.rect.move_ip(self.fist_offset)
        if self.punching:
            self.rect.move_ip(15, 25)
    # collide
    def punch(self, target):
        if not self.punching:
            self.punching = True
            hitbox = self.rect.inflate(-1, -1)
            return hitbox.colliderect(target.rect)
    # pull fist back
    def unpunch(self):
        self.punching = False
    

class Chimp(pg.sprite.Sprite):
    def __init__(self):
        pg.sprite.Sprite.__init__(self)
        self.image, self.rect = load_image("chimp.jpg", -1, 0.3)
        screen = pg.display.get_surface()
        self.area = screen.get_rect()
        self.rect.topleft = 10, 90
        self.move = 5
        self.spinning = False
        self.spin_angle = 0
    def update(self):
        if self.spinning:
            self._spin()
        else:
            self._walk()
    def _walk(self):
        newpos = self.rect.move((self.move, 0))
        if not self.area.contains(newpos):
            if self.rect.left < self.area.left or self.rect.right > self.area.right:
                self.move = -self.move
                newpos = self.rect.move((self.move, 0))
                self.image = pg.transform.flip(self.image, True, False)
        self.rect = newpos
    def _spin(self):
        center = self.rect.center
        spin_speed = 12 + self.move
        self.spin_angle += spin_speed
        if self.spin_angle >= 360:
            self.spin_angle = 0
            self.spinning = False
            self.image = self.original
        else:
            rotate = pg.transform.rotate
            self.image = rotate(self.original, self.spin_angle)
        self.rect = self.image.get_rect(center=center)
    def punched(self):
        if not self.spinning:
            self.spinning = True
            self.spin_angle = 0
            self.original = self.image
            self.move += 1


# init
pg.init()
screen = pg.display.set_mode((1280,480),pg.SCALED)
pg.display.set_caption("Monkey Hunt")
pg.mouse.set_visible(False)

#background
background = pg.Surface(screen.get_size())
background = background.convert()
background.fill((170,238,187))

#text render
if pg.font:
    font = pg.font.Font(None, 64)
    text = font.render("Pummel The Chimp, And Win $$$", True, (10, 10, 10))
    textpos = text.get_rect(centerx=background.get_width() / 2, y=10)
    background.blit(text, textpos)

#display
screen.blit(background, (0,0))
pg.display.flip()

#objects
whiff_sound = load_sound("whiff.mp3")
punch_sound = load_sound("punch.mp3")
chimp_sound = load_sound("chimp.mp3")
chimp = Chimp()
fist = Fist()
allsprites = pg.sprite.RenderPlain((chimp,fist))
clock = pg.time.Clock()
score = 0

# frame loop
going = True 
while going:
    clock.tick(60)
    for event in pg.event.get():
        if event.type == pg.QUIT:
            going = False
        elif event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
            going = False
        elif event.type == pg.MOUSEBUTTONDOWN:
            if fist.punch(chimp):
                punch_sound.play()  # punch
                chimp.punched()
                score+=1
                chimp.move = min(chimp.move + 1, 30)
                chimp_sound.play() # chimp sound
            else:
                whiff_sound.play()  # miss
        elif event.type == pg.MOUSEBUTTONUP:
            fist.unpunch()
    
    allsprites.update()

    #draw scene
    screen.blit(background, (0, 0))
    allsprites.draw(screen)

    # draw score
    score_text = font.render(f"Score: {score}", True, (0, 0, 0))
    score_rect = score_text.get_rect(topright=(screen.get_width() - 10, 10))
    screen.blit(score_text, score_rect)
    pg.display.flip()   

pg.quit()