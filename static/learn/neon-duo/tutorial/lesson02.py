import pygame

WINDOW_SIZE = (1280, 720)
LOGICAL_SIZE = (640, 360)
GROUND_Y = 308
GRAVITY = 900
JUMP_SPEED = -360


class Player:
    def __init__(self):
        self.rect = pygame.Rect(80, 260, 28, 48)
        self.x = float(self.rect.x)
        self.speed = 150
        self.y = float(self.rect.y)
        self.velocity_y = 0.0
        self.on_ground = self.rect.bottom == GROUND_Y
        self.state = "IDLE"

    def jump(self):
        if self.on_ground:
            self.velocity_y = JUMP_SPEED
            self.on_ground = False

    def update(self, dt):
        keys = pygame.key.get_pressed()
        direction = keys[pygame.K_d] - keys[pygame.K_a]
        self.x += direction * self.speed * dt
        max_x = LOGICAL_SIZE[0] - self.rect.width
        self.x = max(0, min(self.x, max_x))
        self.rect.x = round(self.x)

        if not self.on_ground:
            self.velocity_y += GRAVITY * dt
            self.y += self.velocity_y * dt
            if self.y + self.rect.height >= GROUND_Y:
                self.y = GROUND_Y - self.rect.height
                self.velocity_y = 0.0
                self.on_ground = True
            self.rect.y = round(self.y)

        if not self.on_ground:
            self.state = "JUMP" if self.velocity_y < 0 else "FALL"
        elif direction != 0:
            self.state = "RUN"
        else:
            self.state = "IDLE"

    def draw(self, target):
        pygame.draw.rect(target, "#22D3E6", self.rect)


def main():
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Neon Duo | 02")
    canvas = pygame.Surface(LOGICAL_SIZE)
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 32)
    player = Player()
    running = True

    while running:
        dt = clock.tick(60) / 1000

        # 输入：接收关闭窗口的请求
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                player.jump()

        player.update(dt)

        canvas.fill("#071426")
        pygame.draw.line(canvas, "#FFC247", (0, GROUND_Y), (639, GROUND_Y))
        player.draw(canvas)
        label = font.render(player.state, True, "#EAF8FF")
        canvas.blit(label, (12, 10))
        pygame.transform.scale(canvas, WINDOW_SIZE, screen)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
