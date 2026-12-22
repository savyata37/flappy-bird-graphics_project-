

import os # To find the image and sound files
import random # For generating random numbers
import sys # We will use sys.exit to exit the program
import pygame
from pygame.locals import * # Basic pygame imports

# Global Variables for the game
FPS = 32
SCREENWIDTH = 625 
SCREENHEIGHT = 1126  
SCREEN = pygame.Surface((SCREENWIDTH, SCREENHEIGHT)) # Everything is drawn here, then scaled to the window
WINDOW = None

# Load files from the folder this script is in, wherever you run it from
os.chdir(os.path.dirname(os.path.abspath(__file__)))

GAME_SPRITES = {}
GAME_SOUNDS = {}
PLAYER = 'bird.png'
BACKGROUND = 'background.png'
PIPE = 'pipe.png'

def updateDisplay():
    """
    Shrinks the game picture to fit the window and shows it
    """
    pygame.transform.smoothscale(SCREEN, WINDOW.get_size(), WINDOW)
    pygame.display.update()

def isQuit(event):
    return event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE)

def isFlap(event):
    # Space, up arrow, mouse click or screen tap
    return (event.type == KEYDOWN and event.key in (K_SPACE, K_UP)) or (event.type == MOUSEBUTTONDOWN and event.button == 1)

def welcomeScreen():
    """
    Shows welcome images on the screen
    """
    pygame.event.clear() # ignore presses made while dying
    while True:
        for event in pygame.event.get():
            # if user clicks on cross button, close the game
            if isQuit(event):
                pygame.quit()
                sys.exit()

            # If the user presses space, up key or clicks, start the game for them
            elif isFlap(event):
                GAME_SOUNDS['swoosh'].play(maxtime=1600)
                return

        # message.png is a full screen picture, so it goes at the top left corner
        SCREEN.blit(GAME_SPRITES['message'], (0, 0))
        updateDisplay()
        FPSCLOCK.tick(FPS)

