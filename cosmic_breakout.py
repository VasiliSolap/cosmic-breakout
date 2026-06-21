"""
Cosmic Breakout
Author: Vasili Solap

A Breakout-style arcade game with a cosmic theme.
Built with Pygame.

Controls:
  Mouse  — move paddle
  R      — restart after game over / win
  Q      — quit
"""

import pygame
import pygame.freetype
import random
import sys

# ---------- CONSTANTS ----------

CANVAS_WIDTH = 400
CANVAS_HEIGHT = 600
FPS = 120

# Colors
SKY_COLOR    = (10, 10, 42)
STAR_COLOR   = (255, 255, 255)
PADDLE_COLOR = (70, 130, 255)
BALL_COLOR   = (255, 255, 255)
TEXT_COLOR   = (255, 255, 255)
WIN_COLOR    = (0, 212, 170)
LOSE_COLOR   = (255, 100, 100)

BRICK_COLORS = [
    (255, 80,  80),   # red
    (255, 160, 50),   # orange
    (255, 230, 50),   # yellow
    (80,  210, 100),  # green
    (80,  140, 255),  # blue
    (180, 100, 255),  # purple
]

# Stars
NUM_STARS  = 60
STAR_SIZE  = 2

# Bricks
BRICK_ROWS    = 8
BRICK_COLS    = 10
BRICK_SPACING = 5
BRICK_HEIGHT  = 12
BRICK_WIDTH   = (CANVAS_WIDTH - (BRICK_COLS + 1) * BRICK_SPACING) / BRICK_COLS
BRICK_TOP_OFFSET = 50

ROW_POINTS = [5, 10, 20, 30, 40, 50, 60]

# Paddle
PADDLE_WIDTH  = 75
PADDLE_HEIGHT = 15
PADDLE_OFFSET = 40

# Ball
BALL_RADIUS       = 10
INITIAL_Y_VELOCITY = 4
MAX_X_VELOCITY     = 5

# Game
NUM_LIVES = 3


# ---------- HELPERS ----------

def get_row_points(row):
    if row < len(ROW_POINTS):
        return ROW_POINTS[row]
    return ROW_POINTS[-1]


def make_stars():
    return [
        (random.randint(0, CANVAS_WIDTH),
         random.randint(0, CANVAS_HEIGHT),
         random.uniform(0.3, 1.0))
        for _ in range(NUM_STARS)
    ]


def make_bricks():
    bricks = []
    for row in range(BRICK_ROWS):
        points = get_row_points(row)
        for col in range(BRICK_COLS):
            color = BRICK_COLORS[(row + col) % len(BRICK_COLORS)]
            x = int(BRICK_SPACING + col * (BRICK_WIDTH + BRICK_SPACING))
            y = int(BRICK_TOP_OFFSET + row * (BRICK_HEIGHT + BRICK_SPACING))
            w = int(BRICK_WIDTH)
            rect = pygame.Rect(x, y, w, BRICK_HEIGHT)
            bricks.append({"rect": rect, "color": color, "points": points})
    return bricks


def get_random_dx():
    dx = random.randint(2, MAX_X_VELOCITY)
    return dx if random.random() > 0.5 else -dx


# ---------- DRAW ----------

