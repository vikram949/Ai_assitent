import pygame
import math
import time
import sys

# ============================================================
# RIYA UI — Simple but clean pygame window
# ============================================================

# Colors
BG_COLOR        = (15, 15, 25)       # Dark background
CIRCLE_COLOR    = (100, 180, 255)    # Riya ka idle glow — soft blue
TALK_COLOR      = (255, 100, 180)    # Talking — pink/purple
TEXT_COLOR      = (220, 220, 255)    # Status text
GLOW_COLOR      = (60, 100, 180, 60) # Transparent glow
NAME_COLOR      = (150, 200, 255)    # "RIYA" name

WINDOW_W = 400
WINDOW_H = 450

# Fonts
pygame.font.init()
try:
    FONT_NAME   = pygame.font.SysFont("Segoe UI", 28, bold=True)
    FONT_STATUS = pygame.font.SysFont("Segoe UI", 16)
    FONT_SMALL  = pygame.font.SysFont("Segoe UI", 13)
except:
    FONT_NAME   = pygame.font.SysFont(None, 28)
    FONT_STATUS = pygame.font.SysFont(None, 16)
    FONT_SMALL  = pygame.font.SysFont(None, 13)

# Window init
screen = None
clock  = None

def init_window():
    global screen, clock
    pygame.display.init()
    screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
    pygame.display.set_caption("🌸 Riya — Vicky Boss ki AI")
    clock = pygame.time.Clock()


def draw_glow(surface, center, radius, color, alpha=40):
    """Soft glow circle"""
    glow_surf = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
    for r in range(radius, radius + 30, 5):
        a = max(0, alpha - (r - radius) * 4)
        pygame.draw.circle(glow_surf, (*color[:3], a), (radius * 2, radius * 2), r, 3)
    surface.blit(glow_surf, (center[0] - radius * 2, center[1] - radius * 2))


def draw_wave(surface, cx, cy, radius, t, color, num_waves=3):
    """Animated sound wave rings — talking animation"""
    for i in range(num_waves):
        offset = (t * 2 + i * 0.5) % (math.pi * 2)
        wave_r = int(radius + 20 + i * 18 + math.sin(offset) * 10)
        alpha = max(30, 180 - i * 50)
        wave_surf = pygame.Surface((wave_r * 2 + 10, wave_r * 2 + 10), pygame.SRCALPHA)
        pygame.draw.circle(wave_surf, (*color, alpha), (wave_r + 5, wave_r + 5), wave_r, 2)
        surface.blit(wave_surf, (cx - wave_r - 5, cy - wave_r - 5))


def draw_idle_pulse(surface, cx, cy, radius, t):
    """Gentle idle breathing pulse"""
    pulse = math.sin(t * 1.5) * 8
    r = int(radius + pulse)
    draw_glow(surface, (cx, cy), r + 10, CIRCLE_COLOR, alpha=30)
    pygame.draw.circle(surface, CIRCLE_COLOR, (cx, cy), r, 3)
    # Inner fill — soft
    inner_surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
    pygame.draw.circle(inner_surf, (*CIRCLE_COLOR, 25), (r, r), r)
    surface.blit(inner_surf, (cx - r, cy - r))


def wrap_text(text, font, max_width):
    """Long status text ko wrap karo"""
    words = text.split(' ')
    lines = []
    current = ""
    for word in words:
        test = current + " " + word if current else word
        if font.size(test)[0] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def render_frame(status_text: str, is_talking: bool, t: float):
    """Ek frame draw karo"""
    global screen

    screen.fill(BG_COLOR)

    cx, cy = WINDOW_W // 2, WINDOW_H // 2 - 30

    if is_talking:
        # Talking animation — pink waves
        draw_wave(screen, cx, cy, 75, t, TALK_COLOR[:3])
        draw_glow(screen, (cx, cy), 90, TALK_COLOR[:3], alpha=50)
        pygame.draw.circle(screen, TALK_COLOR, (cx, cy), 75, 4)
        inner_surf = pygame.Surface((150, 150), pygame.SRCALPHA)
        pygame.draw.circle(inner_surf, (*TALK_COLOR, 30), (75, 75), 75)
        screen.blit(inner_surf, (cx - 75, cy - 75))
    else:
        # Idle breathing
        draw_idle_pulse(screen, cx, cy, 75, t)

    # "RIYA" name
    name_surf = FONT_NAME.render("R I Y A", True, NAME_COLOR)
    name_rect = name_surf.get_rect(center=(cx, cy))
    screen.blit(name_surf, name_rect)

    # Status text — wrapped
    lines = wrap_text(status_text, FONT_STATUS, WINDOW_W - 40)
    status_y = WINDOW_H - 90
    for i, line in enumerate(lines[:3]):  # Max 3 lines
        color = TALK_COLOR if is_talking else TEXT_COLOR
        s = FONT_STATUS.render(line, True, color)
        r = s.get_rect(center=(WINDOW_W // 2, status_y + i * 22))
        screen.blit(s, r)

    # Bottom hint
    hint = FONT_SMALL.render("Press ESC to quit", True, (80, 80, 100))
    screen.blit(hint, (WINDOW_W // 2 - hint.get_width() // 2, WINDOW_H - 25))

    pygame.display.flip()


# ============================================================
# PUBLIC FUNCTIONS — main.py inhe call karega
# ============================================================
_t = 0.0

def keep_window_alive():
    """Window events handle karo — main loop mein call karo"""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit(0)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit(0)


def show_idle(status: str = "🎙️ Bol Boss..."):
    """Idle/listening state"""
    global _t
    _t += 0.05
    keep_window_alive()
    render_frame(status, is_talking=False, t=_t)


def animate_talking(status: str = "🔊 Bol rahi hoon..."):
    """Talking/speaking state"""
    global _t
    _t += 0.1
    keep_window_alive()
    render_frame(status, is_talking=True, t=_t)


# ============================================================
# INIT ON IMPORT
# ============================================================
if not pygame.get_init():
    pygame.init()

if pygame.display.get_surface() is None:
    init_window()


# ============================================================
# QUICK TEST
# ============================================================
if __name__ == "__main__":
    pygame.init()
    init_window()
    t = 0
    talking = False
    start = time.time()
    while True:
        keep_window_alive()
        elapsed = time.time() - start
        # 3 sec idle, 3 sec talking — demo
        talking = (int(elapsed) % 6) >= 3
        if talking:
            animate_talking("🔊 Vicky Boss ko reply kar rahi hoon...")
        else:
            show_idle("🎙️ Bol Boss, sun rahi hoon...")
        pygame.time.Clock().tick(30)