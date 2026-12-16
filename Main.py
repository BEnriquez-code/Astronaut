import pygame
import random
import math
from pygame import mixer
from abc import ABC, abstractmethod
from scoreboard import load_scores, save_scores

pygame.init()

# === Screen setup ===
screen_width = 800
screen_height = 600
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Astronaut")

# === Variables for scoring input
user_text = ""
score_saved = False
high_scores = []
MAX_CHARS_NAME = 10
# === Load assets ===
icon = pygame.image.load('Assets/main_image.png')
pygame.display.set_icon(icon)
background = pygame.image.load('Assets/pixil-frame-0.png')

explosion_frames = [
    pygame.image.load("Assets/Animations/pixil-layer-2.png"),
    pygame.image.load("Assets/Animations/pixil-layer-1.png"),
    pygame.image.load("Assets/Animations/pixil-layer-0.png")
]

spawn_frames = [
    pygame.image.load("Assets/Animations/pixil-frame-0 (3).png"),
    pygame.image.load("Assets/Animations/pixil-frame-0 (2).png"),
    pygame.image.load("Assets/Animations/pixil-frame-0 (1).png")
]

mixer.music.load("Assets/Audio/background.wav")
mixer.music.play(-1)

playerImg_right = pygame.image.load("Assets/Actors/pixil-frame-1 (gun).png")
playerImg_left = pygame.transform.flip(playerImg_right, True, False)

enemyImg = pygame.image.load("Assets/Actors/ailenpxl-drawing.png")
fly_enemyImg = pygame.image.load("Assets/Actors/pixil-frame-0 (flying).png")
boss_frames = [
    pygame.image.load("Assets/Animations/pixil-frame-1 (boss).png"),
    pygame.image.load("Assets/Animations/pixil-frame-2 (boss).png"),
    pygame.image.load("Assets/Animations/pixil-frame-3 (boss).png"),
    pygame.image.load("Assets/Animations/pixil-frame-4 (boss).png")
]

bullet_frames = [
    pygame.image.load("Assets/Animations/pixil-frame-2 (bullet).png"),
    pygame.image.load("Assets/Animations/pixilart-drawing (4).png")
]

Enemy_bullet_frames = [
    pygame.image.load("Assets/Animations/pixil-frame-enemy (1).png"),
    pygame.image.load("Assets/Animations/pixil-frame-enemy (2).png")
]

enemy_bullet_img = pygame.image.load("Assets/Actors/bullet.png")

# === Game constants ===
gravity = 0.1
jump_strength = -6.5
bullet_speed = 2.5
enemy_bullet_speed = 1.15
shot_cooldown = 360  # ms
fly_shoot_cooldown = 800
boss_shoot_cooldown = 1500
boss_health = 15

# === Game variables ===
score_value = 0
game_over = False
wave_stage = "ground"
ground_kills = 0
flying_kills = 0
ground_kill_threshold = 10
flying_kill_threshold = 10
spawn_timer = 0
fly_spawn_timer = 0

font = pygame.font.Font("freesansbold.ttf", 32)
over_font = pygame.font.Font("freesansbold.ttf", 64)
textX, textY = 10, 10


#==== CLASSES ====
class GameObject(ABC):
    def __init__(self, x, y, image=None):
        self.x = x
        self.y = y
        self.image = image

    @abstractmethod
    def update(self, *args):
        pass

    @abstractmethod
    def draw(self, game_screen):
        pass

    def get_rect(self):
        if self.image:
            return pygame.Rect(
                self.x,
                self.y,
                self.image.get_width(),
                self.image.get_height()
            )
        return pygame.Rect(self.x, self.y, 0,0)

class Player(GameObject):
    def __init__(self, x, y, img_right):
        super().__init__(x, y, img_right)
        self.vel_x = 0
        self.vel_y = 0
        self.on_ground = True

        self.img_right = img_right
        self.img_left = pygame.transform.flip(img_right, True, False)
        self.image = self.img_right

    def update(self, keys):
        #left right movement
        if keys[pygame.K_a]:
            self.vel_x = -3
            self.image = self.img_left
        elif keys[pygame.K_d]:
            self.vel_x = 3
            self.image = self.img_right
        else:
            self.vel_x = 0
        #apply gravity
        self.vel_y += gravity
        #update positions
        self.x += self.vel_x
        self.y += self.vel_y

        #Ground collision
        if self.y >= 293:
            self.y = 293
            self.vel_y = 0
            self.on_ground = True
        #Keep inside screen horizontally
        self.x = max(0, min(self.x, 730))

    def jump(self):
        if self.on_ground:
            self.vel_y = jump_strength
            self.on_ground = False

    def draw(self, game_screen):
        game_screen.blit(self.image, (self.x, self.y))


