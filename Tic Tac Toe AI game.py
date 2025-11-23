#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import pygame
import sys
import time

pygame.init()

# Screen setup
WIDTH, HEIGHT = 600, 700
LINE_WIDTH = 10
BOARD_ROWS, BOARD_COLS = 3, 3
SQUARE_SIZE = WIDTH // BOARD_COLS
CIRCLE_RADIUS = SQUARE_SIZE // 3
CIRCLE_WIDTH = 12
CROSS_WIDTH = 18
SPACE = SQUARE_SIZE // 4

#  Elegant Colors
BG_COLOR = (167, 199, 231)        # light sky blue
LINE_COLOR = (42, 77, 105)        # royal blue
CIRCLE_COLOR = (244, 211, 94)     # gold
CROSS_COLOR = (27, 38, 59)        # dark navy
WHITE = (255, 255, 255)
BUTTON_COLOR = (55, 120, 160)
BUTTON_HOVER = (70, 150, 200)
TURN_BG = (25, 60, 90)            # soft navy

# Fonts & screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Tic Tac Toe (Minimax AI)')
font = pygame.font.Font(None, 60)
small_font = pygame.font.Font(None, 40)
tiny_font = pygame.font.Font(None, 35)

# Board
board = [[None for _ in range(BOARD_COLS)] for _ in range(BOARD_ROWS)]

def draw_lines():
    for i in range(1, 3):
        pygame.draw.line(screen, LINE_COLOR, (0, i * SQUARE_SIZE), (WIDTH, i * SQUARE_SIZE), LINE_WIDTH)
        pygame.draw.line(screen, LINE_COLOR, (i * SQUARE_SIZE, 0), (i * SQUARE_SIZE, WIDTH), LINE_WIDTH)

def draw_figures():
    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLS):
            if board[row][col] == 'O':
                pygame.draw.circle(screen, CIRCLE_COLOR,
                                   (int(col * SQUARE_SIZE + SQUARE_SIZE / 2),
                                    int(row * SQUARE_SIZE + SQUARE_SIZE / 2)),
                                   CIRCLE_RADIUS, CIRCLE_WIDTH)
            elif board[row][col] == 'X':
                pygame.draw.line(screen, CROSS_COLOR,
                                 (col * SQUARE_SIZE + SPACE, row * SQUARE_SIZE + SQUARE_SIZE - SPACE),
                                 (col * SQUARE_SIZE + SQUARE_SIZE - SPACE, row * SQUARE_SIZE + SPACE), CROSS_WIDTH)
                pygame.draw.line(screen, CROSS_COLOR,
                                 (col * SQUARE_SIZE + SPACE, row * SQUARE_SIZE + SPACE),
                                 (col * SQUARE_SIZE + SQUARE_SIZE - SPACE, row * SQUARE_SIZE + SQUARE_SIZE - SPACE),
                                 CROSS_WIDTH)

def mark_square(row, col, sym): 
    board[row][col] = sym

def available_square(row, col): 
    return board[row][col] is None

def is_board_full(): 
    return all(None not in row for row in board)

def check_winner(sym):
    for row in range(BOARD_ROWS):
        if all(spot == sym for spot in board[row]): return True
    for col in range(BOARD_COLS):
        if all(board[row][col] == sym for row in range(BOARD_ROWS)): return True
    if all(board[i][i] == sym for i in range(BOARD_ROWS)): return True
    if all(board[i][BOARD_ROWS - i - 1] == sym for i in range(BOARD_ROWS)): return True
    return False

# minimax now uses current player roles via global player / ai_player
def minimax(is_maximizing, player_sym, ai_sym):
    # Terminal checks use the chosen symbols
    if check_winner(ai_sym):
        return 1
    if check_winner(player_sym):
        return -1
    if is_board_full():
        return 0

    if is_maximizing:
        best = -float('inf')
        for r in range(BOARD_ROWS):
            for c in range(BOARD_COLS):
                if board[r][c] is None:
                    board[r][c] = ai_sym
                    val = minimax(False, player_sym, ai_sym)
                    board[r][c] = None
                    best = max(best, val)
        return best
    else:
        best = float('inf')
        for r in range(BOARD_ROWS):
            for c in range(BOARD_COLS):
                if board[r][c] is None:
                    board[r][c] = player_sym
                    val = minimax(True, player_sym, ai_sym)
                    board[r][c] = None
                    best = min(best, val)
        return best

