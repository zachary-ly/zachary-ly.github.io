import pygame

WINDOW_SIZE = (1280, 720)
LOGICAL_SIZE = (640, 360)


class Player:
    def __init__(self):
        self.rect = pygame.Rect(80, 260, 28, 48)
        self.x = float(self.rect.x)
        self.speed = 150

    def update(self, dt):
        keys = pygame.key.get_pressed()
        direction = keys[pygame.K_d] - keys[pygame.K_a]
        self.x += direction * self.speed * dt
        max_x = LOGICAL_SIZE[0] - self.rect.width
        self.x = max(0, min(self.x, max_x))
        self.rect.x = round(self.x)

    def draw(self, target):
        pygame.draw.rect(target, "#22D3E6", self.rect)


def main():
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Neon Duo | 01")
    canvas = pygame.Surface(LOGICAL_SIZE)
    clock = pygame.time.Clock()
    player = Player()
    running = True

    while running:
        dt = clock.tick(60) / 1000

        # 输入：接收关闭窗口的请求
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        player.update(dt)

        canvas.fill("#071426")
        player.draw(canvas)
        pygame.transform.scale(canvas, WINDOW_SIZE, screen)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