class Enemy(GameObject, ABC):
    def __init__(self, x, y, image):
        super().__init__(x, y, image)
    @abstractmethod
    def draw(self, game_screen):
        pass
    @abstractmethod
    def update(self, *args):
        pass
    def is_hit(self, bullet):
        return self.get_rect().colliderect(bullet.get_rect())

class GroundEnemy(Enemy):
    def __init__(self, x, y, dx):
        super().__init__(x, y, enemyImg)
        self.dx = dx

    def draw(self, game_screen):
        game_screen.blit(self.image, (self.x, self.y))

    def update(self):
        self.x += self.dx

class Bullet(GameObject):
    def __init__(self, x, y, dx, dy, frames, speed, anim_speed=100):
        super().__init__(x, y, frames[0])
        self.dx = dx
        self.dy = dy
        self.frames = frames
        self.anim_speed = anim_speed
        self.frame = 0
        self.speed = speed
        self.last_frame_time = pygame.time.get_ticks()

        self.width = self.frames[0].get_width()
        self.height = self.frames[0].get_height()


    def update(self, *args):
        self.x += self.dx * self.speed
        self.y += self.dy * self.speed

        self.image = self.frames[self.frame]

        if pygame.time.get_ticks() - self.last_frame_time > self.anim_speed:
            self.frame = (self.frame + 1) % len(self.frames)
            self.last_frame_time = pygame.time.get_ticks()

    def draw(self, game_screen):
        game_screen.blit(self.frames[self.frame], (self.x, self.y))

    def off_screen(self):
        return self.x < -50 or self.x > screen_width or self.y < -50 or self.y > 320

    def hits_player(self, player):
        player_rect = pygame.Rect(
            player.x, player.y,
            player.image.get_width(),
            player.image.get_height()
        )

        bullet_rect = pygame.Rect(
            self.x + self.width // 2 - 5,
            self.y + self.height // 2 - 5,
            10, 10
        )
        return player_rect.colliderect(bullet_rect)

# === Flying Enemy ===
class FlyingEnemy(Enemy):
    def __init__(self, x, y, image):
        super().__init__(x, y, image)
        self.spawn_time = pygame.time.get_ticks()
        self.last_shot_time = 0
        self.spawning = True
        self.spawn_frame = 0  # Separate frame counter for spawning
        self.last_frame_time = pygame.time.get_ticks()

        self.width = fly_enemyImg.get_width()
        self.height = fly_enemyImg.get_height()

    def update(self, player_x, player_y, bullets):
        current_time = pygame.time.get_ticks()

        if self.spawning:
            if current_time - self.last_frame_time > 120:
                self.spawn_frame += 1
                self.last_frame_time = current_time
                if self.spawn_frame >= len(spawn_frames):
                    self.spawning = False
            return  # Stop here if still spawning

        # Shooting (Only runs if spawning is False)
        if current_time - self.last_shot_time > fly_shoot_cooldown:
            dx = player_x - self.x
            dy = player_y - self.y
            dist = max(math.hypot(dx, dy), 1)

            bullets.append(
                Bullet(
                    self.x + self.width // 2,
                    self.y + self.height // 2,
                    dx / dist, dy / dist,
                    Enemy_bullet_frames,
                    enemy_bullet_speed,
                    anim_speed=120)
            )
            self.last_shot_time = current_time

    def draw(self, game_screen):
        if self.spawning:
            # Ensure we don't crash if frame gets too high
            frame_to_draw = min(self.spawn_frame, len(spawn_frames) - 1)
            game_screen.blit(spawn_frames[frame_to_draw], (self.x, self.y))
        else:
            game_screen.blit(self.image, (self.x, self.y))

