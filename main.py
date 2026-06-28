import pygame
import sys
import math

from player import Player
from ai import Enemy
from maze import get_maze

pygame.init()

# ==========================
# SCREEN
# ==========================
WIDTH = 1200
HEIGHT = 800

screen = pygame.display.set_mode(
    (WIDTH, HEIGHT)
)

pygame.display.set_caption(
    "AI Maze Escape - Smart Intelligence Game"
)

clock = pygame.time.Clock()

# ==========================
# PROFESSIONAL COLOR SCHEME
# ==========================
# Dark mode with gradient colors
BG_DARK = (10, 15, 25)
BG_ACCENT = (20, 30, 50)
GRID = (25, 40, 70)

# Neon colors for professional look
NEON_CYAN = (0, 255, 200)
NEON_MAGENTA = (255, 0, 150)
NEON_YELLOW = (255, 220, 0)
NEON_GREEN = (50, 255, 100)
NEON_BLUE = (0, 150, 255)
NEON_RED = (255, 50, 100)

GOAL_COLOR = NEON_GREEN
TEXT_COLOR = (240, 245, 255)
MENU_COLOR = NEON_CYAN
BUTTON_HOVER = NEON_YELLOW
ENEMY_COLOR = NEON_RED

# ==========================
# FONT
# ==========================
font = pygame.font.SysFont(
    "Arial", 45, bold=True
)

small_font = pygame.font.SysFont(
    "Arial", 22
)

title_font = pygame.font.SysFont(
    "Arial", 80, bold=True
)

button_font = pygame.font.SysFont(
    "Arial", 32, bold=True
)

subtitle_font = pygame.font.SysFont(
    "Arial", 28, bold=True
)

# ==========================
# GAME STATES
# ==========================
MENU = 0
PLAYING = 1
GAME_OVER = 2
WIN = 3
LOADING = 4

game_state = MENU
menu_animation = 0

# ==========================
# OBJECTS
# ==========================
player = Player(50, 50)

enemy = Enemy(1050, 100)

walls = get_maze()

goal = pygame.Rect(
    1080, 700,
    40, 40
)

# ==========================
# GAME VARIABLES
# ==========================
score = 0
time_limit = 180
difficulty = 1  # AI Difficulty level

game_over = False
won = False

start_ticks = pygame.time.get_ticks()
win_time = 0
time_taken = 0

# ==========================
# PROFESSIONAL UI BUTTONS
# ==========================
start_button = pygame.Rect(350, 350, 500, 70)
quit_button = pygame.Rect(350, 450, 500, 70)
difficulty_button_easy = pygame.Rect(250, 550, 150, 50)
difficulty_button_hard = pygame.Rect(800, 550, 150, 50)


# ==========================
# HELPER FUNCTIONS
# ==========================
def draw_button(rect, text, color, hover=False):
    """Draw a professional button"""
    button_color = BUTTON_HOVER if hover else color
    
    # Draw button with shadow
    shadow_rect = rect.copy()
    shadow_rect.y += 3
    pygame.draw.rect(screen, (0, 0, 0), shadow_rect, border_radius=12)
    
    # Draw button
    pygame.draw.rect(screen, button_color, rect, border_radius=12)
    pygame.draw.rect(screen, (255, 255, 255), rect, 3, border_radius=12)
    
    # Draw text
    text_surface = button_font.render(text, True, (0, 0, 0) if hover else TEXT_COLOR)
    text_rect = text_surface.get_rect(center=rect.center)
    screen.blit(text_surface, text_rect)


def draw_gradient_background():
    """Draw gradient background"""
    for y in range(HEIGHT):
        color_value = int(10 + (y / HEIGHT) * 15)
        pygame.draw.line(
            screen,
            (color_value, color_value + 5, color_value + 15),
            (0, y),
            (WIDTH, y)
        )


def draw_glowing_text(text, font_obj, color, x, y, glow=True):
    """Draw text with glow effect"""
    if glow:
        # Draw glow
        for offset in range(15, 0, -3):
            glow_color = tuple(int(c * (1 - offset/15) * 0.3) for c in color)
            glow_text = font_obj.render(text, True, glow_color)
            glow_rect = glow_text.get_rect(center=(x, y))
            glow_rect.inflate_ip(offset * 2, offset * 2)
            screen.blit(glow_text, glow_rect)
    
    # Draw main text
    main_text = font_obj.render(text, True, color)
    main_rect = main_text.get_rect(center=(x, y))
    screen.blit(main_text, main_rect)


# ==========================
# RESTART GAME
# ==========================
def restart_game():

    global game_over
    global won
    global start_ticks
    global game_state

    player.rect.x = 50
    player.rect.y = 50

    enemy.rect.x = 1050
    enemy.rect.y = 100
    
    # Increase difficulty on restart
    enemy.chase_speed = 3.5 + (0.5 * difficulty)

    game_over = False
    won = False

    game_state = PLAYING
    start_ticks = pygame.time.get_ticks()


