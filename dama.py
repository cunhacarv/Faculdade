
import pygame
import sys
import random
import os

# Configurações
WIDTH, HEIGHT = 600, 600
ROWS, COLS = 8, 8
SQUARE_SIZE = WIDTH // COLS


# Cores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREY = (128, 128, 128)
BLUE = (0, 0, 255)


# Carregar coroa de arquivo local
CROWN_PATH = os.path.join(os.path.dirname(__file__), 'crown.png')
try:
    CROWN = pygame.transform.scale(pygame.image.load(CROWN_PATH), (44, 25))
except Exception as e:
    # Se não encontrar a imagem, cria um Surface vazio
    CROWN = pygame.Surface((44, 25), pygame.SRCALPHA)
    print(f"Aviso: Imagem da coroa não encontrada em {CROWN_PATH}. O jogo funcionará sem a coroa.")

pygame.init()
try:
    pygame.mixer.init()
except Exception:
    print("Aviso: Não foi possível inicializar o mixer de áudio. Sons desativados.")


# Sons
SOUND_PATH = os.path.join(os.path.dirname(__file__), 'sounds')
def load_sound(filename):
    path = os.path.join(SOUND_PATH, filename)
    try:
        return pygame.mixer.Sound(path)
    except Exception:
        return None

SOUND_MOVE = load_sound('move.wav')
SOUND_CAPTURE = load_sound('capture.wav')
SOUND_WIN = load_sound('win.wav')

# Placar global
score = {"Azul": 0, "Vermelho": 0}

# Largura da barra lateral para botões e placar
SIDEBAR_WIDTH = 200

# Definir WIN globalmente já com espaço para os botões
WIN = pygame.display.set_mode((WIDTH + SIDEBAR_WIDTH, HEIGHT))
pygame.display.set_caption('Jogo de Dama')