# === Boss ===
class Boss(Enemy):
    def __init__(self):
        super().__init__(300, 50, boss_frames[0])
        self.x = 300
        self.y = 50
        self.max_health = boss_health
        self.health = boss_health
        self.dx = 1
        self.last_shot_time = 0
        self.spawning = True
        self.frame = 0
        self.spawn_time = pygame.time.get_ticks()
        self.last_frame_time = pygame.time.get_ticks()
        self.width = boss_frames[0].get_width()
        self.height = boss_frames[0].get_height()
        self.bullets = []

    def update(self, player):
        current_time = pygame.time.get_ticks()

        # Animate boss
        if current_time - self.last_frame_time > 200:
            self.frame = (self.frame + 1) % len(boss_frames)
            self.last_frame_time = current_time

        # Shoot
        if current_time - self.last_shot_time > boss_shoot_cooldown:
            dx = player.x - self.x
            dy = player.y - self.y
            dist = max(math.hypot(dx, dy), 1)
            dx /= dist
            dy /= dist

            enemy_bullets.append(
                Bullet(
                    self.x + self.width // 2,
                    self.y + self.height // 2,
                    dx,dy,
                    Enemy_bullet_frames,
                    enemy_bullet_speed
                )
            )

            self.last_shot_time = current_time

        # Move
        self.x += self.dx
        if self.x > 700 or self.x < 0:
            self.dx *= -1

        # Update bullets
        self.bullets = [b for b in self.bullets if not b.off_screen()]
        for bullet in self.bullets:
            bullet.update()

    def draw(self, game_screen):
        game_screen.blit(boss_frames[self.frame], (self.x, self.y))

        for bullet in self.bullets:
            bullet.draw(game_screen)


def show_score(x, y):
    score = font.render("Score: " + str(score_value), True, (255, 255, 255))
    screen.blit(score, (x, y))

def draw_scoreboard():
    #Draw a semi-transparent panel
    board_rect = pygame.Rect(100, 100, 600, 400)
    pygame.draw.rect(screen, (20, 20, 20), board_rect)
    pygame.draw.rect(screen, (255, 255, 255), board_rect, 2)

    #columns coordinates
    col_rank = 150
    col_name = 280
    col_score = 480
    header_y = 130

    #Draw Headers
    screen.blit(font.render("RANK", True, (255, 215, 0)), (col_rank, header_y))
    screen.blit(font.render("NAME", True, (255, 215, 0)), (col_name, header_y))
    screen.blit(font.render("SCORE", True, (255, 215, 0)), (col_score, header_y))

    # Draw scores (Rows)
    # High scores are a list of dictionaries from load_scores()
    row_y = 200
    for entry in high_scores:
        #Drawing each text at their respective X coordinates
        rank_text = font.render(str(entry.get("rank", "-")), True, (255, 255, 255))
        name_text = font.render(str(entry.get("name", "Unknown")), True, (255, 255, 255))
        score_text = font.render(str(entry.get("score", "0")), True, (200, 200, 200))

        screen.blit(rank_text, (col_rank, row_y))
        screen.blit(name_text, (col_name, row_y))
        screen.blit(score_text, (col_score, row_y))

        row_y += 50


def game_over_text():
    over_text = over_font.render("Game Over", True, (255, 255, 255))
    score_text = font.render("Final Score: " + str(score_value), True, (255, 255, 255))
    screen.blit(over_text, (200, 250))
    screen.blit(score_text, (280, 310))


def draw_boss_health(boss):
    bar_width = 100
    bar_height = 10

    #position bar above boss
    bar_x = boss.x + boss.width // 2 - bar_width // 2
    bar_y = boss.y - 20

    pygame.draw.rect(
        screen, (255, 0, 0), (bar_x, bar_y, bar_width, bar_height)
    )

    health_ratio = boss.health / boss.max_health
    pygame.draw.rect(
        screen, (0, 255, 0), (bar_x, bar_y, int(bar_width * health_ratio), bar_height)
    )


def spawn_enemy():
    side = random.choice(["left", "right"])
    y = 299
    if side == "left":
        x = -50
        x_change = 0.2
    else:
        x = screen_width
        x_change = -0.2
    enemies.append(GroundEnemy(x, y, x_change))


