"""

Controls:
  WASD / Arrows  - Move
  Mouse          - Aim
  Click / SPACE  - Shoot

Execution order (first time each function runs):
  1  main()             program entry point
  2  make_obstacles()   builds the map once at startup
  3  make_obstacle()    called 14 times by make_obstacles()
  4  screen_start()     main menu loop
  5  make_button()      creates a button dictionary
  6  draw_player()      draws the player circle + gun
  7  draw_zombie()      draws a zombie circle
  8  draw_button()      draws a button each menu frame
  9  button_clicked()   checks if a click landed on a button
  10 game_loop()        runs one full game session
  11 make_player()      creates the player at game start
  12 try_shoot()        fires a bullet if the cooldown is done
  13 make_bullet()      creates a bullet list
  14 move_player()      moves the player from keyboard input
  15 get_direction()    converts dx/dy into a unit direction
  16 obstacle_collide() checks if a rectangle overlaps an obstacle
  17 aim_player()       points the gun toward the mouse
  18 update_player()    counts down the shoot cooldown each frame
  19 update_bullet()    moves a bullet and checks if it should die
  20 make_zombie()      spawns a zombie on a random screen edge
  21 update_zombie()    moves a zombie toward the player
  22 hit_zombie()       kills a zombie instantly
  23 take_damage()      reduces the player's health
  24 draw_obstacle()    draws a crate
  25 draw_bullet()      draws a bullet dot
  26 draw_hud()         draws the HP number and score
  27 screen_game_over() game-over screen after the player dies
"""

import pygame
import random
import math

pygame.init()

WIDTH, HEIGHT = 900, 660
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("DEAD ZONE - Zombie Survival")
clock = pygame.time.Clock()
FPS = 60

# Colors (Red, Green, Blue)
BLACK      = (0, 0, 0)
WHITE      = (255, 255, 255)
GREY       = (80, 80, 80)
LIGHT_GREY = (160, 160, 160)
RED        = (200, 40, 40)
GREEN      = (60, 200, 80)
DARK_GREEN = (30, 100, 30)
YELLOW     = (240, 210, 40)
BROWN      = (100, 65, 30)
TAN        = (200, 170, 120)
BACKGROUND_GREEN = (40, 80, 40)

BUTTON_COLOR        = (55, 55, 55)
BUTTON_HOVER_COLOR  = (80, 80, 80)
BUTTON_BORDER_COLOR = (160, 160, 160)
BUTTON_TEXT_COLOR   = (230, 230, 230)

font_large  = pygame.font.SysFont("Arial", 36, bold=True)
font_medium = pygame.font.SysFont("Arial", 24, bold=True)
font_small  = pygame.font.SysFont("Arial", 20)


# [Step 1] Entry point — runs once when the program starts
def main():
    obstacles = make_obstacles()

    while True:
        result = screen_start()
        if result == "quit":
            break

        score, wave, kills = game_loop(obstacles)
        play_again = screen_game_over(score, wave, kills)
        if not play_again:
            break

    pygame.quit()


# [Step 2] Builds all 14 obstacles and returns them as a list
def make_obstacles():
    obstacles = []
    positions = [
        (120, 120), (200, 120),   # top-left cluster
        (680, 120), (740, 120),   # top-right cluster
        (120, 500), (200, 500),   # bottom-left cluster
        (680, 500), (740, 500),   # bottom-right cluster
        (400, 140), (440, 140),   # top-center pair
        (400, 480), (440, 480),   # bottom-center pair
        (140, 310), (740, 310),   # mid singles
    ]
    for x, y in positions:
        obstacles.append(make_obstacle(x, y))
    return obstacles


# [Step 3] Returns one obstacle: [x, y, width, height]
def make_obstacle(x, y, width=40, height=40):
    return [x, y, width, height]