def draw_background(surface, stars):
    surface.fill(SKY_COLOR)
    for x, y, brightness in stars:
        alpha = int(brightness * 200)
        color = (alpha, alpha, alpha)
        pygame.draw.circle(surface, color, (x, y), STAR_SIZE // 2)


def draw_bricks(surface, bricks):
    for brick in bricks:
        pygame.draw.rect(surface, brick["color"], brick["rect"])
        # subtle dark border
        pygame.draw.rect(surface, (0, 0, 0), brick["rect"], 1)


def draw_paddle(surface, paddle_rect):
    pygame.draw.rect(surface, PADDLE_COLOR, paddle_rect, border_radius=6)


def draw_ball(surface, ball_rect):
    center = ball_rect.center
    pygame.draw.circle(surface, BALL_COLOR, center, BALL_RADIUS)


def draw_hud(surface, font, score, lives):
    font.render_to(surface, (10, 6), f"Score: {score}", TEXT_COLOR)
    lives_surf, lives_rect = font.render(f"Lives: {lives}", TEXT_COLOR)
    surface.blit(lives_surf, (CANVAS_WIDTH - lives_rect.width - 10, 6))


def draw_message(surface, big_font, small_font, text, color):
    msg_surf, msg_rect = big_font.render(text, color)
    sub_surf, sub_rect = small_font.render("Press R to restart  |  Q to quit", (150, 150, 150))
    surface.blit(msg_surf, (CANVAS_WIDTH // 2 - msg_rect.width // 2,
                             CANVAS_HEIGHT // 2 - msg_rect.height // 2))
    surface.blit(sub_surf, (CANVAS_WIDTH // 2 - sub_rect.width // 2,
                             CANVAS_HEIGHT // 2 + msg_rect.height // 2 + 10))


# ---------- GAME STATE ----------

class Game:
    def __init__(self):
        self.reset()

    def reset(self):
        self.stars   = make_stars()
        self.bricks  = make_bricks()

        self.paddle  = pygame.Rect(
            CANVAS_WIDTH // 2 - PADDLE_WIDTH // 2,
            CANVAS_HEIGHT - PADDLE_OFFSET - PADDLE_HEIGHT,
            PADDLE_WIDTH, PADDLE_HEIGHT
        )
        self.ball = pygame.Rect(
            CANVAS_WIDTH // 2 - BALL_RADIUS,
            CANVAS_HEIGHT // 2 - BALL_RADIUS,
            BALL_RADIUS * 2, BALL_RADIUS * 2
        )
        self.dx    = get_random_dx()
        self.dy    = INITIAL_Y_VELOCITY
        self.score = 0
        self.lives = NUM_LIVES
        self.state = "playing"   # playing | win | lose

    def update(self):
        if self.state != "playing":
            return

        # Move paddle with mouse
        mouse_x = pygame.mouse.get_pos()[0]
        paddle_x = mouse_x - PADDLE_WIDTH // 2
        paddle_x = max(0, min(CANVAS_WIDTH - PADDLE_WIDTH, paddle_x))
        self.paddle.x = paddle_x

        # Move ball
        self.ball.x += self.dx
        self.ball.y += self.dy

        # Wall bounces
        if self.ball.left <= 0 or self.ball.right >= CANVAS_WIDTH:
            self.dx = -self.dx
        if self.ball.top <= 0:
            self.dy = -self.dy

        # Ball fell below canvas
        if self.ball.top > CANVAS_HEIGHT:
            self.lives -= 1
            if self.lives <= 0:
                self.state = "lose"
            else:
                self.ball.center = (CANVAS_WIDTH // 2, CANVAS_HEIGHT // 2)
                self.dx = get_random_dx()
                self.dy = INITIAL_Y_VELOCITY

        # Paddle collision
        if self.ball.colliderect(self.paddle) and self.dy > 0:
            self.dy = -self.dy

        # Brick collisions
        for brick in self.bricks[:]:
            if self.ball.colliderect(brick["rect"]):
                self.bricks.remove(brick)
                self.dy = -self.dy
                self.score += brick["points"]
                break

        # Win condition
        if not self.bricks:
            self.state = "win"


# ---------- MAIN ----------

def main():
    pygame.init()
    screen = pygame.display.set_mode((CANVAS_WIDTH, CANVAS_HEIGHT))
    pygame.display.set_caption("Cosmic Breakout")
    pygame.mouse.set_visible(False)

    clock     = pygame.time.Clock()
    font      = pygame.freetype.SysFont("Arial", 14)
    big_font  = pygame.freetype.SysFont("Arial", 36, bold=True)
    small_font = pygame.freetype.SysFont("Arial", 18)

    game = Game()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_r:
                    game.reset()

        game.update()

        # Draw
        draw_background(screen, game.stars)
        draw_bricks(screen, game.bricks)
        draw_paddle(screen, game.paddle)
        draw_ball(screen, game.ball)
        draw_hud(screen, font, game.score, game.lives)

        if game.state == "win":
            draw_message(screen, big_font, small_font, "You Win!", WIN_COLOR)
        elif game.state == "lose":
            draw_message(screen, big_font, small_font, "Game Over", LOSE_COLOR)

        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