# ==========================
# START GAME
# ==========================
def start_game(diff=1):
    global game_state
    global start_ticks
    global difficulty
    
    difficulty = diff
    game_state = PLAYING
    start_ticks = pygame.time.get_ticks()
    
    player.rect.x = 50
    player.rect.y = 50
    
    enemy.rect.x = 1050
    enemy.rect.y = 100
    
    # Set enemy speed based on difficulty
    enemy.chase_speed = 3.5 + (0.5 * difficulty)


# ==========================
# MAIN LOOP
# ==========================
running = True

def draw_menu():
    """Draw professional main menu"""
    global menu_animation
    
    draw_gradient_background()
    
    menu_animation = (menu_animation + 1) % 360
    
    # Animated title with glow
    draw_glowing_text(
        "AI MAZE ESCAPE",
        title_font,
        NEON_CYAN,
        WIDTH // 2,
        100,
        glow=True
    )
    
    # Subtitle
    subtitle = subtitle_font.render(
        "Intelligent AI-Powered Maze Game",
        True,
        NEON_YELLOW
    )
    screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 190))
    
    # Instructions
    instr_font = pygame.font.SysFont("Arial", 20)
    instructions = [
        "⬅️ ➡️ ⬆️ ⬇️ Arrow Keys to Move",
        "🎯 Reach the Green Goal",
        "🚨 Avoid the Red AI Enemy",
        "🧠 AI Learns Your Movement Patterns"
    ]
    
    y_pos = 270
    for instr in instructions:
        instr_text = instr_font.render(instr, True, TEXT_COLOR)
        screen.blit(instr_text, (WIDTH // 2 - instr_text.get_width() // 2, y_pos))
        y_pos += 35
    
    # Buttons
    mouse_pos = pygame.mouse.get_pos()
    start_hover = start_button.collidepoint(mouse_pos)
    quit_hover = quit_button.collidepoint(mouse_pos)
    
    draw_button(start_button, "START GAME", NEON_CYAN, start_hover)
    draw_button(quit_button, "EXIT", NEON_RED, quit_hover)
    
    # Footer
    footer = small_font.render(
        "Powered by Advanced AI • Professional Game Engine",
        True,
        NEON_MAGENTA
    )
    screen.blit(footer, (WIDTH // 2 - footer.get_width() // 2, HEIGHT - 40))


def draw_win_screen(time_taken, score):
    """Draw professional win screen"""
    draw_gradient_background()
    
    # Victory animation
    draw_glowing_text(
        "🏆 VICTORY! 🏆",
        title_font,
        NEON_GREEN,
        WIDTH // 2,
        80,
        glow=True
    )
    
    # Subtitle
    subtitle = subtitle_font.render(
        "You Outsmarted the AI!",
        True,
        NEON_YELLOW
    )
    screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 170))
    
    # Stats box
    stats_y = 280
    stats_spacing = 80
    
    # Time stat
    time_box = pygame.Rect(150, stats_y, 350, 60)
    pygame.draw.rect(screen, NEON_BLUE, time_box, border_radius=10)
    pygame.draw.rect(screen, NEON_CYAN, time_box, 3, border_radius=10)
    time_text = font.render(f"⏱️ Time: {int(time_taken)}s", True, TEXT_COLOR)
    time_rect = time_text.get_rect(center=time_box.center)
    screen.blit(time_text, time_rect)
    
    # Score stat
    score_box = pygame.Rect(700, stats_y, 350, 60)
    pygame.draw.rect(screen, NEON_MAGENTA, score_box, border_radius=10)
    pygame.draw.rect(screen, NEON_YELLOW, score_box, 3, border_radius=10)
    score_text = font.render(f"⭐ Score: {score}", True, TEXT_COLOR)
    score_rect = score_text.get_rect(center=score_box.center)
    screen.blit(score_text, score_rect)
    
    # Difficulty info
    diff_text = small_font.render(
        f"Difficulty: {'🔥 HARD' if difficulty > 1 else '⚡ NORMAL'}",
        True,
        NEON_YELLOW
    )
    screen.blit(diff_text, (WIDTH // 2 - diff_text.get_width() // 2, 440))
    
    # Buttons
    mouse_pos = pygame.mouse.get_pos()
    play_again_hover = start_button.collidepoint(mouse_pos)
    menu_hover = quit_button.collidepoint(mouse_pos)
    
    draw_button(start_button, "PLAY AGAIN", NEON_GREEN, play_again_hover)
    draw_button(quit_button, "MAIN MENU", NEON_CYAN, menu_hover)


def draw_game_over_screen(time_taken):
    """Draw game over screen"""
    draw_gradient_background()
    
    # Game over text
    draw_glowing_text(
        "⚠️ GAME OVER ⚠️",
        title_font,
        NEON_RED,
        WIDTH // 2,
        100,
        glow=True
    )
    
    # Reason
    subtitle = subtitle_font.render(
        "Caught by the AI Enemy!",
        True,
        NEON_YELLOW
    )
    screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 200))
    
    # Time lasted
    time_lasted = font.render(
        f"Time Lasted: {int(time_taken)}s",
        True,
        NEON_CYAN
    )
    screen.blit(time_lasted, (WIDTH // 2 - time_lasted.get_width() // 2, 320))
    
    # AI message
    ai_msg = small_font.render(
        "The AI successfully predicted your movements",
        True,
        NEON_MAGENTA
    )
    screen.blit(ai_msg, (WIDTH // 2 - ai_msg.get_width() // 2, 400))
    
    # Buttons
    mouse_pos = pygame.mouse.get_pos()
    retry_hover = start_button.collidepoint(mouse_pos)
    menu_hover = quit_button.collidepoint(mouse_pos)
    
    draw_button(start_button, "RETRY", NEON_YELLOW, retry_hover)
    draw_button(quit_button, "MAIN MENU", NEON_CYAN, menu_hover)


while running:

    if game_state == MENU:
        draw_menu()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                if start_button.collidepoint(mouse_pos):
                    start_game(1)
                if quit_button.collidepoint(mouse_pos):
                    running = False
    
    elif game_state == PLAYING:
        # Draw background
        draw_gradient_background()

        # GRID
        for x in range(0, WIDTH, 40):
            pygame.draw.line(
                screen,
                GRID,
                (x, 0),
                (x, HEIGHT),
                1
            )

        for y in range(0, HEIGHT, 40):
            pygame.draw.line(
                screen,
                GRID,
                (0, y),
                (WIDTH, y),
                1
            )

        # EVENTS
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_r:
                    restart_game()
                
                if event.key == pygame.K_ESCAPE:
                    game_state = MENU

        # TIMER
        seconds = time_limit - (
            pygame.time.get_ticks()
            - start_ticks
        ) // 1000

        if seconds <= 0:
            game_over = True

        keys = pygame.key.get_pressed()

        # MOVE
        if not game_over and not won:
            player.move(keys, walls)
            enemy.move(walls, player)

        # GAME OVER (Enemy collision)
        if player.rect.colliderect(enemy.rect):
            game_over = True
            time_taken = (pygame.time.get_ticks() - start_ticks) / 1000

        # WIN (Goal collision)
        if player.rect.colliderect(goal) and not won:
            won = True
            time_taken = (pygame.time.get_ticks() - start_ticks) / 1000
            score = max(0, 100 + int(time_limit - time_taken) + (difficulty * 50))
            game_state = WIN

        # DRAW WALLS with glow
        for wall in walls:
            pygame.draw.rect(
                screen,
                (100, 120, 150),
                wall
            )
            pygame.draw.rect(
                screen,
                (150, 170, 200),
                wall,
                2
            )

        player.draw(screen)
        enemy.draw(screen)

        # Draw goal with glow effect
        pygame.draw.rect(
            screen,
            GOAL_COLOR,
            goal,
            border_radius=8
        )
        pygame.draw.rect(
            screen,
            NEON_YELLOW,
            goal,
            3,
            border_radius=8
        )

        # UI Panel (Top bar)
        ui_bg = pygame.Rect(0, 0, WIDTH, 70)
        pygame.draw.rect(screen, BG_ACCENT, ui_bg)
        pygame.draw.line(screen, NEON_CYAN, (0, 70), (WIDTH, 70), 2)
        
        # Score display
        score_text = font.render(
            f"Score: {score}",
            True,
            NEON_YELLOW
        )
        screen.blit(score_text, (30, 15))

        # Timer display
        timer_color = NEON_RED if seconds < 30 else NEON_CYAN
        timer_text = font.render(
            f"Time: {seconds}s",
            True,
            timer_color
        )
        screen.blit(timer_text, (WIDTH - 280, 15))
        
        # Difficulty indicator
        difficulty_text = small_font.render(
            f"Difficulty: {'🔥 HARD' if difficulty > 1 else '⚡ NORMAL'}",
            True,
            NEON_GREEN
        )
        screen.blit(difficulty_text, (WIDTH // 2 - difficulty_text.get_width() // 2, 20))

        # GAME OVER display
        if game_over and not won:
            game_over_overlay = pygame.Surface((WIDTH, HEIGHT))
            game_over_overlay.set_alpha(200)
            game_over_overlay.fill((0, 0, 0))
            screen.blit(game_over_overlay, (0, 0))
            
            game_state = GAME_OVER

    elif game_state == GAME_OVER:
        draw_game_over_screen(time_taken)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                if start_button.collidepoint(mouse_pos):
                    restart_game()
                if quit_button.collidepoint(mouse_pos):
                    game_state = MENU
                    game_over = False
                    won = False
    
    elif game_state == WIN:
        draw_win_screen(time_taken, score)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                if start_button.collidepoint(mouse_pos):
                    restart_game()
                if quit_button.collidepoint(mouse_pos):
                    game_state = MENU
                    game_over = False
                    won = False

    pygame.display.update()
    clock.tick(60)

pygame.quit()
sys.exit()