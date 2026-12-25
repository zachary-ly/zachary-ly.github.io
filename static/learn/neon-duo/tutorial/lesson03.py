import pygame

WINDOW_SIZE = (1280, 720)
LOGICAL_SIZE = (640, 360)
GROUND_Y = 308
GRAVITY = 900
JUMP_SPEED = -360
ATTACK_TOTAL = 0.34
HIT_START, HIT_END = 0.10, 0.22
ATTACK_RATE = 1.0


class Player:
    def __init__(self):
        self.rect = pygame.Rect(80, 260, 28, 48)
        self.x = float(self.rect.x)
        self.speed = 150
        self.y = float(self.rect.y)
        self.velocity_y = 0.0
        self.on_ground = self.rect.bottom == GROUND_Y
        self.state = "IDLE"
        self.facing = 1
        self.attack_time = ATTACK_TOTAL

    def jump(self):
        if self.on_ground:
            self.velocity_y = JUMP_SPEED
            self.on_ground = False

    def attack(self):
        if self.attack_time >= ATTACK_TOTAL:
            self.attack_time = 0.0

    def update(self, dt):
        self.attack_time = min(ATTACK_TOTAL, self.attack_time + dt * ATTACK_RATE)
        keys = pygame.key.get_pressed()
        direction = keys[pygame.K_d] - keys[pygame.K_a]
        if direction != 0:
            self.facing = direction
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

        if self.attack_time < HIT_START:
            self.state = "WINDUP"
        elif self.attack_time < HIT_END:
            self.state = "SLASH"
        elif self.attack_time < ATTACK_TOTAL:
            self.state = "RECOVER"

    def attack_rect(self):
        if not (HIT_START <= self.attack_time < HIT_END):
            return None
        x = self.rect.right if self.facing == 1 else self.rect.left - 38
        return pygame.Rect(x, self.rect.y + 8, 38, 32)

    def draw(self, target, debug):
        pygame.draw.rect(target, "#22D3E6", self.rect)
        eye_x = self.rect.centerx + self.facing * 8
        pygame.draw.circle(target, "#071426", (eye_x, self.rect.y + 10), 3)
        box = self.attack_rect()
        if self.attack_time < ATTACK_TOTAL:
            start = self.rect.center
            if self.attack_time < HIT_START:
                dx, dy = 12, -42
            elif self.attack_time < HIT_END:
                dx, dy = 47, -6
            else:
                dx, dy = 25, 20
            end = (start[0] + self.facing * dx, start[1] + dy)
            pygame.draw.line(target, "#EAF8FF", start, end, 3)
        if debug and box is not None:
            pygame.draw.rect(target, "#FFC247", box, 2)


def main():
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Neon Duo | 03")
    canvas = pygame.Surface(LOGICAL_SIZE)
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 32)
    player = Player()
    debug = True
    running = True

    while running:
        dt = clock.tick(60) / 1000

        # 输入：接收关闭窗口的请求
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                player.jump()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_j:
                player.attack()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F1:
                debug = not debug

        player.update(dt)

        canvas.fill("#071426")
        pygame.draw.line(canvas, "#FFC247", (0, GROUND_Y), (639, GROUND_Y))
        player.draw(canvas, debug)
        label = font.render(player.state, True, "#EAF8FF")
        canvas.blit(label, (12, 10))
        pygame.transform.scale(canvas, WINDOW_SIZE, screen)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
