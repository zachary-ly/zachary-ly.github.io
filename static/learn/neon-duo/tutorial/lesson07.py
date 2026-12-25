from enum import Enum, auto
import json
from pathlib import Path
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


art = {}


def load_art():
    folder = Path(__file__).resolve().parent
    root = folder if (folder / "assets").is_dir() else folder.parent
    manifest = root / "assets" / "asset_manifest.json"
    files = json.loads(manifest.read_text(encoding="utf-8"))["prototype_files"]

    def image(name):
        return pygame.image.load(str(root / files[name])).convert_alpha()

    sky = pygame.transform.scale(image("background"), (640, 390))
    sky.fill((165, 170, 195), special_flags=pygame.BLEND_RGB_MULT)
    art["roof"] = sky
    art["hero"] = image("player_idle")

    def strip(name, size, count):
        sheet = image(name)
        if sheet.get_size() != (size * count, size):
            raise ValueError(f"{name}: {sheet.get_size()}")
        frames = []
        for i in range(count):
            frames.append(sheet.subsurface((i * size, 0, size, size)))
        return frames

    art["idle"] = strip("player_idle_strip", 64, 6)
    art["run"] = strip("player_run_strip", 64, 8)
    art["attack"] = strip("player_attack_strip", 64, 6)
    art["hurt"] = strip("player_hurt_strip", 64, 3)
    art["fly"] = [pygame.transform.scale(f, (64, 64))
                  for f in strip("drone_fly_strip", 48, 4)]
    art["burst"] = strip("explosion_strip", 64, 8)
    art["slash"] = strip("slash_strip", 96, 6)
    art["boss"] = strip("boss_idle_strip", 176, 6)
    art["slam"] = strip("boss_slam_strip", 176, 8)


class SceneState(Enum):
    INTRO = auto()
    DRONE_WAVE = auto()
    BOSS_INTRO = auto()
    BOSS_FIGHT = auto()
    CLEAR = auto()
    GAME_OVER = auto()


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
        self.anim_time = 0.0
        self.hurt_time = 0.0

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
        previous = self.state
        self.hurt_time = max(0.0, self.hurt_time - dt)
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

        self.anim_time = self.anim_time + dt if self.state == previous else 0.0

    def attack_rect(self):
        if not (HIT_START <= self.attack_time < HIT_END):
            return None
        x = self.rect.right if self.facing == 1 else self.rect.left - 38
        return pygame.Rect(x, self.rect.y + 8, 38, 32)

    def draw(self, target, debug):
        if self.hurt_time > 0:
            index = min(2, int((0.25 - self.hurt_time) * 12))
            frame = art["hurt"][index]
        elif self.attack_time < ATTACK_TOTAL:
            frame = art["attack"][min(5, int(self.attack_time * 18))]
        elif self.state == "RUN":
            frame = art["run"][int(self.anim_time * 12) % 8]
        elif self.on_ground:
            frame = art["idle"][int(self.anim_time * 8) % 6]
        else:
            frame = art["hero"]
        if self.facing == -1:
            frame = pygame.transform.flip(frame, True, False)
        feet = (self.rect.centerx, self.rect.bottom + 3)
        target.blit(frame, frame.get_rect(midbottom=feet))
        if debug:
            pygame.draw.rect(target, "#22D3E6", self.rect, 1)
        box = self.attack_rect()
        if self.attack_time < ATTACK_TOTAL:
            arc = art["slash"][min(5, int(self.attack_time * 18))]
            if self.facing == -1:
                arc = pygame.transform.flip(arc, True, False)
            center = (self.rect.centerx + self.facing * 24, self.rect.centery)
            target.blit(arc, arc.get_rect(center=center))
        if debug and box is not None:
            pygame.draw.rect(target, "#FFC247", box, 2)


class Drone:
    def __init__(self):
        self.rect = pygame.Rect(LOGICAL_SIZE[0], 270, 36, 24)
        self.x = float(self.rect.x)
        self.hp = 2
        self.age = 0.0

    def update(self, dt, player):
        self.age += dt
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
        frame = art["fly"][int(self.age * 10) % 4]
        target.blit(frame, frame.get_rect(center=self.rect.center))
        for i in range(self.hp):
            x = self.rect.left + i * 19
            pygame.draw.rect(target, "#22D3E6", (x, self.rect.top - 8, 17, 4))
        if debug:
            pygame.draw.rect(target, "#F02D92", self.rect, 1)


