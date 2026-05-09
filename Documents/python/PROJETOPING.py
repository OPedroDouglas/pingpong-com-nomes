import pygame
import math
import random
import sys

pygame.init()

# ── Constantes ────────────────────────────────────────────────
W, H         = 800, 600
FPS          = 60
PAD_W, PAD_H = 14, 90
BALL_R       = 9
PAD_SPEED    = 5
BALL_SPEED   = 5.0
BALL_MAX     = 12.0
SPEED_INC    = 0.3
MAX_NAME_LEN = 16

# Cores
BG           = (13,  13,  13)
LINE_COL     = (30,  30,  30)
SCORE_COL    = (42,  42,  42)
PAD_A_COL    = (147, 51,  234)
PAD_B_COL    = (59,  130, 246)
BALL_COL     = (255, 255, 255)
LABEL_A_COL  = (147, 51,  234)
LABEL_B_COL  = (59,  130, 246)
DIM          = (55,  55,  55)
WHITE        = (255, 255, 255)
GRAY         = (100, 100, 100)
DARK_GRAY    = (30,  30,  30)

# ── Setup ─────────────────────────────────────────────────────
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Ping Pong")
clock  = pygame.time.Clock()

font_score  = pygame.font.SysFont("Courier New", 64, bold=True)
font_label  = pygame.font.SysFont("Courier New", 11)
font_info   = pygame.font.SysFont("Courier New", 12)
font_title  = pygame.font.SysFont("Courier New", 52, bold=True)
font_big    = pygame.font.SysFont("Courier New", 22, bold=True)
font_mid    = pygame.font.SysFont("Courier New", 16)
font_small  = pygame.font.SysFont("Courier New", 13)

# ── Helpers de desenho ────────────────────────────────────────

def draw_rounded_rect(surface, color, rect, radius=6):
    pygame.draw.rect(surface, color, rect, border_radius=radius)


def draw_glow(surface, color, cx, cy, radius):
    glow_surf = pygame.Surface((radius * 6, radius * 6), pygame.SRCALPHA)
    for r, a in ((radius * 3, 18), (radius * 2, 40), (radius, 255)):
        pygame.draw.circle(glow_surf, (*color, a), (radius * 3, radius * 3), r)
    surface.blit(glow_surf, (cx - radius * 3, cy - radius * 3))