def best_move(player_sym, ai_sym):
    best = -float('inf')
    move = None
    for r in range(BOARD_ROWS):
        for c in range(BOARD_COLS):
            if board[r][c] is None:
                board[r][c] = ai_sym
                score = minimax(False, player_sym, ai_sym)
                board[r][c] = None
                if score > best:
                    best = score
                    move = (r, c)
    if move:
        mark_square(move[0], move[1], ai_sym)

def restart():
    global board
    board = [[None for _ in range(BOARD_COLS)] for _ in range(BOARD_ROWS)]
    screen.fill(BG_COLOR)
    draw_lines()

def draw_text_center(text, y, color=WHITE):
    label = font.render(text, True, color)
    screen.blit(label, (WIDTH // 2 - label.get_width() // 2, y))

def button(text, y):
    mouse = pygame.mouse.get_pos()
    click = pygame.mouse.get_pressed()
    rect = pygame.Rect(WIDTH // 2 - 100, y, 200, 60)
    color = BUTTON_HOVER if rect.collidepoint(mouse) else BUTTON_COLOR
    pygame.draw.rect(screen, color, rect, border_radius=15)
    txt = small_font.render(text, True, WHITE)
    screen.blit(txt, (WIDTH // 2 - txt.get_width() // 2, y + 15))
    if rect.collidepoint(mouse) and click[0]:
        return True
    return False

# Game states & control
START, CHOOSE, PLAYING, END = "start", "choose", "playing", "end"
game_state = START
player, ai_player = 'X', 'O'   # will be set on CHOOSE
winner = None
player_turn = True
ai_thinking = False
ai_timer = 0
ai_delay = 0.7
clock = pygame.time.Clock()

while True:
    screen.fill(BG_COLOR)

    if game_state == START:
        draw_text_center("TIC TAC TOE", 150)
        if button("PLAY GAME", 300):
            game_state = CHOOSE

    elif game_state == CHOOSE:
        draw_text_center("Choose Your Symbol", 180)
        if button("Play as X", 300):
            player, ai_player = 'X', 'O'
            restart()
            game_state, player_turn = PLAYING, True
        if button("Play as O", 400):
            player, ai_player = 'O', 'X'
            restart()
            game_state, player_turn = PLAYING, False
            ai_thinking, ai_timer = True, time.time()

    elif game_state == PLAYING:
        draw_lines(); draw_figures()
        # Turn bar
        turn_rect = pygame.Rect(0, WIDTH + 5, WIDTH, 50)
        pygame.draw.rect(screen, TURN_BG, turn_rect)
        turn_label = tiny_font.render("Your Turn" if player_turn else "AI's Turn ", True, WHITE)
        screen.blit(turn_label, (WIDTH // 2 - turn_label.get_width() // 2, WIDTH + 10))

        # Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if player_turn and event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos
                if y < WIDTH:
                    r, c = int(y // SQUARE_SIZE), int(x // SQUARE_SIZE)
                    if available_square(r, c):
                        mark_square(r, c, player)
                        if check_winner(player):
                            winner, game_state = player, END
                        elif is_board_full():
                            winner, game_state = 'Draw', END
                        else:
                            player_turn, ai_thinking, ai_timer = False, True, time.time()

        # AI thinking delay & move (uses chosen ai_player)
        if ai_thinking and (time.time() - ai_timer >= ai_delay):
            best_move(player, ai_player)
            ai_thinking = False
            if check_winner(ai_player):
                winner, game_state = ai_player, END
            elif is_board_full():
                winner, game_state = 'Draw', END
            else:
                player_turn = True

    elif game_state == END:
        draw_lines(); draw_figures()
        if winner == 'Draw':
            msg = "DRAW"
        elif winner == player:
            msg = "YOU WIN!"
        else:
            msg = "YOU LOSE!"
        draw_text_center(msg, 620)
        if button("PLAY AGAIN", 630 - 80):
            restart(); game_state, winner = CHOOSE, None

    # Outside loop quit events
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit(); sys.exit()

    pygame.display.update()
    clock.tick(60)

