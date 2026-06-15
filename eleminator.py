import pygame
import sys
import math
import time

# --- Setup ---
pygame.init()
WIDTH, HEIGHT = 2400, 1300
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("The Eliminator")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 48)

# --- Joystick Setup ---
pygame.joystick.init()
joystick_count = pygame.joystick.get_count()
if joystick_count == 0:
    print("No joystick detected")
    joystick = None
else:
    joystick = pygame.joystick.Joystick(0)
    joystick.init()
    print(f"Joystick detected: {joystick.get_name()}")

# --- Colors ---
RED   = (220,  50,  50)
BLUE  = ( 50, 100, 220)
YEL   = (230, 220,  50)
GRN   = ( 50, 200, 100)
WHITE = (240, 240, 240)
BLACK = ( 20,  20,  20)

LIVES = 5

# --- Wheel Settings ---
NUM_SEGMENTS = 24
SEGMENT_COLORS = [RED, BLUE, YEL, GRN]
wheel_segments = [SEGMENT_COLORS[i % 4] for i in range(NUM_SEGMENTS)]

center = (WIDTH // 2, HEIGHT // 2)
radius = 300
angle_per_segment = 2 * math.pi / NUM_SEGMENTS
ANGLE0 = -math.pi / 2

def seg_start(i):  return ANGLE0 + i * angle_per_segment
def seg_end(i):    return ANGLE0 + (i + 1) * angle_per_segment
def seg_center(i): return ANGLE0 + (i + 0.5) * angle_per_segment

# --- Players ---
players = {
    0: {"name":"RED",   "color": RED, "lives": LIVES, "segment": 0,  "start_segment": 0, "active": True, "button": 11, "locked": False},
    1: {"name":"BLUE",  "color": BLUE,"lives": LIVES, "segment": 6,  "start_segment": 6, "active": True, "button": 1, "locked": False},
    2: {"name":"YEL",   "color": YEL, "lives": LIVES, "segment": 12, "start_segment": 12, "active": True, "button": 3, "locked": False},
    3: {"name":"GRN",   "color": GRN, "lives": LIVES, "segment": 18, "start_segment": 18, "active": True, "button": 7, "locked": False},
}

SPIN_SPEED = 1
round_ended = False

# --- Drawing Functions ---
def draw_wheel():
    wheel_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for i, color in enumerate(wheel_segments):
        start_angle = seg_start(i)
        end_angle = seg_end(i)
        points = [center]
        steps = 30
        for s in range(steps + 1):
            angle = start_angle + (end_angle - start_angle) * (s / steps)
            x = center[0] + math.cos(angle) * radius
            y = center[1] - math.sin(angle) * radius
            points.append((x, y))
        pygame.draw.polygon(wheel_surf, color, points)
        pygame.draw.polygon(wheel_surf, BLACK, points, 3)
    screen.blit(wheel_surf, (0,0))

def draw_players():
    ball_r = 25
    offset = radius + 70
    for p in players.values():
        if not p["active"]:
            continue
        seg_index = int(p["segment"]) % NUM_SEGMENTS
        ang = seg_center(seg_index)
        x = center[0] + math.cos(ang) * offset
        y = center[1] - math.sin(ang) * offset
        pygame.draw.circle(screen, p["color"], (int(x), int(y)), ball_r)

def draw_lives():
    bar_w, bar_h = 100, 200
    spacing = 40
    horizontal_offset = 350
    vertical_center = center[1]

    for idx, pid in enumerate([0,1]):  # RED & BLUE left
        p = players[pid]
        x_pos = center[0] - radius - horizontal_offset - bar_w - spacing if pid==0 else center[0] - radius - horizontal_offset + spacing
        for j in range(p["lives"]):
            rect = pygame.Rect(
                x_pos,
                vertical_center - ((bar_h + spacing) * LIVES)//2 + j * (bar_h + spacing),
                bar_w, bar_h
            )
            pygame.draw.rect(screen, p["color"], rect)
            pygame.draw.rect(screen, p["color"], rect, 5)

    for pid in [3,2]:  # GREEN & YELLOW right
        p = players[pid]
        x_pos = center[0] + radius + horizontal_offset if pid==3 else center[0] + radius + horizontal_offset + bar_w + spacing
        for j in range(p["lives"]):
            rect = pygame.Rect(
                x_pos,
                vertical_center - ((bar_h + spacing) * LIVES)//2 + j * (bar_h + spacing),
                bar_w, bar_h
            )
            pygame.draw.rect(screen, p["color"], rect)
            pygame.draw.rect(screen, p["color"], rect, 5)

def draw_winner(color):
    text = font.render("Winner!", True, WHITE)
    pygame.draw.rect(screen, color, (WIDTH//2 - 180, HEIGHT//2 - 90, 360, 180), border_radius=30)
    screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - text.get_height()//2))
    prompt_text = font.render("Press ANY button or SPACE to Play Again", True, WHITE)
    screen.blit(prompt_text, (WIDTH//2 - prompt_text.get_width()//2, HEIGHT//2 + 100))

# --- Game Logic ---
def spin_players():
    for p in players.values():
        if p["active"] and not p["locked"]:
            p["segment"] = (p["segment"] + SPIN_SPEED) % NUM_SEGMENTS

def stop_player(player_id):
    global round_ended
    p = players[player_id]
    seg_index = int(p["segment"]) % NUM_SEGMENTS
    landed_color = wheel_segments[seg_index]

    for target in players.values():
        if target["active"] and target["color"] == landed_color:
            target["lives"] -= 1
            if target["lives"] <= 0:
                target["active"] = False
                round_ended = True
            break

    p["locked"] = True

def all_players_locked():
    return all((not p["active"]) or p["locked"] for p in players.values())

def reset_round():
    for p in players.values():
        if p["active"]:
            p["locked"] = False
            p["segment"] = p["start_segment"]

def check_winner():
    alive = [p for p in players.values() if p["active"]]
    if len(alive) == 1:
        return alive[0]["color"]
    return None

def rebuild_wheel_segments():
    alive_colors = [p["color"] for p in players.values() if p["active"]]
    if not alive_colors:
        return
    global NUM_SEGMENTS, wheel_segments, angle_per_segment
    NUM_SEGMENTS = 24
    wheel_segments = [alive_colors[i % len(alive_colors)] for i in range(NUM_SEGMENTS)]
    angle_per_segment = 2 * math.pi / NUM_SEGMENTS

# --- Main Loop ---
running = True
winner = None

while running:
    screen.fill(BLACK)

    # Handle end-of-round elimination reset with 2-second pause
    if round_ended:
        draw_wheel()
        draw_lives()
        draw_players()
        pygame.display.flip()
        for p in players.values():
            if p["active"]:
                p["lives"] = LIVES
                p["segment"] = p["start_segment"]
                p["locked"] = False
        rebuild_wheel_segments()
        round_ended = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if winner and event.key == pygame.K_SPACE:
                for p in players.values():
                    p["lives"] = LIVES
                    p["active"] = True
                    p["locked"] = False
                    p["segment"] = p["start_segment"]
                rebuild_wheel_segments()
                winner = None
        elif event.type == pygame.JOYBUTTONDOWN:
            if winner:
                # Any button restarts the game
                for p in players.values():
                    p["lives"] = LIVES
                    p["active"] = True
                    p["locked"] = False
                    p["segment"] = p["start_segment"]
                rebuild_wheel_segments()
                winner = None
            else:
                # Regular gameplay buttons
                for pid, p in players.items():
                    if event.button == p["button"] and p["active"] and not p["locked"]:
                        stop_player(pid)

    if not winner:
        spin_players()
        draw_wheel()
        draw_lives()
        draw_players()

        if all_players_locked():
            draw_lives()
            time.sleep(2)
            reset_round()

        winner = check_winner()
        if winner:
            draw_winner(winner)

    else:
        draw_winner(winner)

    pygame.display.flip()
    clock.tick(15)

pygame.quit()
sys.exit()