# [Step 4] Main menu — loops until the player clicks PLAY or QUIT
def screen_start():
    button_width  = 220
    button_height = 48
    button_x      = WIDTH // 2 - button_width // 2

    button_play = make_button(button_x, 390, button_width, button_height, "PLAY")
    button_quit = make_button(button_x, 455, button_width, button_height, "QUIT")

    while True:
        clock.tick(FPS)
        mouse_x, mouse_y = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    return "play"
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return "quit"
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if button_clicked(button_play, mouse_x, mouse_y):
                    return "play"
                if button_clicked(button_quit, mouse_x, mouse_y):
                    pygame.quit()
                    return "quit"

        screen.fill(BACKGROUND_GREEN)

        # Decorative player on the left aiming at the zombies on the right
        # player list: [x, y, radius, speed, health, max_health, angle, shoot_cooldown]
        menu_player = [155, 430, 18, 3.5, 100, 100, math.atan2(310 - 430, 745 - 155), 0]
        draw_player(screen, menu_player)

        # Three static zombies for decoration
        # zombie list: [x, y, radius, speed, alive]
        menu_zombies = [
            [745, 310, 16, 1, True],
            [800, 445, 16, 1, True],
            [60,  270, 16, 1, True],
        ]
        for mz in menu_zombies:
            draw_zombie(screen, mz)

        title = font_large.render("DEAD ZONE", True, RED)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 80))

        subtitle = font_small.render("Zombie Survival", True, LIGHT_GREY)
        screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 128))

        controls = ["WASD / Arrows - Move", "Mouse - Aim", "Click / SPACE - Shoot"]
        for i, line in enumerate(controls):
            text = font_small.render(line, True, WHITE)
            screen.blit(text, (WIDTH // 2 - text.get_width() // 2, 200 + i * 32))

        tagline = font_small.render("Survive as long as you can!", True, YELLOW)
        screen.blit(tagline, (WIDTH // 2 - tagline.get_width() // 2, 320))

        draw_button(screen, button_play, mouse_x, mouse_y)
        draw_button(screen, button_quit, mouse_x, mouse_y)

        pygame.display.flip()


# [Step 5] Returns a button as a dictionary
def make_button(x, y, width, height, label):
    return {"x": x, "y": y, "width": width, "height": height, "label": label}


# [Step 6] Draws the player: tan circle with a gun line pointing toward the mouse
# player[6] is the angle the player is facing
def draw_player(surface, player):
    cx, cy = int(player[0]), int(player[1])
    r = player[2]

    pygame.draw.circle(surface, TAN, (cx, cy), r)
    pygame.draw.circle(surface, GREY, (cx, cy), r, 2)

    angle = player[6]
    gun_x = cx + int(math.cos(angle) * (r + 12))
    gun_y = cy + int(math.sin(angle) * (r + 12))
    pygame.draw.line(surface, GREY, (cx, cy), (gun_x, gun_y), 5)


# [Step 7] Draws a zombie: green circle with X eyes and a zigzag mouth
def draw_zombie(surface, zombie):
    cx, cy = int(zombie[0]), int(zombie[1])
    r = zombie[2]

    pygame.draw.circle(surface, DARK_GREEN, (cx, cy), r)
    pygame.draw.circle(surface, GREEN, (cx, cy), r, 2)

    # Left eye (X shape)
    lx, ly = cx - 5, cy - 4
    pygame.draw.line(surface, YELLOW, (lx - 3, ly - 3), (lx + 3, ly + 3), 2)
    pygame.draw.line(surface, YELLOW, (lx + 3, ly - 3), (lx - 3, ly + 3), 2)

    # Right eye (X shape)
    rx, ry = cx + 5, cy - 4
    pygame.draw.line(surface, YELLOW, (rx - 3, ry - 3), (rx + 3, ry + 3), 2)
    pygame.draw.line(surface, YELLOW, (rx + 3, ry - 3), (rx - 3, ry + 3), 2)

    # Zigzag mouth
    my = cy + 5
    pygame.draw.line(surface, RED, (cx - 8, my),     (cx - 4, my + 4), 2)
    pygame.draw.line(surface, RED, (cx - 4, my + 4), (cx,     my),     2)
    pygame.draw.line(surface, RED, (cx,     my),     (cx + 4, my + 4), 2)
    pygame.draw.line(surface, RED, (cx + 4, my + 4), (cx + 8, my),     2)


# [Step 8] Draws a button; highlights it if the mouse is hovering over it
def draw_button(surface, button, mouse_x, mouse_y):
    hovering = (
        button["x"] <= mouse_x <= button["x"] + button["width"]
        and button["y"] <= mouse_y <= button["y"] + button["height"]
    )
    color = BUTTON_HOVER_COLOR if hovering else BUTTON_COLOR
    pygame.draw.rect(surface, color, (button["x"], button["y"], button["width"], button["height"]))
    pygame.draw.rect(surface, BUTTON_BORDER_COLOR, (button["x"], button["y"], button["width"], button["height"]), 2)
    label = font_medium.render(button["label"], True, BUTTON_TEXT_COLOR)
    label_x = button["x"] + (button["width"] - label.get_width()) // 2
    label_y = button["y"] + (button["height"] - label.get_height()) // 2
    surface.blit(label, (label_x, label_y))
    return hovering


# [Step 9] Returns True if the mouse click was inside the button
def button_clicked(button, mouse_x, mouse_y):
    return (
        button["x"] <= mouse_x <= button["x"] + button["width"]
        and button["y"] <= mouse_y <= button["y"] + button["height"]
    )


# [Step 10] Runs one full game; returns the final score, wave, and kill count
def game_loop(obstacles):
    player = make_player()
    score  = 0
    kills  = 0
    wave   = 0

    # Wait 4 seconds before the first wave (240 frames at 60 FPS)
    wave_cooldown = FPS * 4

    zombies = []
    bullets = []

    running = True
    while running:
        clock.tick(FPS)
        mouse_x, mouse_y = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return 0, 0, 0
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        # Shoot if mouse button or SPACE is held
        if pygame.mouse.get_pressed()[0] or pygame.key.get_pressed()[pygame.K_SPACE]:
            bullet = try_shoot(player)
            if bullet:
                bullets.append(bullet)

        # Wave logic: count down the cooldown, then spawn the next wave all at once
        if wave_cooldown > 0:
            wave_cooldown -= 1
        elif len(zombies) == 0:
            wave += 1
            for i in range(6 + wave * 3):
                zombies.append(make_zombie(wave))

        # Update player and all game objects
        keys = pygame.key.get_pressed()
        move_player(player, keys, obstacles)
        aim_player(player, mouse_x, mouse_y)
        update_player(player)

        for bullet in bullets:
            update_bullet(bullet, obstacles)

        for zombie in zombies:
            update_zombie(zombie, player[0], player[1], obstacles)

        # Bullet vs zombie collisions
        for bullet in bullets:
            if not bullet[4]:
                continue
            for zombie in zombies:
                distance = math.hypot(bullet[0] - zombie[0], bullet[1] - zombie[1])
                if distance < zombie[2] + 4:
                    bullet[4] = False
                    hit_zombie(zombie)
                    if not zombie[4]:
                        score += 10 * wave
                        kills += 1

        # Zombie vs player collisions — deal 1 damage per frame of contact
        for zombie in zombies:
            distance = math.hypot(player[0] - zombie[0], player[1] - zombie[1])
            if distance < player[2] + zombie[2] - 4:
                take_damage(player, 1)

        # Remove dead bullets and zombies
        alive_bullets = []
        for bullet in bullets:
            if bullet[4]:
                alive_bullets.append(bullet)
        bullets = alive_bullets

        alive_zombies = []
        for zombie in zombies:
            if zombie[4]:
                alive_zombies.append(zombie)
        zombies = alive_zombies

        if player[4] <= 0:
            running = False

        # Draw everything
        screen.fill(BACKGROUND_GREEN)

        for obstacle in obstacles:
            draw_obstacle(screen, obstacle)
        for zombie in zombies:
            draw_zombie(screen, zombie)
        for bullet in bullets:
            draw_bullet(screen, bullet)

        draw_player(screen, player)
        draw_hud(screen, player, wave, kills, score)
        pygame.display.flip()

    return score, wave, kills


# [Step 11] Creates the player at the center of the screen
# List: [x, y, radius, speed, health, max_health, angle, shoot_cooldown]
def make_player():
    x = WIDTH // 2
    y = HEIGHT // 2
    return [x, y, 18, 3.5, 100, 100, 0, 0]


# [Step 12] Fires a bullet if the shoot cooldown is done; otherwise returns None
def try_shoot(player):
    if player[7] > 0:   # player[7] is the shoot cooldown
        return None
    player[7] = 15      # wait 15 frames before the next shot
    angle   = player[6]
    start_x = player[0] + math.cos(angle) * (player[2] + 12)
    start_y = player[1] + math.sin(angle) * (player[2] + 12)
    return make_bullet(start_x, start_y, angle)


# [Step 13] Creates a bullet: [x, y, dx, dy, alive]
def make_bullet(x, y, angle):
    dx = math.cos(angle) * 14
    dy = math.sin(angle) * 14
    return [x, y, dx, dy, True]


# [Step 14] Moves the player based on keys held; slides along walls instead of stopping
def move_player(player, keys, obstacles):
    delta_x = 0
    delta_y = 0
    if keys[pygame.K_LEFT]  or keys[pygame.K_a]: delta_x -= 1
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]: delta_x += 1
    if keys[pygame.K_UP]    or keys[pygame.K_w]: delta_y -= 1
    if keys[pygame.K_DOWN]  or keys[pygame.K_s]: delta_y += 1

    nx, ny = get_direction(delta_x, delta_y)
    new_x = player[0] + nx * player[3]
    new_y = player[1] + ny * player[3]

    r = player[2]
    blocked_x = False
    blocked_y = False
    for obs in obstacles:
        if obstacle_collide(obs, new_x - r, player[1] - r, r * 2, r * 2):
            blocked_x = True
        if obstacle_collide(obs, player[0] - r, new_y - r, r * 2, r * 2):
            blocked_y = True

    if not blocked_x:
        if new_x < r:
            new_x = r
        if new_x > WIDTH - r:
            new_x = WIDTH - r
        player[0] = new_x

    if not blocked_y:
        if new_y < r:
            new_y = r
        if new_y > HEIGHT - r:
            new_y = HEIGHT - r
        player[1] = new_y


# [Step 15] Returns a unit direction vector (length = 1) from dx and dy
def get_direction(delta_x, delta_y):
    length = math.hypot(delta_x, delta_y)
    if length == 0:
        return 0, 0
    return delta_x / length, delta_y / length


# [Step 16] Returns True if the rectangle overlaps the obstacle (AABB collision)
def obstacle_collide(obstacle, rect_x, rect_y, rect_w, rect_h):
    if rect_x + rect_w > obstacle[0] and rect_x < obstacle[0] + obstacle[2]:
        if rect_y + rect_h > obstacle[1] and rect_y < obstacle[1] + obstacle[3]:
            return True
    return False


# [Step 17] Points the gun toward the mouse cursor; stores the angle in player[6]
def aim_player(player, mouse_x, mouse_y):
    player[6] = math.atan2(mouse_y - player[1], mouse_x - player[0])


# [Step 18] Counts down the shoot cooldown by 1 each frame
def update_player(player):
    if player[7] > 0:
        player[7] -= 1


# [Step 19] Moves the bullet forward and marks it dead if it hits a wall or leaves the screen
def update_bullet(bullet, obstacles):
    bullet[0] += bullet[2]
    bullet[1] += bullet[3]

    if bullet[0] < 0 or bullet[0] > WIDTH or bullet[1] < 0 or bullet[1] > HEIGHT:
        bullet[4] = False

    for obs in obstacles:
        if obstacle_collide(obs, bullet[0] - 4, bullet[1] - 4, 8, 8):
            bullet[4] = False


# [Step 20] Spawns a zombie on a random edge; higher waves = faster zombies
# List: [x, y, radius, speed, alive]
def make_zombie(wave):
    edge = random.choice(["top", "bottom", "left", "right"])
    if edge == "top":
        x, y = random.randint(0, WIDTH), -20
    elif edge == "bottom":
        x, y = random.randint(0, WIDTH), HEIGHT + 20
    elif edge == "left":
        x, y = -20, random.randint(0, HEIGHT)
    else:
        x, y = WIDTH + 20, random.randint(0, HEIGHT)

    speed = random.uniform(0.8, 1.2 + wave * 0.1)
    return [x, y, 16, speed, True]


# [Step 21] Moves the zombie one step toward the player; stops if blocked by an obstacle
def update_zombie(zombie, player_x, player_y, obstacles):
    dx = player_x - zombie[0]
    dy = player_y - zombie[1]
    nx, ny = get_direction(dx, dy)

    new_x = zombie[0] + nx * zombie[3]
    new_y = zombie[1] + ny * zombie[3]

    r = zombie[2]
    blocked = False
    for obs in obstacles:
        if obstacle_collide(obs, new_x - r, new_y - r, r * 2, r * 2):
            blocked = True
    if not blocked:
        zombie[0] = new_x
        zombie[1] = new_y


# [Step 22] Kills the zombie instantly by marking it as not alive
def hit_zombie(zombie):
    zombie[4] = False


# [Step 23] Reduces the player's health by damage, minimum 0
def take_damage(player, damage):
    player[4] -= damage
    if player[4] < 0:
        player[4] = 0


# [Step 24] Draws a brown crate with a white border
def draw_obstacle(surface, obstacle):
    pygame.draw.rect(surface, BROWN, (obstacle[0], obstacle[1], obstacle[2], obstacle[3]))
    pygame.draw.rect(surface, WHITE, (obstacle[0], obstacle[1], obstacle[2], obstacle[3]), 2)


# [Step 25] Draws a small yellow dot for the bullet
def draw_bullet(surface, bullet):
    pygame.draw.circle(surface, YELLOW, (int(bullet[0]), int(bullet[1])), 4)


# [Step 26] Draws the HUD bar at the bottom: HP and score/wave/kills
def draw_hud(surface, player, wave, kills, score):
    pygame.draw.rect(surface, BLACK, (0, HEIGHT - 55, WIDTH, 55))

    hp_text = font_small.render("HP: " + str(player[4]) + "/" + str(player[5]), True, WHITE)
    surface.blit(hp_text, (14, HEIGHT - 35))

    info = "Score: " + str(score) + "   Wave: " + str(wave) + "   Kills: " + str(kills)
    info_surf = font_small.render(info, True, WHITE)
    surface.blit(info_surf, (WIDTH // 2 - info_surf.get_width() // 2, HEIGHT - 35))


# [Step 27] Game-over screen — returns True to play again, False to quit
def screen_game_over(score, wave, kills):
    button_width  = 220
    button_height = 48
    button_x      = WIDTH // 2 - button_width // 2

    button_play_again = make_button(button_x, 420, button_width, button_height, "PLAY AGAIN")
    button_quit       = make_button(button_x, 482, button_width, button_height, "QUIT")

    while True:
        clock.tick(FPS)
        mouse_x, mouse_y = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN: return True
                if event.key == pygame.K_ESCAPE: return False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if button_clicked(button_play_again, mouse_x, mouse_y): return True
                if button_clicked(button_quit,       mouse_x, mouse_y): return False

        screen.fill(BLACK)

        title = font_large.render("YOU DIED", True, RED)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 130))

        results = [("Score", str(score)), ("Wave Reached", str(wave)), ("Total Kills", str(kills))]
        y = 210
        for label, value in results:
            screen.blit(font_medium.render(label + ":", True, LIGHT_GREY), (WIDTH // 2 - 130, y))
            screen.blit(font_medium.render(value,        True, YELLOW),    (WIDTH // 2 + 60,  y))
            y += 50

        draw_button(screen, button_play_again, mouse_x, mouse_y)
        draw_button(screen, button_quit,       mouse_x, mouse_y)

        pygame.display.flip()


main()
