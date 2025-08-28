#Riya Elizabet Stanly
#CS580

import numpy as np       # Used for managing the game board as a matrix
import pygame            # GUI and drawing library used for visualizing the game
import sys               # For exiting the game
import time              # To measure time taken for each game
import math              # For infinity values used in Minimax
import random            # Used to randomly choose among valid moves

#Game Settings
ROW_COUNT = 6
COLUMN_COUNT = 7
SQUARESIZE = 100
RADIUS = int(SQUARESIZE / 2 - 5)

# Colors
BLACK = (0, 0, 0)           # For player disc
WHITE = (255, 255, 255)     # For agent disc
GREY = (160, 160, 160)      # Empty slot circles

#GUI Setup Menu
def display_gui_menu():
    # Initialize Pygame
    pygame.init()
    screen = pygame.display.set_mode((600, 400))
    pygame.display.set_caption("Square-in-4 Setup")
    font = pygame.font.SysFont("Calibri", 24)
    clock = pygame.time.Clock()

    # Different shades of yellow for the board
    yellow_colors = [
        ("Light Yellow", (255, 255, 224)), ("Lemon Chiffon", (255, 250, 205)),
        ("Light Goldenrod", (250, 250, 210)), ("Papaya Whip", (255, 239, 213)),
        ("Moccasin", (255, 228, 181)), ("Peach Puff", (255, 218, 185)),
        ("Pale Goldenrod", (238, 232, 170)), ("Khaki", (240, 230, 140)),
        ("Dark Khaki", (189, 183, 107)), ("Gold", (255, 215, 0)),
        ("Goldenrod", (218, 165, 32)), ("Dark Goldenrod", (184, 134, 11)),
        ("Yellow", (255, 255, 0)), ("Canary", (255, 255, 153)),
        ("Flax", (238, 220, 130))
    ]

    # Default user inputs
    player_name, current_input = "", ""
    depth, first_player = 1, "Player"
    selected_color_index, step = 0, 0
    running = True

    # Step-by-step interactive GUI setup for player
    while running:
        screen.fill((200, 200, 200))
        if step == 0:
            # Input player name
            msg = font.render("Enter Player Name: " + current_input, True, (0, 0, 0))
            screen.blit(msg, (50, 150))
        elif step == 1:
            # Select Minimax search depth (difficulty)
            msg = font.render(f"Select Depth (1-5): {depth}", True, (0, 0, 0))
            screen.blit(msg, (50, 150))
        elif step == 2:
            # Choose who plays first
            prompt = font.render("Who plays first? (P=Player / A=Agent)", True, (0, 0, 0))
            selected = font.render("Selected: " + first_player, True, (0, 0, 0))
            screen.blit(prompt, (50, 130)); screen.blit(selected, (50, 180))
        elif step == 3:
            # Choose board background color
            prompt = font.render("Select Board Color (<-- / --> then ENTER)", True, (0, 0, 0))
            selected = font.render("Color: " + yellow_colors[selected_color_index][0], True, yellow_colors[selected_color_index][1])
            screen.blit(prompt, (50, 130)); screen.blit(selected, (50, 180))

        # Capture user interactions
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            # Step 0: Name input logic
            if step == 0 and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and current_input.strip():
                    player_name = current_input.strip(); step += 1
                elif event.key == pygame.K_BACKSPACE:
                    current_input = current_input[:-1]
                else:
                    current_input += event.unicode
            # Step 1: Depth input logic
            elif step == 1 and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    step += 1
                elif event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5]:
                    depth = int(event.unicode)
            # Step 2: Who plays first
            elif step == 2 and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    first_player = "Player"; step += 1
                elif event.key == pygame.K_a:
                    first_player = "Agent"; step += 1
            # Step 3: Board color selection
            elif step == 3 and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    selected_color_index = (selected_color_index - 1) % len(yellow_colors)
                elif event.key == pygame.K_RIGHT:
                    selected_color_index = (selected_color_index + 1) % len(yellow_colors)
                elif event.key == pygame.K_RETURN:
                    running = False

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()
    return player_name, depth, first_player, yellow_colors[selected_color_index][1]