def drawText(text, size, color, y):
    """
    Draws text with a dark shadow, centered across the screen
    """
    font = pygame.font.Font(None, size)
    for shade, shift in (((90, 30, 60), 4), (color, 0)):
        image = font.render(text, True, shade)
        SCREEN.blit(image, image.get_rect(center=(SCREENWIDTH // 2 + shift, y + shift)))

def gameOverScreen(score):
    """
    Shows Game Over and the final score until the player presses R
    """
    # Dim the last moment of the game and put a panel on top of it
    shade = pygame.Surface((SCREENWIDTH, SCREENHEIGHT), pygame.SRCALPHA)
    shade.fill((0, 0, 0, 110))
    SCREEN.blit(shade, (0, 0))
    panel = pygame.Rect(0, 0, 500, 460)
    panel.center = (SCREENWIDTH // 2, SCREENHEIGHT // 2)
    pygame.draw.rect(SCREEN, (238, 133, 179), panel, border_radius=30)
    pygame.draw.rect(SCREEN, (255, 255, 255), panel, width=10, border_radius=30)

    drawText('GAME OVER', 108, (255, 255, 255), panel.top + 85)
    drawText('Final Score', 60, (255, 255, 255), panel.top + 185)
    drawText(str(score), 150, (255, 240, 120), panel.top + 280)
    drawText('Press R to restart', 56, (255, 255, 255), panel.bottom - 60)

    pygame.event.clear() # ignore keys pressed while crashing
    while True:
        for event in pygame.event.get():
            if isQuit(event):
                pygame.quit()
                sys.exit()
            elif event.type == KEYDOWN and event.key == K_r:
                return
        updateDisplay()
        FPSCLOCK.tick(FPS)

def mainGame():
    score = 0
    playerx = int(SCREENWIDTH/5)
    playery = int(SCREENWIDTH/2)
    basex = 0

    # Create 2 pipes for blitting on the screen
    newPipe1 = getRandomPipe()
    newPipe2 = getRandomPipe()

    # my List of upper pipes
    upperPipes = [
        {'x': SCREENWIDTH+200, 'y':newPipe1[0]['y']},
        {'x': SCREENWIDTH+200+(SCREENWIDTH/2), 'y':newPipe2[0]['y']},
    ]
    # my List of lower pipes
    lowerPipes = [
        {'x': SCREENWIDTH+200, 'y':newPipe1[1]['y']},
        {'x': SCREENWIDTH+200+(SCREENWIDTH/2), 'y':newPipe2[1]['y']},
    ]

    pipeVelX = -4

    playerVelY = -9
    playerMaxVelY = 10
    playerMinVelY = -8
    playerAccY = 1

    playerFlapAccv = -8 # velocity while flapping
    playerFlapped = False # It is true only when the bird is flapping


    while True:
        for event in pygame.event.get():
            if isQuit(event):
                pygame.quit()
                sys.exit()
            if isFlap(event):
                if playery > 0:
                    playerVelY = playerFlapAccv
                    playerFlapped = True
                    GAME_SOUNDS['wing'].play()


        crashTest = isCollide(playerx, playery, upperPipes, lowerPipes) # This function will return true if the player is crashed
        if crashTest:
            GAME_SOUNDS['die'].play()
            pygame.time.wait(600) # short pause so you can see the crash
            return score

        #check for score
        playerMidPos = playerx + GAME_SPRITES['player'].get_width()/2
        for pipe in upperPipes:
            pipeMidPos = pipe['x'] + GAME_SPRITES['pipe'][0].get_width()/2
            if pipeMidPos<= playerMidPos < pipeMidPos +4:
                score +=1
                print(f"Your score is {score}") 
                GAME_SOUNDS['point'].play()


        if playerVelY <playerMaxVelY and not playerFlapped:
            playerVelY += playerAccY

        if playerFlapped:
            playerFlapped = False            
        playerHeight = GAME_SPRITES['player'].get_height()
        playery = playery + min(playerVelY, GROUNDY - playery - playerHeight)

        # move pipes to the left
        for upperPipe , lowerPipe in zip(upperPipes, lowerPipes):
            upperPipe['x'] += pipeVelX
            lowerPipe['x'] += pipeVelX

        # Add a new pipe when the first is about to cross the leftmost part of the screen
        if 0<upperPipes[0]['x']<5:
            newpipe = getRandomPipe()
            upperPipes.append(newpipe[0])
            lowerPipes.append(newpipe[1])

        # if the pipe is out of the screen, remove it
        if upperPipes[0]['x'] < -GAME_SPRITES['pipe'][0].get_width():
            upperPipes.pop(0)
            lowerPipes.pop(0)
        
        # Lets blit our sprites now
        SCREEN.blit(GAME_SPRITES['background'], (0, 0))
        for upperPipe, lowerPipe in zip(upperPipes, lowerPipes):
            SCREEN.blit(GAME_SPRITES['pipe'][0], (upperPipe['x'], upperPipe['y']))
            SCREEN.blit(GAME_SPRITES['pipe'][1], (lowerPipe['x'], lowerPipe['y']))

        SCREEN.blit(GAME_SPRITES['base'], (basex, GROUNDY))
        SCREEN.blit(GAME_SPRITES['player'], (playerx, playery))
        myDigits = [int(x) for x in list(str(score))]
        width = 0
        for digit in myDigits:
            width += GAME_SPRITES['numbers'][digit].get_width()
        Xoffset = (SCREENWIDTH - width)/2

        for digit in myDigits:
            SCREEN.blit(GAME_SPRITES['numbers'][digit], (Xoffset, SCREENHEIGHT*0.12))
            Xoffset += GAME_SPRITES['numbers'][digit].get_width()
        updateDisplay()
        FPSCLOCK.tick(FPS)

def isCollide(playerx, playery, upperPipes, lowerPipes):
    player = GAME_SPRITES['player']
    # A box slightly smaller than the bird, so near misses don't count as hits
    bird = player.get_rect(topleft=(playerx, playery)).inflate(-14, -12)

    crashed = playery < 0 or playery + player.get_height() >= GROUNDY
    for image, pipes in zip(GAME_SPRITES['pipe'], (upperPipes, lowerPipes)):
        for pipe in pipes:
            if bird.colliderect(image.get_rect(topleft=(pipe['x'], pipe['y']))):
                crashed = True

    if crashed:
        GAME_SOUNDS['hit'].play()
    return crashed

def getRandomPipe():
    """
    Generate positions of two pipes(one bottom straight and one top rotated ) for blitting on the screen
    """
    pipeHeight = GAME_SPRITES['pipe'][0].get_height()
    offset = SCREENHEIGHT/3
    y2 = offset + random.randrange(0, int(SCREENHEIGHT - GAME_SPRITES['base'].get_height()  - 1.2 *offset))
    pipeX = SCREENWIDTH + 10
    y1 = pipeHeight - y2 + offset
    pipe = [
        {'x': pipeX, 'y': -y1}, #upper Pipe
        {'x': pipeX, 'y': y2} #lower Pipe
    ]
    return pipe






def loadTrimmed(filename):
    """
    Loads an image and cuts off the empty transparent border around it
    """
    image = pygame.image.load(filename).convert_alpha()
    return image.subsurface(image.get_bounding_rect(min_alpha=20)).copy()

def loadDigit(digit):
    """
    Uses 0.png ... 9.png. If one is missing, draws a matching pink number instead
    """
    if os.path.exists(f'{digit}.png'):
        image = loadTrimmed(f'{digit}.png')
    else:
        print(f"{digit}.png not found, drawing that number instead")
        font = pygame.font.Font(None, 90)
        text = font.render(str(digit), True, (238, 133, 179))
        outline = font.render(str(digit), True, (255, 255, 255))
        image = pygame.Surface((text.get_width() + 8, text.get_height() + 8), pygame.SRCALPHA)
        for dx in (0, 4, 8):
            for dy in (0, 4, 8):
                image.blit(outline, (dx, dy))
        image.blit(text, (4, 4))
        image = image.subsurface(image.get_bounding_rect()).copy()
    width = int(image.get_width() * 50 / image.get_height())
    return pygame.transform.smoothscale(image, (width, 50))

def loadPipe():
    """
    pipe.png is too short to reach the ground, so stretch its body (not the top cap)
    """
    image = loadTrimmed(PIPE)
    image = pygame.transform.smoothscale(image, (110, int(image.get_height() * 110 / image.get_width())))
    cap = 40
    pipe = pygame.Surface((110, SCREENHEIGHT), pygame.SRCALPHA)
    body = image.subsurface((0, image.get_height() // 2, 110, 10))
    pipe.blit(pygame.transform.scale(body, (110, SCREENHEIGHT - cap)), (0, cap))
    pipe.blit(image, (0, 0), (0, 0, 110, cap))
    return pipe

def cutSound(filename, start, end):
    """
    Keeps only the part of a sound between start and end (in seconds)
    """
    frequency, size, channels = pygame.mixer.get_init()
    frame = abs(size) // 8 * channels
    raw = pygame.mixer.Sound(filename).get_raw()
    return pygame.mixer.Sound(buffer=raw[int(start * frequency) * frame:int(end * frequency) * frame])


if __name__ == "__main__":
    # This will be the main point from where our game will start
    pygame.mixer.pre_init(44100, -16, 2, 512) # small buffer = less sound delay
    pygame.init() # Initialize all pygame's modules
    FPSCLOCK = pygame.time.Clock()
    pygame.display.set_caption('Flappy Bird by CodeWithHarry')

    # Make the window small enough to fit on your monitor
    scale = min(1, pygame.display.Info().current_h * 0.88 / SCREENHEIGHT)
    WINDOW = pygame.display.set_mode((int(SCREENWIDTH * scale), int(SCREENHEIGHT * scale)))

    GAME_SPRITES['numbers'] = tuple(loadDigit(digit) for digit in range(10))
    GAME_SPRITES['message'] = pygame.transform.smoothscale(
        pygame.image.load('message.png').convert_alpha(), (SCREENWIDTH, SCREENHEIGHT))

    # Stretch the ground across the full width of the screen
    base = loadTrimmed('base.png')
    GAME_SPRITES['base'] = pygame.transform.smoothscale(
        base, (SCREENWIDTH, int(base.get_height() * SCREENWIDTH / base.get_width())))
    GROUNDY = SCREENHEIGHT - GAME_SPRITES['base'].get_height()

    pipe = loadPipe()
    GAME_SPRITES['pipe'] = (pygame.transform.rotate(pipe, 180), pipe)

    # Game sounds
    GAME_SOUNDS['die'] = pygame.mixer.Sound('die.mp3')
    GAME_SOUNDS['hit'] = pygame.mixer.Sound('hit.mp3')
    GAME_SOUNDS['point'] = pygame.mixer.Sound('point.mp3')
    GAME_SOUNDS['swoosh'] = pygame.mixer.Sound('swoosh.mp3')
    GAME_SOUNDS['wing'] = cutSound('wing.mp3', 0.27, 0.6) # the file is 69 seconds long!

    original_bg = pygame.image.load(BACKGROUND).convert()
         
    # Get original background size
    bg_width, bg_height = original_bg.get_size()
    
    # Scale the background height to match SCREENHEIGHT (1126px)
    scaled_bg = pygame.transform.scale(original_bg, (int(bg_width * (SCREENHEIGHT / bg_height)), SCREENHEIGHT))
    # Crop the width to match SCREENWIDTH (625px)
    cropped_bg = scaled_bg.subsurface(pygame.Rect((scaled_bg.get_width() - SCREENWIDTH) // 2, 0, SCREENWIDTH, SCREENHEIGHT))
    GAME_SPRITES['background'] = cropped_bg

    original_bird = loadTrimmed(PLAYER)
    GAME_SPRITES['player'] = pygame.transform.smoothscale(original_bird, (int(original_bird.get_width() * 0.3), int(original_bird.get_height() * 0.3)))

    while True:
        welcomeScreen() # Shows welcome screen to the user until he presses a button
        score = mainGame() # This is the main game function
        gameOverScreen(score) # Waits for R, then the loop goes back to the start screen