def draw_dashes(surface):
    dash_len, gap_len = 10, 14
    y = 0
    while y < H:
        pygame.draw.rect(surface, LINE_COL, (W // 2 - 1, y, 2, dash_len))
        y += dash_len + gap_len


def draw_input_box(surface, label, value, x, y, w, active, color):
    lbl = font_mid.render(label, True, color)
    surface.blit(lbl, lbl.get_rect(centerx=x + w // 2, bottom=y - 8))

    border_color = color if active else DARK_GRAY
    box_rect = pygame.Rect(x, y, w, 44)
    pygame.draw.rect(surface, (20, 20, 20), box_rect, border_radius=6)
    pygame.draw.rect(surface, border_color, box_rect, 2, border_radius=6)

    cursor = "|" if active and (pygame.time.get_ticks() // 500) % 2 == 0 else ""
    display = value + cursor
    txt = font_big.render(display, True, WHITE)
    surface.blit(txt, txt.get_rect(centery=box_rect.centery, x=box_rect.x + 12))


# ── Tela inicial ──────────────────────────────────────────────

def intro_screen():
    name_a  = ""
    name_b  = ""
    focused = 0

    BOX_W = 280
    AX    = W // 2 - BOX_W - 30
    BX    = W // 2 + 30
    BOX_Y = 280

    btn_rect = pygame.Rect(W // 2 - 110, 420, 220, 50)

    while True:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                if pygame.Rect(AX, BOX_Y, BOX_W, 44).collidepoint(mx, my):
                    focused = 0
                elif pygame.Rect(BX, BOX_Y, BOX_W, 44).collidepoint(mx, my):
                    focused = 1
                if btn_rect.collidepoint(mx, my):
                    return (name_a or "Jogador A", name_b or "Jogador B")

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_TAB:
                    focused = 1 - focused
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    if focused == 0:
                        focused = 1
                    else:
                        return (name_a or "Jogador A", name_b or "Jogador B")
                elif event.key == pygame.K_BACKSPACE:
                    if focused == 0: name_a = name_a[:-1]
                    else:            name_b = name_b[:-1]
                else:
                    ch = event.unicode
                    if ch.isprintable():
                        if focused == 0 and len(name_a) < MAX_NAME_LEN:
                            name_a += ch
                        elif focused == 1 and len(name_b) < MAX_NAME_LEN:
                            name_b += ch

        screen.fill(BG)
        draw_dashes(screen)

        title = font_title.render("PING  PONG", True, WHITE)
        screen.blit(title, title.get_rect(centerx=W // 2, top=80))
        pygame.draw.rect(screen, DARK_GRAY, (W // 2 - 160, 148, 320, 2))

        sub = font_mid.render("Digite os nomes antes de comecar", True, GRAY)
        screen.blit(sub, sub.get_rect(centerx=W // 2, top=162))

        draw_input_box(screen, "JOGADOR A  (W / S)",  name_a, AX, BOX_Y, BOX_W, focused == 0, PAD_A_COL)
        draw_input_box(screen, "JOGADOR B  (cima/baixo)", name_b, BX, BOX_Y, BOX_W, focused == 1, PAD_B_COL)

        tab_hint = font_small.render("TAB para alternar campo", True, (50, 50, 50))
        screen.blit(tab_hint, tab_hint.get_rect(centerx=W // 2, top=340))

        mouse_pos = pygame.mouse.get_pos()
        hover = btn_rect.collidepoint(mouse_pos)
        btn_color = (220, 220, 220) if hover else (180, 180, 180)
        btn_bg    = (40,  40,  40)  if hover else (25,  25,  25)
        pygame.draw.rect(screen, btn_bg,    btn_rect, border_radius=8)
        pygame.draw.rect(screen, btn_color, btn_rect, 2, border_radius=8)
        btn_txt = font_big.render("INICIAR", True, btn_color)
        screen.blit(btn_txt, btn_txt.get_rect(center=btn_rect.center))

        ctrl = font_small.render("ENTER confirma / inicia   |   no jogo ENTER reinicia placar", True, (40, 40, 40))
        screen.blit(ctrl, ctrl.get_rect(centerx=W // 2, bottom=H - 12))

        pygame.display.flip()


# ── Nomes ─────────────────────────────────────────────────────
name_a, name_b = intro_screen()

# ── Estado do jogo ────────────────────────────────────────────
score_a = 0
score_b = 0

pad_a = pygame.Rect(30,              H // 2 - PAD_H // 2, PAD_W, PAD_H)
pad_b = pygame.Rect(W - 30 - PAD_W, H // 2 - PAD_H // 2, PAD_W, PAD_H)

ball_x  = float(W // 2)
ball_y  = float(H // 2)
ball_vx = 0.0
ball_vy = 0.0


def reset_ball(direction: int = 0):
    global ball_x, ball_y, ball_vx, ball_vy
    ball_x = W / 2
    ball_y = H / 2
    if direction == 0:
        direction = random.choice((-1, 1))
    angle   = math.radians(random.uniform(-30, 30))
    ball_vx = BALL_SPEED * direction * math.cos(angle)
    ball_vy = BALL_SPEED * math.sin(angle)


reset_ball()

# ── Loop principal ────────────────────────────────────────────
running = True
while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            break
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                score_a = 0
                score_b = 0
                reset_ball()

    if not running:
        break

    keys = pygame.key.get_pressed()

    if keys[pygame.K_w] and pad_a.top > 0:
        pad_a.y -= PAD_SPEED
    if keys[pygame.K_s] and pad_a.bottom < H:
        pad_a.y += PAD_SPEED
    if keys[pygame.K_UP]   and pad_b.top > 0:
        pad_b.y -= PAD_SPEED
    if keys[pygame.K_DOWN] and pad_b.bottom < H:
        pad_b.y += PAD_SPEED

    ball_x += ball_vx
    ball_y += ball_vy

    if ball_y - BALL_R < 0:
        ball_y = BALL_R;       ball_vy *= -1
    if ball_y + BALL_R > H:
        ball_y = H - BALL_R;   ball_vy *= -1

    if (ball_vx < 0
            and ball_x - BALL_R <= pad_a.right
            and ball_x + BALL_R >= pad_a.left
            and pad_a.top <= ball_y <= pad_a.bottom):
        ball_x  = pad_a.right + BALL_R
        hit_pos = (ball_y - pad_a.centery) / (PAD_H / 2)
        angle   = math.radians(hit_pos * 60)
        spd     = min(math.hypot(ball_vx, ball_vy) + SPEED_INC, BALL_MAX)
        ball_vx =  spd * math.cos(angle)
        ball_vy =  spd * math.sin(angle)

    if (ball_vx > 0
            and ball_x + BALL_R >= pad_b.left
            and ball_x - BALL_R <= pad_b.right
            and pad_b.top <= ball_y <= pad_b.bottom):
        ball_x  = pad_b.left - BALL_R
        hit_pos = (ball_y - pad_b.centery) / (PAD_H / 2)
        angle   = math.radians(hit_pos * 60)
        spd     = min(math.hypot(ball_vx, ball_vy) + SPEED_INC, BALL_MAX)
        ball_vx = -spd * math.cos(angle)
        ball_vy =  spd * math.sin(angle)

    if ball_x - BALL_R > W:
        score_a += 1;  reset_ball(-1)
    if ball_x + BALL_R < 0:
        score_b += 1;  reset_ball(1)

    # ── Desenho ───────────────────────────────────────────────
    screen.fill(BG)
    draw_dashes(screen)

    txt_a = font_score.render(str(score_a), True, SCORE_COL)
    txt_b = font_score.render(str(score_b), True, SCORE_COL)
    screen.blit(txt_a, txt_a.get_rect(centerx=W // 2 - 100, top=20))
    screen.blit(txt_b, txt_b.get_rect(centerx=W // 2 + 100, top=20))
    pygame.draw.rect(screen, LINE_COL, (W // 2 - 2, 20, 4, 55))

    draw_rounded_rect(screen, PAD_A_COL, pad_a)
    draw_rounded_rect(screen, PAD_B_COL, pad_b)

    draw_glow(screen, BALL_COL, int(ball_x), int(ball_y), BALL_R)
    pygame.draw.circle(screen, BALL_COL, (int(ball_x), int(ball_y)), BALL_R)

    lbl_a = font_label.render(name_a.upper(), True, LABEL_A_COL)
    lbl_b = font_label.render(name_b.upper(), True, LABEL_B_COL)
    screen.blit(lbl_a, (30, H - 22))
    screen.blit(lbl_b, (W - 30 - lbl_b.get_width(), H - 22))

    info_txt = f"{name_a}: W/S   |   {name_b}: cima/baixo   |   ENTER reinicia"
    info = font_info.render(info_txt, True, DIM)
    screen.blit(info, info.get_rect(centerx=W // 2, bottom=H - 4))

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()