#Display Winner on GUI
def show_winner_message(screen, message):
    pygame.font.init()
    pygame.draw.rect(screen, (0, 0, 0), (0, 0, COLUMN_COUNT * SQUARESIZE, SQUARESIZE))

    font = pygame.font.SysFont("monospace", 30)  # Clean readable font
    text_surface = font.render(message, True, (255, 255, 255))
    text_rect = text_surface.get_rect(center=(COLUMN_COUNT * SQUARESIZE // 2, SQUARESIZE // 2))
    screen.blit(text_surface, text_rect)
    pygame.display.update()

# Board and Game Logic
def create_board(): return np.zeros((ROW_COUNT, COLUMN_COUNT))

def drop_piece(board, row, col, piece): board[row][col] = piece

def is_valid_location(board, col): 
    return bool(board[ROW_COUNT - 1][col] == 0)

def get_next_open_row(board, col): return next(r for r in range(ROW_COUNT) if board[r][col] == 0)

# Check for square-in-4 win condition (2x2 square)
def square_in_4(board, piece):
    for r in range(ROW_COUNT-1):
        for c in range(COLUMN_COUNT-1):
            if all(board[r+i//2][c+i%2] == piece for i in range(4)): return True
    return False

# Evaluate potential of 2x2 blocks
def evaluate_window(window, piece):
    opp = 1 if piece == 2 else 2
    return window.count(piece) * 10 - window.count(opp) * 8

# Score full board position based on square potential
def score_position(board, piece):
    return sum(
        evaluate_window(
            [board[r][c], board[r+1][c], board[r][c+1], board[r+1][c+1]], piece
        )
        for r in range(ROW_COUNT-1)
        for c in range(COLUMN_COUNT-1)
    )

def get_valid_locations(board): return [c for c in range(COLUMN_COUNT) if is_valid_location(board, c)]
def is_terminal_node(board): return square_in_4(board, 1) or square_in_4(board, 2) or not get_valid_locations(board)

#Alpha-Beta Minimax
def minimax(board, depth, alpha, beta, maximizing, piece):
    valid = get_valid_locations(board)
    if depth == 0 or is_terminal_node(board):
        if square_in_4(board, piece): return None, 100000
        elif square_in_4(board, 1 if piece == 2 else 2): return None, -100000
        return None, score_position(board, piece)

    best_col = random.choice(valid)  # Just in case all scores tie
    if maximizing:
        value = -math.inf
        for col in valid:
            row = get_next_open_row(board, col)
            temp = board.copy(); drop_piece(temp, row, col, piece)
            _, score = minimax(temp, depth-1, alpha, beta, False, piece)
            if score > value: value, best_col = score, col
            alpha = max(alpha, value)
            if alpha >= beta: break  # Prune the rest
    else:
        value = math.inf
        for col in valid:
            row = get_next_open_row(board, col)
            temp = board.copy(); drop_piece(temp, row, col, 1 if piece == 2 else 2)
            _, score = minimax(temp, depth-1, alpha, beta, True, piece)
            if score < value: value, best_col = score, col
            beta = min(beta, value)
            if alpha >= beta: break
    return best_col, value

#Draw Pygame Board
def draw_board(board, screen, board_color):
    for c in range(COLUMN_COUNT):
        for r in range(ROW_COUNT):
            pygame.draw.rect(screen, board_color, (c*SQUARESIZE, r*SQUARESIZE+SQUARESIZE, SQUARESIZE, SQUARESIZE))
            pygame.draw.circle(screen, GREY, (int(c*SQUARESIZE+SQUARESIZE/2), int(r*SQUARESIZE+SQUARESIZE+SQUARESIZE/2)), RADIUS)

    for c in range(COLUMN_COUNT):
        for r in range(ROW_COUNT):
            center = (int(c*SQUARESIZE+SQUARESIZE/2), height - int(r*SQUARESIZE+SQUARESIZE/2))
            if board[r][c] == 1: pygame.draw.circle(screen, BLACK, center, RADIUS)
            elif board[r][c] == 2: pygame.draw.circle(screen, WHITE, center, RADIUS)
    pygame.display.update()

#MAIN GAME LOOP
if __name__ == "__main__":
    pygame.init()
    FONT = pygame.font.SysFont("monospace", 40)
    board = create_board()

    # Get all setup values from the GUI
    player_name, depth, first_player, board_color = display_gui_menu()
    player_piece = 1 if first_player == "Player" else 2
    agent_piece = 2 if player_piece == 1 else 1

    # Setup screen and board visuals
    width = COLUMN_COUNT * SQUARESIZE
    height = (ROW_COUNT + 1) * SQUARESIZE
    screen = pygame.display.set_mode((width, height))
    draw_board(board, screen, board_color)
    pygame.display.update()

    game_over, turn, moves = False, 0 if first_player == "Player" else 1, 0
    start_time = time.time()

    while not game_over:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            if turn == 0 and event.type == pygame.MOUSEBUTTONDOWN:
                # Player clicks a column
                x = event.pos[0]
                col = int(x / SQUARESIZE)
                if is_valid_location(board, col):
                    row = get_next_open_row(board, col)
                    drop_piece(board, row, col, player_piece); moves += 1
                    if square_in_4(board, player_piece):
                        msg = f"{player_name} wins! Time: {time.time() - start_time:.2f}s Moves: {moves}"
                        show_winner_message(screen, msg); game_over = True
                    draw_board(board, screen, board_color); turn = 1

        if turn == 1 and not game_over:
            # Agent plays automatically using Minimax
            col, _ = minimax(board, depth, -math.inf, math.inf, True, agent_piece)
            if is_valid_location(board, col):
                row = get_next_open_row(board, col)
                drop_piece(board, row, col, agent_piece); moves += 1
                if square_in_4(board, agent_piece):
                    msg = f"Agent wins! Time: {time.time() - start_time:.2f}s Moves: {moves}"
                    show_winner_message(screen, msg); game_over = True
                draw_board(board, screen, board_color); turn = 0

        if game_over:
            pygame.time.wait(5000)  # Show result for 5 seconds before quitting
