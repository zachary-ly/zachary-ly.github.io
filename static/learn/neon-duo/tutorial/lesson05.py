from enum import Enum, auto
import pygame

WINDOW_SIZE = (1280, 720)
LOGICAL_SIZE = (640, 360)
GROUND_Y = 308
GRAVITY = 900
JUMP_SPEED = -360
ATTACK_TOTAL = 0.34
HIT_START, HIT_END = 0.10, 0.22
ATTACK_RATE = 1.0
INTRO_TIME = 1.5
LAND_TIME = 1.5


class SceneState(Enum):
    INTRO = auto()
    DRONE_WAVE = auto()
    BOSS_INTRO = auto()
    BOSS_FIGHT = auto()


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
        self.hit_this_attack = set()

    def jump(self):
        if self.on_ground:
            self.velocity_y = JUMP_SPEED
            self.on_ground = False

    def attack(self):
        if self.attack_time >= ATTACK_TOTAL:
            self.attack_time = 0.0
            self.hit_this_attack.clear()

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


class Drone:
    def __init__(self):
        self.rect = pygame.Rect(LOGICAL_SIZE[0], 270, 36, 24)
        self.x = float(self.rect.x)
        self.hp = 2

    def update(self, dt, player):
        side = 1 if self.rect.centerx >= player.rect.centerx else -1
        if player.rect.centerx < 64:
            side = 1
        elif player.rect.centerx > LOGICAL_SIZE[0] - 64:
            side = -1
        goal = player.rect.centerx + side * 46 - self.rect.width / 2
        step = 180 * dt
        self.x += max(-step, min(step, goal - self.x))
        self.rect.x = round(self.x)

    def draw(self, target, debug):
        pygame.draw.ellipse(target, "#EAF8FF", self.rect)
        pygame.draw.circle(target, "#F02D92", self.rect.center, 7)
        for i in range(self.hp):
            x = self.rect.left + i * 19
            pygame.draw.rect(target, "#22D3E6", (x, self.rect.top - 8, 17, 4))
        if debug:
            pygame.draw.rect(target, "#F02D92", self.rect, 1)


class Scene:
    def __init__(self):
        self.drones = []
        self.remaining = 2
        self.boss = None
        self.transition(SceneState.INTRO)

    def transition(self, state):
        self.state = state
        self.elapsed = 0.0
        if state is SceneState.DRONE_WAVE:
            self.send_drone()
        elif state is SceneState.BOSS_INTRO:
            self.boss = pygame.Rect(464, -116, 128, 116)

    def send_drone(self):
        self.drones.append(Drone())
        self.remaining -= 1

    def update(self, dt):
        self.elapsed += dt
        if self.state is SceneState.INTRO:
            if self.elapsed >= INTRO_TIME:
                self.transition(SceneState.DRONE_WAVE)
        elif self.state is SceneState.DRONE_WAVE:
            if not self.drones:
                if self.remaining > 0:
                    self.send_drone()
                else:
                    self.transition(SceneState.BOSS_INTRO)
        elif self.state is SceneState.BOSS_INTRO:
            progress = min(1.0, self.elapsed / LAND_TIME)
            self.boss.bottom = round(GROUND_Y * progress ** 2)
            if progress >= 1.0:
                self.transition(SceneState.BOSS_FIGHT)

    def draw_boss(self, target):
        if self.boss is None:
            return
        pygame.draw.rect(target, "#B65320", self.boss, border_radius=10)
        pygame.draw.rect(target, "#26345F", self.boss.inflate(-24, -32))
        pygame.draw.circle(target, "#22D3E6", self.boss.center, 17)


def main():
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Neon Duo | 05")
    canvas = pygame.Surface(LOGICAL_SIZE)
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 32)
    player = Player()
    scene = Scene()
    drones = scene.drones
    score = 0
    explosions = []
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
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                player = Player()
                scene = Scene()
                drones = scene.drones
                score = 0
                explosions = []

        player.update(dt)
        explosions = [(pos, age + dt) for pos, age in explosions
                      if age + dt < 0.4]
        hitbox = player.attack_rect()
        for drone in drones.copy():
            drone.update(dt, player)
            if hitbox is not None and hitbox.colliderect(drone.rect):
                if drone not in player.hit_this_attack:
                    drone.hp -= 1
                    player.hit_this_attack.add(drone)
            if drone.hp <= 0:
                score += 10
                explosions.append((drone.rect.center, 0.0))
                drones.remove(drone)

        scene.update(dt)

        canvas.fill("#071426")
        pygame.draw.line(canvas, "#FFC247", (0, GROUND_Y), (639, GROUND_Y))
        scene.draw_boss(canvas)
        player.draw(canvas, debug)
        for drone in drones:
            drone.draw(canvas, debug)
        for pos, age in explosions:
            radius = 6 + int(age * 90)
            pygame.draw.circle(canvas, "#FF7426", pos, radius, 3)
            pygame.draw.circle(canvas, "#FFC247", pos, radius // 2, 2)
            bonus = font.render("+10", True, "#EAF8FF")
            canvas.blit(bonus, (pos[0] - 16, pos[1] - radius - 22))
        label = font.render(player.state, True, "#EAF8FF")
        canvas.blit(label, (12, 10))
        points = font.render(f"SCORE {score}", True, "#FFC247")
        canvas.blit(points, (480, 10))
        phase = font.render(scene.state.name, True, "#22D3E6")
        canvas.blit(phase, (210, 10))
        if scene.state is SceneState.DRONE_WAVE:
            count = len(drones) + scene.remaining
            text = font.render(f"LEFT {count}", True, "#EAF8FF")
            canvas.blit(text, (264, 42))
        elif scene.state is SceneState.BOSS_INTRO:
            canvas.blit(font.render("WARNING", True, "#FFC247"), (260, 42))
        elif scene.state is SceneState.BOSS_FIGHT:
            canvas.blit(font.render("R : REPLAY", True, "#EAF8FF"), (260, 42))
        pygame.transform.scale(canvas, WINDOW_SIZE, screen)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