def fire_bullet(x, y, target_x, target_y):
    bullet_x = x + player.image.get_width() // 2 - bullet_frames[0].get_width() // 2
    bullet_y = y + player.image.get_height() // 2 - bullet_frames[0].get_height() // 2
    dx = target_x - bullet_x
    dy = target_y - bullet_y
    distance = math.hypot(dx, dy)
    if distance == 0:
        distance = 1
    dx /= distance
    dy /= distance
    bullets.append(Bullet(bullet_x, bullet_y, dx, dy, bullet_frames, bullet_speed))


def is_collision(obj1, obj2):
   return obj1.get_rect().colliderect(obj2.get_rect())


def add_explosion(x, y, enemyImg=None):
    frame = explosion_frames[0]
    rect = frame.get_rect()
    explosions.append({
        "x": x + (enemyImg.get_width() // 2 if enemyImg else 0) - rect.width // 2,
        "y": y + (enemyImg.get_height() // 2 if enemyImg else 0) - rect.height // 2,
        "frame": 0,
        "time": pygame.time.get_ticks()
    })


def restart_game():
    global playerX, playerY, playerX_change, playerImg, player_facing_right
    global enemies, fly_enemies, boss, boss_bullets, bullets, enemy_bullets, explosions
    global score_value, game_over, wave_stage, ground_kills, flying_kills, spawn_timer, fly_spawn_timer, high_scores

    # reset player
    player.x = 335
    player.y = 293
    playerX_change = 0
    playerImg = playerImg_right
    player_facing_right = True

    # reset enemies & bullets
    enemies = []
    fly_enemies = []
    boss = None
    boss_bullets = []
    bullets = []
    enemy_bullets = []
    explosions = []

    # reset score & waves
    score_saved = False
    score_value = 0
    game_over = False
    wave_stage = "ground"
    ground_kills = 0
    flying_kills = 0
    spawn_timer = 0
    fly_spawn_timer = 0
    high_scores = []

    # restart music
    mixer.music.play(-1)


def show_menu():
    menu_font = pygame.font.Font("freesansbold.ttf", 72)
    small_font = pygame.font.Font("freesansbold.ttf", 32)

    title_text = menu_font.render("ASTRONAUT", True, (255, 255, 255))
    prompt_text = small_font.render("Press ENTER to Start", True, (255, 255, 255))

    screen.fill((0, 0, 0))
    screen.blit(title_text, (200, 200))
    screen.blit(prompt_text, (250, 320))
    pygame.display.update()


# === Game entities ===
player = Player(335, 293, playerImg_right)
enemies = []
fly_enemies = []
boss = None
bullets = []
enemy_bullets = []
boss_bullets = []
explosions = []

last_shot_time = 0

#  === Game loop ==
menu = True
while menu:
    show_menu()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            quit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:  # start game on ENTER
                menu = False
                restart_game()
state = "MENU"
running = True
while running:
    current_time = pygame.time.get_ticks()

    if state == "MENU":
        show_menu()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                restart_game()
                state = "PLAYING"

    elif state == "PLAYING":
        screen.fill((0, 0, 0))
        screen.blit(background, (0, 0))

        #HANDLE EVENTS
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if game_over:
                if event.type == pygame.KEYDOWN:
                    if not score_saved:
                        if event.key == pygame.K_RETURN:
                            save_scores(user_text if user_text.strip() != "" else "Astronaut", score_value)
                            high_scores = load_scores()
                            score_saved = True
                        elif event.key == pygame.K_ESCAPE:
                            high_scores = load_scores()
                            score_saved = True
                        elif event.key == pygame.K_BACKSPACE:
                            user_text = user_text[:-1]
                        else:
                            if len(user_text) <  MAX_CHARS_NAME:
                                if event.unicode.isprintable() and event.unicode != '':
                                    user_text += event.unicode
                    else:
                        if event.key == pygame.K_SPACE:
                            restart_game()
                            # Stay in "PLAYING" state because restart_game sets game_over = False
            else:
                # Mouse shooting
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if current_time - last_shot_time > shot_cooldown:
                        bullet_Sound = mixer.Sound("Assets/Audio/laser.wav")
                        bullet_Sound.play()
                        mouse_x, mouse_y = pygame.mouse.get_pos()
                        fire_bullet(player.x, player.y, mouse_x, mouse_y)
                        last_shot_time = current_time

        # UPDATE & DRAW
        if not game_over:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_w]:
                player.jump()
            player.update(keys)

            # Wave logic (Ground/Flying/Boss)
            if wave_stage == "ground" and boss is None:
                spawn_timer += 1
                if spawn_timer > 120:
                    spawn_enemy()
                    spawn_timer = 0
            elif wave_stage == "flying" and boss is None:
                fly_spawn_timer += 1
                if fly_spawn_timer > 300:
                    x = random.randint(100, 700)
                    fly_enemies.append(FlyingEnemy(x, 50, fly_enemyImg))
                    fly_spawn_timer = 0
            elif wave_stage == "boss" and boss is None:
                boss = Boss()

            # Update Ground Enemies
            for enemy in enemies[:]:
                enemy.update()
                enemy.draw(screen)
                if is_collision(enemy, player):
                    game_over = True
                    score_saved = False

                for bullet in bullets[:]:
                    if is_collision(enemy, bullet):
                        mixer.Sound("Assets/Audio/explosion.wav").play()
                        add_explosion(enemy.x, enemy.y, enemy.image)
                        if bullet in bullets: bullets.remove(bullet)
                        if enemy in enemies: enemies.remove(enemy)
                        score_value += 1
                        ground_kills += 1
                        if ground_kills >= ground_kill_threshold:
                            enemies.clear()
                            ground_kills = 0
                            wave_stage = "flying"
                        break

            # Update Flying Enemies
            for fly in fly_enemies[:]:
                fly.update(player.x, player.y, enemy_bullets)
                fly.draw(screen)
                for bullet in bullets[:]:
                    if fly.is_hit(bullet):
                        mixer.Sound("Assets/Audio/explosion.wav").play()
                        add_explosion(fly.x, fly.y, fly_enemyImg)
                        bullets.remove(bullet)
                        fly_enemies.remove(fly)
                        score_value += 2
                        flying_kills += 1
                        if flying_kills >= flying_kill_threshold:
                            fly_enemies.clear()
                            flying_kills = 0
                            wave_stage = "boss"
                        break

            # Update Boss
            if boss:
                boss.update(player)
                boss.draw(screen)
                draw_boss_health(boss)
                for bullet in bullets[:]:
                    if boss.is_hit(bullet):
                        bullets.remove(bullet)
                        boss.health -= 1
                        if boss.health <= 0:
                            mixer.Sound("Assets/Audio/explosion.wav").play()
                            add_explosion(boss.x, boss.y, boss_frames[boss.frame])
                            boss = None
                            wave_stage = "ground"
                            break

            # Update Bullets & Explosions
            for bullet in bullets[:]:
                bullet.update()
                bullet.draw(screen)
                if bullet.off_screen(): bullets.remove(bullet)

            for eb in enemy_bullets[:]:
                eb.update()
                eb.draw(screen)
                if eb.hits_player(player):
                    game_over = True
                    score_saved = False
                if eb.off_screen(): enemy_bullets.remove(eb)

            for exp in explosions[:]:
                frame = exp["frame"]
                screen.blit(explosion_frames[frame], (exp["x"], exp["y"]))
                if current_time - exp["time"] > 100:
                    exp["frame"] += 1
                    exp["time"] = current_time
                if exp["frame"] >= len(explosion_frames):
                    explosions.remove(exp)

            player.draw(screen)
            show_score(textX, textY)

        else:
            # GAME OVER UI
            mixer.music.stop()
            game_over_text()
            if not score_saved:
                name_label = font.render("Enter Name:", True, (0, 0, 0))
                name_input = font.render(f"{user_text}_ ({len(user_text)}/{MAX_CHARS_NAME})",  True, (0, 94, 255))
                screen.blit(name_label, (300, 380))
                screen.blit(name_input, (300, 430))
                screen.blit(font.render("Press ENTER to save", True, (0, 0, 0)), (300, 470))
                screen.blit(font.render("Press ESC to skip", True, (255, 100, 100)), (300, 500))
            else:
                draw_scoreboard()
                screen.blit(font.render("Press SPACE to Restart", True, (0, 0, 0)), (220, 520))

    pygame.display.update()

pygame.quit()
