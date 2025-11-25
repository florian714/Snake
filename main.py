import pygame, random

pygame.init()



width, height = 720, 720

screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("jeu")

running = True

background = pygame.image.load("images/background.png")
background = pygame.transform.scale(background, (width, height))

class SnakePart(pygame.sprite.Sprite):
    def __init__(self, xpos, ypos, width, height):
        super().__init__()
        self.image = pygame.image.load("images/vert.png")
        self.image = pygame.transform.scale(self.image, (width, height))
        self.rect = self.image.get_rect()
        self.rect.x = xpos
        self.rect.y = ypos
        self.speed = width
    
    def move(self, direction):
       pass
    
    def get_rect(self):
        return self.rect.x, self.rect.y

class SnakeHead(SnakePart):
    def __init__(self, xpos, ypos, width, height):
        super().__init__(xpos, ypos, width, height)
        self.image = pygame.image.load("images/tete.png")
        self.image = pygame.transform.scale(self.image, (width, height))
        self.images = {
            "RIGHT": self.image,                               # 0°
            "UP": pygame.transform.rotate(self.image, 90),     # 90°
            "LEFT": pygame.transform.rotate(self.image, 180),  # 180°
            "DOWN": pygame.transform.rotate(self.image, -90),  # -90°
        }

    def move(self, direction):
        if direction == "UP":
            self.rect.y -= self.speed
        elif direction == "DOWN":
            self.rect.y += self.speed
        elif direction == "LEFT":
            self.rect.x -= self.speed
        elif direction == "RIGHT":
            self.rect.x += self.speed
    
    def rotation(self, direction):
        if direction in self.images:
            self.image = self.images[direction]

class SnakeBody(SnakePart):
    def __init__(self, xpos, ypos, width, height):
        super().__init__(xpos, ypos, width, height)
    
    def move(self, new_x, new_y):
        self.rect.x = new_x
        self.rect.y = new_y



class Game:
    def __init__(self):
        # width and height of pixels
        self.pixel = width/16

        # all possible pixel positions
        self.pixels = [(i,j) for i in range(16) for j in range(16)]

        # group for the tail of the snake
        self.snake_bodys = pygame.sprite.Group()

        # group for the head of the snake
        self.snake_heads = pygame.sprite.Group()
        self.snake_heads.add(SnakeHead(4*self.pixel, 8*self.pixel, self.pixel, self.pixel))

        self.apples = pygame.sprite.Group()
        self.apples.add(Apple(12*self.pixel, 8*self.pixel, self.pixel, self.pixel))

        self.snake_positions = [part.get_rect() for part in self.snake_heads] + [part.get_rect() for part in self.snake_bodys]

        self.possibles_pixel = [p for p in self.pixels if p not in self.snake_positions]

        self.direction = None

        self.font = pygame.font.SysFont("Comic Sans MS", 20)

        self.score = 0
        self.function_score()

    def direction_setting(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP] and self.direction != "DOWN":
            self.direction = "UP"
        elif keys[pygame.K_DOWN] and self.direction != "UP":
            self.direction = "DOWN"
        elif keys[pygame.K_LEFT] and self.direction != "RIGHT":
            self.direction = "LEFT"
        elif keys[pygame.K_RIGHT] and self.direction != "LEFT":
            self.direction = "RIGHT"

    def display(self, screen):
        self.get_positions()
        self.move_snake()
        for part in self.snake_heads:
            part.move(self.direction)
            part.rotation(self.direction)
        self.eat_apple()
        self.snake_bodys.draw(screen)
        self.snake_heads.draw(screen)
        self.apples.draw(screen)
        self.function_score()
    
    def function_score(self):
        text_score = self.font.render("Score : {}".format(self.score), True, (0, 0, 0))
        screen.blit(text_score, (20, 30))

    def get_positions(self):
        self.snake_positions = [part.get_rect() for part in self.snake_heads] + [part.get_rect() for part in self.snake_bodys]

    def move_snake(self):
        previous_positions = self.snake_positions.copy()
        for index, part in enumerate(self.snake_bodys):
            part.move(previous_positions[index][0], previous_positions[index][1])

    def eat_apple(self):
        for apple in self.apples:
            for snake_head in self.snake_heads:
                if pygame.sprite.collide_rect(apple, snake_head):
                    self.apples.remove(apple)
                    self.possibles_pixel = [p for p in self.pixels if p not in self.snake_positions]
                    i = random.randint(0, len(self.possibles_pixel)-1)
                    self.snake_bodys.add(SnakeBody(self.snake_positions[-1][0], self.snake_positions[-1][1], self.pixel, self.pixel))
                    x, y = self.possibles_pixel[i]
                    self.apples.add(Apple(x*self.pixel,y*self.pixel, width/16, height/16))
                    self.score += 1

    def end_game(self):
        for part in self.snake_bodys:
            for head in self.snake_heads:
                if pygame.sprite.collide_rect(part, head):
                    return False
        for part in self.snake_heads:
            if part.rect.x < 0 or part.rect.x >= width or part.rect.y < 0 or part.rect.y >= height:
                return False
        return True
    
class Apple(pygame.sprite.Sprite):
    def __init__(self, xpos, ypos, width, height):
        super().__init__()
        self.image = pygame.image.load("images/pomme.png")
        self.image = pygame.transform.scale(self.image, (width, height))
        self.rect = self.image.get_rect()
        self.rect.x = xpos
        self.rect.y = ypos


game = Game()
clock = pygame.time.Clock()
while running:

    screen.blit(background, (0, 0))
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    game.direction_setting()
    game.display(screen)
    if not game.end_game():
        game = Game()
    pygame.display.flip()  # Update the display
    clock.tick(15)