class Piece:
    PADDING = 15
    OUTLINE = 2

    def __init__(self, row, col, color):
        self.row = row
        self.col = col
        self.color = color
        self.king = False

    def make_king(self):
        self.king = True

    def draw(self, win):
        radius = SQUARE_SIZE//2 - self.PADDING
        pygame.draw.circle(win, GREY, (self.x, self.y), radius + self.OUTLINE)
        pygame.draw.circle(win, self.color, (self.x, self.y), radius)
        if self.king:
            win.blit(CROWN, (self.x - CROWN.get_width()//2, self.y - CROWN.get_height()//2))

    def move(self, row, col):
        self.row = row
        self.col = col
        if SOUND_MOVE:
            SOUND_MOVE.play()

    @property
    def x(self):
        return self.col * SQUARE_SIZE + SQUARE_SIZE // 2

    @property
    def y(self):
        return self.row * SQUARE_SIZE + SQUARE_SIZE // 2

class Board:
    def __init__(self):
        self.board = []
        self.selected_piece = None
        self.create_board()

    def draw_squares(self, win):
        win.fill(BLACK)
        for row in range(ROWS):
            for col in range(row % 2, COLS, 2):
                pygame.draw.rect(win, WHITE, (row*SQUARE_SIZE, col*SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

    def create_board(self):
        for row in range(ROWS):
            self.board.append([])
            for col in range(COLS):
                if col % 2 == ((row + 1) % 2):
                    if row < 3:
                        self.board[row].append(Piece(row, col, RED))
                    elif row > 4:
                        self.board[row].append(Piece(row, col, BLUE))
                    else:
                        self.board[row].append(0)
                else:
                    self.board[row].append(0)

    def draw(self, win):
        self.draw_squares(win)
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board[row][col]
                if piece != 0:
                    piece.draw(win)

    def move(self, piece, row, col):
        self.board[piece.row][piece.col], self.board[row][col] = 0, piece
        piece.move(row, col)
        if (piece.color == BLUE and row == 0) or (piece.color == RED and row == ROWS - 1):
            piece.make_king()

    def get_piece(self, row, col):
        return self.board[row][col]

    def remove(self, pieces):
        for piece in pieces:
            self.board[piece.row][piece.col] = 0
        if pieces and SOUND_CAPTURE:
            SOUND_CAPTURE.play()

    def get_valid_moves(self, piece):
        moves = {}
        left = piece.col - 1
        right = piece.col + 1
        row = piece.row

        if piece.color == BLUE or piece.king:
            moves.update(self._traverse_left(row - 1, max(row - 3, -1), -1, piece.color, left))
            moves.update(self._traverse_right(row - 1, max(row - 3, -1), -1, piece.color, right))
        if piece.color == RED or piece.king:
            moves.update(self._traverse_left(row + 1, min(row + 3, ROWS), 1, piece.color, left))
            moves.update(self._traverse_right(row + 1, min(row + 3, ROWS), 1, piece.color, right))
        return moves

    def _traverse_left(self, start, stop, step, color, left, skipped=None):
        if skipped is None:
            skipped = []
        moves = {}
        last = []
        for r in range(start, stop, step):
            if left < 0:
                break
            current = self.board[r][left]
            if current == 0:
                if skipped and not last:
                    break
                elif skipped:
                    moves[(r, left)] = last + skipped
                else:
                    moves[(r, left)] = last
                if last:
                    break
            elif current.color == color:
                break
            else:
                last = [current]
            left -= 1
        return moves
    def _traverse_right(self, start, stop, step, color, right, skipped=None):
        if skipped is None:
            skipped = []
        moves = {}
        last = []
        for r in range(start, stop, step):
            if right >= COLS:
                break
            current = self.board[r][right]
            if current == 0:
                if skipped and not last:
                    break
                elif skipped:
                    moves[(r, right)] = last + skipped
                else:
                    moves[(r, right)] = last
                if last:
                    break
            elif current.color == color:
                break
            else:
                last = [current]
            right += 1
        return moves

    def winner(self):
        red_left = blue_left = 0
        for row in self.board:
            for piece in row:
                if piece != 0:
                    if piece.color == RED:
                        red_left += 1
                    else:
                        blue_left += 1
        if red_left <= 0:
            return "Azul"
        elif blue_left <= 0:
            return "Vermelho"
        return None

class Game:
    def __init__(self, win, difficulty):
        self._init()
        self.win = win
        self.difficulty = difficulty

    def _init(self):
        self.selected = None
        self.board = Board()
        self.turn = BLUE
        self.valid_moves = {}

    def update(self):
        self.board.draw(self.win)
        self.draw_valid_moves(self.valid_moves)
        pygame.display.update()

    def reset(self):
        self._init()

    def select(self, row, col):
        if self.selected:
            result = self._move(row, col)
            if not result:
                self.selected = None
                self.select(row, col)
        piece = self.board.get_piece(row, col)
        if piece != 0 and piece.color == self.turn:
            self.selected = piece
            self.valid_moves = self.board.get_valid_moves(piece)
            return True
        return False

    def _move(self, row, col):
        piece = self.board.get_piece(row, col)
        if self.selected and (row, col) in self.valid_moves:
            self.board.move(self.selected, row, col)
            skipped = self.valid_moves[(row, col)]
            if skipped:
                self.board.remove(skipped)
            self.change_turn()
        else:
            return False
        return True

    def draw_valid_moves(self, moves):
        for move in moves:
            row, col = move
            pygame.draw.circle(self.win, GREY, (col * SQUARE_SIZE + SQUARE_SIZE // 2, row * SQUARE_SIZE + SQUARE_SIZE // 2), 15)

    def change_turn(self):
        self.valid_moves = {}
        self.turn = RED if self.turn == BLUE else BLUE

    def get_board(self):
        return self.board

    def ai_move(self):
        # Nível fácil: movimento aleatório
        if self.difficulty == 'Fácil':
            self.ai_move_easy()
        else:
            best_move = None
            best_piece = None
            best_skipped = None
            max_captures = 0
            for row in self.board.board:
                for piece in row:
                    if piece != 0 and piece.color == RED:
                        moves = self.board.get_valid_moves(piece)
                        for move, skipped in moves.items():
                            if len(skipped) > max_captures:
                                max_captures = len(skipped)
                                best_move = move
                                best_piece = piece
                                best_skipped = skipped
            if best_move:
                self.board.move(best_piece, best_move[0], best_move[1])
                self.board.remove(best_skipped)
                self.change_turn()
            else:
                self.ai_move_easy()

    def ai_move_easy(self):
        pieces = [p for row in self.board.board for p in row if p != 0 and p.color == RED]
        random.shuffle(pieces)
        for piece in pieces:
            moves = self.board.get_valid_moves(piece)
            if moves:
                move = random.choice(list(moves.keys()))
                self.board.move(piece, move[0], move[1])
                if moves[move]:
                    self.board.remove(moves[move])
                self.change_turn()
                break

def get_row_col_from_mouse(pos):
    x, y = pos
    row = y // SQUARE_SIZE
    col = x // SQUARE_SIZE
    return row, col

def main():

    run = True
    clock = pygame.time.Clock()
    font = pygame.font.SysFont('Arial', 32)
    small_font = pygame.font.SysFont('Arial', 24)

    difficulty = None
    modo_2j = False
    global score

    # Tela de seleção de modo
    while difficulty is None:
        WIN.fill(BLACK)
        txt = font.render('Escolha o modo de jogo:', True, WHITE)
        easy = font.render('1 - Fácil (vs IA)', True, WHITE)
        hard = font.render('2 - Difícil (vs IA)', True, WHITE)
        two_players = font.render('3 - Dois Jogadores', True, WHITE)
        WIN.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 100))
        WIN.blit(easy, (WIDTH//2 - easy.get_width()//2, HEIGHT//2 - 40))
        WIN.blit(hard, (WIDTH//2 - hard.get_width()//2, HEIGHT//2 + 20))
        WIN.blit(two_players, (WIDTH//2 - two_players.get_width()//2, HEIGHT//2 + 80))
        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    difficulty = 'Fácil'
                elif event.key == pygame.K_2:
                    difficulty = 'Difícil'
                elif event.key == pygame.K_3:
                    difficulty = '2J'
                    modo_2j = True

    game = Game(WIN, difficulty)

    # Botão de reiniciar ao lado do tabuleiro
    button_restart_rect = pygame.Rect(WIDTH + 30, 100, 150, 40)
    button_restart_color = (70, 130, 180)
    button_restart_hover = (100, 180, 255)
    # Botão de maximizar ao lado do tabuleiro
    button_max_rect = pygame.Rect(WIDTH + 30, 160, 150, 40)
    button_max_color = (34, 139, 34)
    button_max_hover = (60, 200, 60)

    # WIN já está definido globalmente

    while run:
        clock.tick(60)
        winner = game.board.winner()
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()

        if winner:
            if SOUND_WIN:
                SOUND_WIN.play()
            score[winner] += 1
            WIN.fill(BLACK)
            winner_txt = font.render(f'Vencedor: {winner}', True, WHITE)
            WIN.blit(winner_txt, (WIDTH//2 - winner_txt.get_width()//2, HEIGHT//2))
            placar_txt = small_font.render(f"Placar - Azul: {score['Azul']}  Vermelho: {score['Vermelho']}", True, WHITE)
            WIN.blit(placar_txt, (WIDTH//2 - placar_txt.get_width()//2, HEIGHT//2 + 50))
            # Botões ao lado do tabuleiro
            pygame.draw.rect(WIN, button_restart_hover if button_restart_rect.collidepoint(mouse_pos) else button_restart_color, button_restart_rect, border_radius=8)
            btn_restart_txt = small_font.render("Reiniciar", True, WHITE)
            WIN.blit(btn_restart_txt, (button_restart_rect.x + (button_restart_rect.width-btn_restart_txt.get_width())//2, button_restart_rect.y + (button_restart_rect.height-btn_restart_txt.get_height())//2))
            pygame.draw.rect(WIN, button_max_hover if button_max_rect.collidepoint(mouse_pos) else button_max_color, button_max_rect, border_radius=8)
            btn_max_txt = small_font.render("Maximizar", True, WHITE)
            WIN.blit(btn_max_txt, (button_max_rect.x + (button_max_rect.width-btn_max_txt.get_width())//2, button_max_rect.y + (button_max_rect.height-btn_max_txt.get_height())//2))
            pygame.display.update()
            waiting_restart = True
            while waiting_restart:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        if button_restart_rect.collidepoint(event.pos):
                            game.reset()
                            waiting_restart = False
                            run = True
                            break
                        if button_max_rect.collidepoint(event.pos):
                            pygame.display.toggle_fullscreen()
            continue


        if not modo_2j and game.turn == RED:
            pygame.time.delay(500)
            game.ai_move()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                # Clique no botão de reiniciar ao lado do tabuleiro
                if button_restart_rect.collidepoint(event.pos):
                    game.reset()
                    break
                # Clique no botão de maximizar
                if button_max_rect.collidepoint(event.pos):
                    pygame.display.toggle_fullscreen()
                    break
                # Jogada de ambos os jogadores no modo 2J
                if modo_2j or game.turn == BLUE:
                    pos = pygame.mouse.get_pos()
                    row, col = get_row_col_from_mouse(pos)
                    game.select(row, col)
        # Exibe placar durante o jogo
        game.update()
        placar_txt = small_font.render(f"Placar - Azul: {score['Azul']}  Vermelho: {score['Vermelho']}", True, WHITE)
        WIN.blit(placar_txt, (10, 10))
        # Desenha botões ao lado do tabuleiro
        pygame.draw.rect(WIN, button_restart_hover if button_restart_rect.collidepoint(mouse_pos) else button_restart_color, button_restart_rect, border_radius=8)
        btn_restart_txt = small_font.render("Reiniciar", True, WHITE)
        WIN.blit(btn_restart_txt, (button_restart_rect.x + (button_restart_rect.width-btn_restart_txt.get_width())//2, button_restart_rect.y + (button_restart_rect.height-btn_restart_txt.get_height())//2))
        pygame.draw.rect(WIN, button_max_hover if button_max_rect.collidepoint(mouse_pos) else button_max_color, button_max_rect, border_radius=8)
        btn_max_txt = small_font.render("Maximizar", True, WHITE)
        WIN.blit(btn_max_txt, (button_max_rect.x + (button_max_rect.width-btn_max_txt.get_width())//2, button_max_rect.y + (button_max_rect.height-btn_max_txt.get_height())//2))
        pygame.display.update()

    pygame.quit()



if __name__ == '__main__':
    main()