class Duel:
    def __init__(self):
        self.hp = 6
        self.player_hp = 3
        self.mode = "IDLE"
        self.timer = 1.0
        self.move = "SHOT"
        self.zone = None
        self.bullet = None
        self.hit_player = False

    def update(self, dt, body, player):
        if player.rect.right > body.left:
            player.rect.right = body.left
            player.x = float(player.rect.x)

        self.timer -= dt
        if self.timer <= 0:
            if self.mode == "IDLE":
                self.mode = "TELEGRAPH"
                self.timer = 0.6
                self.hit_player = False
                if self.move == "SLAM":
                    self.zone = pygame.Rect(body.left - 100, GROUND_Y - 28, 100, 28)
                else:
                    self.zone = pygame.Rect(0, GROUND_Y - 30, body.left, 14)
            elif self.mode == "TELEGRAPH":
                self.mode = "ATTACK"
                self.timer = 0.18
                if self.move == "SHOT":
                    self.bullet = float(body.left - 14)
            elif self.mode == "ATTACK":
                self.mode = "RECOVER"
                self.timer = 1.0
            else:
                self.move = "SLAM" if self.move == "SHOT" else "SHOT"
                self.mode = "IDLE"
                self.timer = 0.5 if self.hp <= 2 else 1.0


        if self.bullet is not None:
            self.bullet -= 240 * dt
            if self.bullet < -14:
                self.bullet = None

        box = self.damage_box()
        if box is not None and not self.hit_player and box.colliderect(player.rect):
            self.player_hp -= 1
            player.hurt_time = 0.25
            self.hit_player = True
            self.bullet = None

        blade = player.attack_rect()
        if blade is not None and blade.colliderect(body):
            if self not in player.hit_this_attack:
                self.hp -= 1
                player.hit_this_attack.add(self)


    def damage_box(self):
        if self.bullet is not None:
            return pygame.Rect(round(self.bullet), GROUND_Y - 30, 14, 14)
        if self.move == "SLAM" and self.mode == "ATTACK":
            return self.zone
        return None


    def draw(self, canvas, font):
        if self.mode == "TELEGRAPH":
            pygame.draw.rect(canvas, "#FF526B", self.zone, 2)
        box = self.damage_box()
        if box is not None:
            pygame.draw.rect(canvas, "#FF7426", box)
        for x, hp, total, color in [(12, self.player_hp, 3, "#22D3E6"),
                                     (472, self.hp, 6, "#F02D92")]:
            pygame.draw.rect(canvas, "#26345F", (x, 48, 150, 10))
            pygame.draw.rect(canvas, color, (x, 48, 150 * hp // total, 10))
        label = font.render(self.move + " / " + self.mode, True, "#FFC247")
        canvas.blit(label, label.get_rect(center=(320, 84)))


class Scene:
    def __init__(self):
        self.drones = []
        self.remaining = 2
        self.boss = None
        self.duel = Duel()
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

    def draw_boss(self, target, debug):
        if self.boss is None or self.state is SceneState.CLEAR:
            return
        if self.duel.move == "SLAM" and self.duel.mode == "ATTACK":
            progress = 1 - self.duel.timer / 0.18
            frame = art["slam"][min(7, int(progress * 8))]
        else:
            frame = art["boss"][int(self.elapsed * 8) % 6]
        target.blit(frame, frame.get_rect(midbottom=self.boss.midbottom))
        if debug:
            pygame.draw.rect(target, "#F02D92", self.boss, 1)


def main():
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    load_art()
    pygame.display.set_caption("Neon Duo | 07")
    canvas = pygame.Surface(LOGICAL_SIZE)
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 32)
    player = Player()
    scene = Scene()
    drones = scene.drones
    score = 0
    explosions = []
    debug = False
    running = True

    while running:
        dt = clock.tick(60) / 1000

        # 输入：接收关闭窗口的请求
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                if scene.state not in (SceneState.CLEAR, SceneState.GAME_OVER):
                    player.jump()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_j:
                if scene.state not in (SceneState.CLEAR, SceneState.GAME_OVER):
                    player.attack()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F1:
                debug = not debug
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_b:
                player = Player()
                scene = Scene()
                drones = scene.drones
                scene.remaining = 0
                scene.transition(SceneState.BOSS_INTRO)
                score = 0
                explosions = []
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                player = Player()
                scene = Scene()
                drones = scene.drones
                score = 0
                explosions = []

        if scene.state not in (SceneState.CLEAR, SceneState.GAME_OVER):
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
        if scene.state is SceneState.BOSS_FIGHT:
            scene.duel.update(dt, scene.boss, player)
            if scene.duel.hp <= 0:
                scene.transition(SceneState.CLEAR)
            elif scene.duel.player_hp <= 0:
                scene.transition(SceneState.GAME_OVER)

        canvas.blit(art["roof"], (0, 0))
        pygame.draw.rect(canvas, "#071426", (0, 0, 640, 100))
        if debug:
            pygame.draw.line(canvas, "#FFC247", (0, GROUND_Y), (639, GROUND_Y))
        scene.draw_boss(canvas, debug)
        player.draw(canvas, debug)
        for drone in drones:
            drone.draw(canvas, debug)
        for pos, age in explosions:
            radius = 6 + int(age * 90)
            frame = art["burst"][min(7, int(age * 20))]
            canvas.blit(frame, frame.get_rect(center=pos))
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
            scene.duel.draw(canvas, font)
        elif scene.state in (SceneState.CLEAR, SceneState.GAME_OVER):
            message = font.render("R : REPLAY    B : BOSS", True, "#FFC247")
            canvas.blit(message, message.get_rect(center=(320, 90)))
        pygame.transform.scale(canvas, WINDOW_SIZE, screen)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
