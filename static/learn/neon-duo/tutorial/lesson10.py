from enum import Enum, auto
import json
import random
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



class Effects:
    def __init__(self):
        self.stop = 0.0
        self.flash = 0.0
        self.point = (0, 0)
        self.particles = []
        self.shake = 0.0

    def burst(self, point, count, color):
        for _ in range(count):
            velocity = pygame.Vector2(random.randint(55, 175), 0)
            velocity.rotate_ip(random.randrange(360))
            self.particles.append([pygame.Vector2(point), velocity, 0.45, color])

    def hit(self, point):
        self.point = point
        self.stop = 0.06
        self.shake = 0.12
        self.flash = 0.10
        self.burst(point, 16, "#FFC247")

    def update(self, seconds):
        paused = min(self.stop, seconds)
        self.stop -= paused
        self.flash = max(0.0, self.flash - seconds)
        self.shake = max(0.0, self.shake - seconds)
        for particle in self.particles:
            position, velocity, life, color = particle
            velocity.y += 320 * seconds
            position += velocity * seconds
            particle[2] = life - seconds
        self.particles = [p for p in self.particles if p[2] > 0]
        return seconds - paused

    def draw(self, canvas):
        for pos, velocity, life, color in self.particles:
            size = 2 + int(life * 8)
            tail = pos - velocity * 0.07
            pygame.draw.line(canvas, color, tail, pos, 2)
            pygame.draw.rect(canvas, color, (int(pos.x), int(pos.y), size, size))
        if self.flash > 0:
            x, y = self.point
            size = int(150 * self.flash)
            pygame.draw.line(canvas, "white", (x - size, y), (x + size, y), 3)
            pygame.draw.line(canvas, "white", (x, y - size), (x, y + size), 3)


class Scene:
    def __init__(self):
        self.drones = []
        self.remaining = 2
        self.boss = None
        self.duel = Duel()
        self.fx = Effects()
        self.practice = False
        self.play_time = 0.0
        self.firework = 0.0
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


def draw_hud(canvas, scene, player, score, font, small):
    duel = scene.duel
    pygame.draw.rect(canvas, "#071426", (0, 0, 640, 66))
    pygame.draw.line(canvas, "#22D3E6", (0, 65), (639, 65))
    for i in range(3):
        color = "#22D3E6" if i < duel.player_hp else "#26345F"
        pygame.draw.rect(canvas, color, (14 + 42 * i, 39, 38, 10))
    canvas.blit(small.render("P1  /  " + player.state, True, "white"), (14, 13))
    points = font.render(f"{score:05d}", True, "#FFC247")
    canvas.blit(points, points.get_rect(topright=(626, 10)))
    stage = scene.state.name
    if scene.state is SceneState.DRONE_WAVE:
        stage = f"DRONES LEFT   {len(scene.drones) + scene.remaining}"
    elif scene.state is SceneState.BOSS_INTRO:
        stage = "WARNING"
    elif scene.state is SceneState.BOSS_FIGHT:
        stage = duel.move + "  /  " + duel.mode
        for i in range(6):
            color = "#F02D92" if i < duel.hp else "#26345F"
            pygame.draw.rect(canvas, color, (206 + 39 * i, 39, 36, 10))
    title = small.render(stage, True, "#EAF8FF")
    canvas.blit(title, title.get_rect(center=(320, 22)))
    canvas.blit(small.render("R  RESTART", True, "#93B9D6"), (542, 39))


def draw_result(canvas, scene, score, big, font, small):
    won = scene.state is SceneState.CLEAR
    color = "#FFC247" if won else "#FF668A"
    panel = pygame.Rect(153, 88, 334, 242)
    pygame.draw.rect(canvas, "#071426", panel, border_radius=10)
    pygame.draw.rect(canvas, color, panel, 2, border_radius=10)

    def line(text, face, y, ink="#EAF8FF"):
        image = face.render(text, True, ink)
        canvas.blit(image, image.get_rect(center=(320, y)))

    line("BOSS PRACTICE" if scene.practice else "NEON DUO  /  ROOFTOP", small, 114)
    line("CLEAR!" if won else "GAME OVER", big, 158, color)
    line(f"SCORE   {score:05d}", font, 204)
    line(f"TIME   {scene.play_time:.1f}s     HP   {scene.duel.player_hp}/3", small, 238)
    pygame.draw.line(canvas, "#29465F", (180, 264), (460, 264))
    line("R   REPLAY      /      B   PRACTICE", small, 294, "#22D3E6")


class Audio:
    def __init__(self):
        folder = Path(__file__).resolve().parent
        root = folder if (folder / "assets").is_dir() else folder.parent
        self.folder = root / "assets" / "audio"
        self.ready = pygame.mixer.get_init() is not None
        self.muted = False
        self.sounds = {}
        if not self.ready:
            print("Audio unavailable: silent mode")
            return
        for name in ("jump", "slash", "hit", "boom", "warning", "hurt", "clear", "over"):
            try:
                sound = pygame.mixer.Sound(str(self.folder / f"{name}.wav"))
                sound.set_volume(0.9 if name in ("hit", "clear") else 0.48)
                self.sounds[name] = sound
            except (OSError, pygame.error) as error:
                print(name, error)

    def restart(self):
        if not self.ready:
            return
        pygame.mixer.stop()
        try:
            pygame.mixer.music.load(str(self.folder / "rooftop.wav"))
            pygame.mixer.music.set_volume(0 if self.muted else 0.18)
            pygame.mixer.music.play(-1)
        except (OSError, pygame.error) as error:
            print("Music:", error)

    def finish(self, cue):
        if self.ready:
            pygame.mixer.music.stop()
            self.play(cue)

    def pause(self):
        if self.ready:
            pygame.mixer.pause()
            pygame.mixer.music.pause()

    def resume(self):
        if self.ready:
            pygame.mixer.unpause()
            pygame.mixer.music.unpause()

    def toggle(self):
        if self.ready:
            self.muted = not self.muted
            if self.muted:
                pygame.mixer.stop()
            pygame.mixer.music.set_volume(0 if self.muted else 0.18)

    def play(self, name):
        if not self.muted and name in self.sounds:
            self.sounds[name].play()


def new_game(practice=False):
    scene = Scene()
    if practice:
        scene.remaining = 0
        scene.practice = True
        scene.transition(SceneState.BOSS_INTRO)
    return Player(), scene, scene.drones, 0, []


def draw_menu(target, mode, selected, big, font, small):
    if mode == "TITLE":
        target.blit(art["roof"], (0, 0))
        target.blit(art["boss"][0], (417, 132))
        target.blit(art["hero"], (355, 247))
    panel = pygame.Rect(32, 28, 305, 304)
    pygame.draw.rect(target, "#071426", panel, border_radius=12)
    pygame.draw.rect(target, "#22D3E6", panel, 2, border_radius=12)
    target.blit(small.render("01  /  ROOFTOP", True, "#22D3E6"), (58, 50))
    title = "NEON DUO" if mode == "TITLE" else "PAUSED"
    target.blit(big.render(title, True, "white"), (56, 78))
    for i, text in enumerate(MENUS[mode]):
        y = 139 + i * 44
        color = "#EAF8FF"
        if selected == i:
            pygame.draw.rect(target, "#FFC247", (55, y, 258, 36), border_radius=5)
            color = "#071426"
        target.blit(font.render(text, True, color), (69, y + 7))
    tip = "UP / DOWN     ENTER TO SELECT"
    target.blit(small.render(tip, True, "#A9C5DA"), (58, 291))


MENUS = {
    "TITLE": ("START GAME", "BOSS PRACTICE", "QUIT"),
    "PAUSE": ("RESUME", "RESTART", "QUIT"),
}


def main():
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    load_art()
    audio = Audio()
    mode = "TITLE"
    selected = 0
    menu = pygame.Surface(LOGICAL_SIZE)
    pygame.display.set_caption("Neon Duo | 10")
    canvas = pygame.Surface(LOGICAL_SIZE)
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 32)
    small = pygame.font.Font(None, 21)
    big = pygame.font.Font(None, 58)
    player, scene, drones, score, explosions = new_game()
    debug = False
    shake_enabled = True
    world = pygame.Surface(LOGICAL_SIZE)
    skyline = art["roof"].subsurface((0, 0, 640, 254))
    city = pygame.transform.scale(skyline, (650, 254))
    running = True

    while running:
        seconds = min(0.05, clock.tick(60) / 1000)

        # 输入：接收关闭窗口的请求
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break
            pause_key = event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p)
            finished = scene.state in (SceneState.CLEAR, SceneState.GAME_OVER)
            if mode == "PLAY" and pause_key and not finished:
                mode = "PAUSE"
                audio.pause()
                selected = 0
                break
            if mode != "PLAY":
                if event.type != pygame.KEYDOWN:
                    continue
                choices = MENUS[mode]
                if mode == "PAUSE" and pause_key:
                    audio.resume()
                    mode = "PLAY"
                    break
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(choices)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(choices)
                elif event.key == pygame.K_RETURN:
                    action = choices[selected]
                    if action == "QUIT":
                        running = False
                    elif action == "RESUME":
                        audio.resume()
                        mode = "PLAY"
                    else:
                        if mode == "PAUSE":
                            audio.resume()
                        audio.restart()
                        practice = action == "BOSS PRACTICE"
                        player, scene, drones, score, explosions = new_game(practice)
                        mode = "PLAY"
                    break
                continue
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                if scene.state not in (SceneState.CLEAR, SceneState.GAME_OVER):
                    if player.on_ground:
                        audio.play("jump")
                    player.jump()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_j:
                if scene.state not in (SceneState.CLEAR, SceneState.GAME_OVER):
                    if player.attack_time >= ATTACK_TOTAL:
                        audio.play("slash")
                    player.attack()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F1:
                debug = not debug
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_s:
                shake_enabled = not shake_enabled
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                audio.toggle()
            elif event.type == pygame.KEYDOWN and event.key in (pygame.K_b, pygame.K_r):
                audio.restart()
                practice = event.key == pygame.K_b
                player, scene, drones, score, explosions = new_game(practice)

        if not running:
            break
        if mode != "PLAY":
            if mode == "PAUSE":
                menu.blit(canvas, (0, 0))
            draw_menu(menu, mode, selected, big, font, small)
            pygame.transform.scale(menu, WINDOW_SIZE, screen)
            pygame.display.flip()
            continue

        dt = scene.fx.update(seconds)
        if scene.state not in (SceneState.CLEAR, SceneState.GAME_OVER):
            scene.play_time += seconds
        elif scene.state is SceneState.CLEAR:
            scene.firework -= seconds
            if scene.firework <= 0:
                side = 80 if int(scene.elapsed / 0.36) % 2 == 0 else 560
                pos = (side, random.randint(155, 230))
                scene.fx.burst(pos, 40, random.choice(["#22D3E6", "#FFC247", "#F02D92"]))
                scene.firework = 0.24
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
                    audio.play("boom" if drone.hp == 0 else "hit")
                    scene.fx.hit(hitbox.clip(drone.rect).center)
                    player.hit_this_attack.add(drone)
            if drone.hp <= 0:
                score += 10
                explosions.append((drone.rect.center, 0.0))
                drones.remove(drone)

        scene.update(dt)
        if scene.state is SceneState.BOSS_FIGHT:
            duel = scene.duel
            before = (duel.hp, duel.player_hp)
            old_mode = duel.mode
            duel.update(dt, scene.boss, player)
            if old_mode != duel.mode and duel.mode == "TELEGRAPH":
                audio.play("warning")
            if duel.hp < before[0]:
                audio.play("hit")
                scene.fx.hit(player.attack_rect().clip(scene.boss).center)
            if duel.player_hp < before[1]:
                audio.play("hurt")
                scene.fx.hit(player.rect.center)
            if scene.duel.hp <= 0:
                score += 100
                scene.fx.burst(scene.boss.center, 55, "#FF7426")
                scene.transition(SceneState.CLEAR)
                audio.finish("clear")
            elif scene.duel.player_hp <= 0:
                scene.transition(SceneState.GAME_OVER)
                audio.finish("over")

        offset = -int(player.rect.centerx / 64)
        canvas.blit(art["roof"], (0, 0))
        canvas.blit(city, (offset, 0))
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
        if scene.state is SceneState.BOSS_FIGHT:
            scene.duel.draw(canvas, font)
        scene.fx.draw(canvas)
        power = int(scene.fx.shake * 30) if shake_enabled else 0
        dx = random.randint(-power, power)
        dy = random.randint(-power, power)
        world.blit(canvas, (0, 0))
        canvas.fill("#071426")
        canvas.blit(world, (dx, dy))
        pygame.draw.rect(canvas, "#071426", (0, 0, 640, 100))
        draw_hud(canvas, scene, player, score, font, small)
        if scene.state not in (SceneState.CLEAR, SceneState.GAME_OVER):
            hint = small.render("ESC / P   PAUSE", True, "#EAF8FF")
            canvas.blit(hint, (14, 331))
        status = "M OFF" if audio.muted else "M ON"
        if not audio.ready:
            status = "NO MIX"
        canvas.blit(small.render(status, True, "#22D3E6"), (452, 39))
        if scene.state in (SceneState.CLEAR, SceneState.GAME_OVER):
            draw_result(canvas, scene, score, big, font, small)
        pygame.transform.scale(canvas, WINDOW_SIZE, screen)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
