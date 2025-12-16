import tkinter as tk
from tkinter import messagebox
import math

# --- CẤU HÌNH AI ---
AI_DEPTH = 2  # Độ sâu tìm kiếm (Để 2 hoặc 3 cho nhanh với Python)
WIN_LENGTH = 5  # Số quân cần để thắng


class CaroAI:
    def __init__(self, board_size):
        self.size = board_size
        self.min_val = -math.inf
        self.max_val = math.inf

    def evaluate_window(self, window, player_piece, opp_piece):
        """Hàm chấm điểm cho một cửa sổ (nhóm 5 ô liên tiếp)"""
        score = 0
        piece_count = window.count(player_piece)
        empty_count = window.count(0)
        opp_count = window.count(opp_piece)

        if piece_count == 5:
            score += 1000000000
        elif piece_count == 4 and empty_count == 1:
            score += 100000
        elif piece_count == 3 and empty_count == 2:
            score += 1000
        elif piece_count == 2 and empty_count == 3:
            score += 100

        # Chặn đối thủ
        if opp_count == 4 and empty_count == 1:
            score -= 200000  # Ưu tiên chặn địch sắp thắng
        elif opp_count == 3 and empty_count == 2:
            score -= 5000

        return score

    def score_position(self, board, piece):
        """Hàm lượng giá toàn bộ bàn cờ"""
        score = 0
        opp_piece = 2 if piece == 1 else 1

        # Duyệt ngang, dọc, chéo để tính điểm
        # 1. Ngang
        for r in range(self.size):
            row_array = board[r]
            for c in range(self.size - WIN_LENGTH + 1):
                window = row_array[c:c + WIN_LENGTH]
                score += self.evaluate_window(window, piece, opp_piece)

        # 2. Dọc
        for c in range(self.size):
            col_array = [board[r][c] for r in range(self.size)]
            for r in range(self.size - WIN_LENGTH + 1):
                window = col_array[r:r + WIN_LENGTH]
                score += self.evaluate_window(window, piece, opp_piece)

        # 3. Chéo chính (\)
        for r in range(self.size - WIN_LENGTH + 1):
            for c in range(self.size - WIN_LENGTH + 1):
                window = [board[r + i][c + i] for i in range(WIN_LENGTH)]
                score += self.evaluate_window(window, piece, opp_piece)

        # 4. Chéo phụ (/)
        for r in range(self.size - WIN_LENGTH + 1):
            for c in range(self.size - WIN_LENGTH + 1):
                window = [board[r + 3 - i][c + i] for i in range(WIN_LENGTH)]  # Fix index cho chéo phụ
                # Logic đơn giản hơn cho chéo phụ để tránh lỗi index:
                window = [board[r + WIN_LENGTH - 1 - i][c + i] for i in range(WIN_LENGTH)]
                score += self.evaluate_window(window, piece, opp_piece)

        return score

    def is_valid_location(self, board, row, col):
        return board[row][col] == 0

    def get_possible_moves(self, board):
        """Tối ưu: Chỉ xét các ô trống nằm cạnh các ô đã đánh (bán kính 1-2 ô)"""
        possible_moves = set()
        for r in range(self.size):
            for c in range(self.size):
                if board[r][c] != 0:  # Nếu ô đã đánh
                    # Lấy các ô xung quanh ô này
                    for i in range(-1, 2):
                        for j in range(-1, 2):
                            if 0 <= r + i < self.size and 0 <= c + j < self.size:
                                if board[r + i][c + j] == 0:
                                    possible_moves.add((r + i, c + j))

        # Nếu bàn cờ trống trơn, đánh vào giữa
        if not possible_moves:
            return [(self.size // 2, self.size // 2)]

        return list(possible_moves)

    def minimax(self, board, depth, alpha, beta, maximizingPlayer):
        valid_locations = self.get_possible_moves(board)
        is_terminal = False  # Kiểm tra xem đã thắng hay chưa (để đơn giản code, ta dựa vào depth hoặc score)

        if depth == 0 or not valid_locations:
            return None, self.score_position(board, 2)  # AI là player 2

        if maximizingPlayer:  # Lượt AI (muốn điểm cao nhất)
            value = self.min_val
            best_move = valid_locations[0]
            for r, c in valid_locations:
                board[r][c] = 2  # AI đi thử
                new_score = self.minimax(board, depth - 1, alpha, beta, False)[1]
                board[r][c] = 0  # Hoàn tác

                if new_score > value:
                    value = new_score
                    best_move = (r, c)
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return best_move, value

        else:  # Lượt Người chơi (AI giả định người chơi sẽ đi nước tốt nhất để dìm điểm AI)
            value = self.max_val
            best_move = valid_locations[0]
            for r, c in valid_locations:
                board[r][c] = 1  # Người đi thử
                new_score = self.minimax(board, depth - 1, alpha, beta, True)[1]
                board[r][c] = 0  # Hoàn tác

                if new_score < value:
                    value = new_score
                    best_move = (r, c)
                beta = min(beta, value)
                if alpha >= beta:
                    break
            return best_move, value


class CaroApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Cờ Caro - Minimax Alpha-Beta")

        # Input Frame
        frame_input = tk.Frame(root)
        frame_input.pack(pady=10)

        tk.Label(frame_input, text="Kích thước bàn cờ (NxN): ").pack(side=tk.LEFT)
        self.entry_size = tk.Entry(frame_input, width=5)
        self.entry_size.insert(0, "10")
        self.entry_size.pack(side=tk.LEFT, padx=5)

        tk.Button(frame_input, text="Bắt đầu Game mới", command=self.start_game, bg="lightblue").pack(side=tk.LEFT,
                                                                                                      padx=10)

        self.frame_board = tk.Frame(root)
        self.frame_board.pack()

        self.board_size = 10
        self.buttons = []
        self.board_data = []  # 0: Trống, 1: Người, 2: AI
        self.game_over = False
        self.ai_engine = None

    def start_game(self):
        try:
            self.board_size = int(self.entry_size.get())
            if self.board_size < 5 or self.board_size > 20:
                messagebox.showerror("Lỗi", "Kích thước nên từ 5 đến 20.")
                return
        except ValueError:
            messagebox.showerror("Lỗi", "Nhập số nguyên hợp lệ.")
            return

        # Reset UI
        for widget in self.frame_board.winfo_children():
            widget.destroy()

        self.buttons = []
        self.board_data = [[0 for _ in range(self.board_size)] for _ in range(self.board_size)]
        self.game_over = False
        self.ai_engine = CaroAI(self.board_size)

        # Vẽ bàn cờ
        for r in range(self.board_size):
            row_btns = []
            for c in range(self.board_size):
                btn = tk.Button(self.frame_board, text="", width=4, height=2,
                                command=lambda r=r, c=c: self.on_click(r, c))
                btn.grid(row=r, column=c)
                row_btns.append(btn)
            self.buttons.append(row_btns)

    def check_winner(self, player):
        # Kiểm tra thắng thua đơn giản
        for r in range(self.board_size):
            for c in range(self.board_size):
                if self.board_data[r][c] == player:
                    # Check ngang, dọc, chéo... (Code rút gọn cho demo)
                    # Ngang
                    if c + 4 < self.board_size and all(
                        self.board_data[r][c + k] == player for k in range(5)): return True
                    # Dọc
                    if r + 4 < self.board_size and all(
                        self.board_data[r + k][c] == player for k in range(5)): return True
                    # Chéo chính
                    if r + 4 < self.board_size and c + 4 < self.board_size and all(
                        self.board_data[r + k][c + k] == player for k in range(5)): return True
                    # Chéo phụ
                    if r - 4 >= 0 and c + 4 < self.board_size and all(
                        self.board_data[r - k][c + k] == player for k in range(5)): return True
        return False

    def on_click(self, r, c):
        if self.game_over or self.board_data[r][c] != 0:
            return

        # Người chơi đi (X)
        self.board_data[r][c] = 1
        self.buttons[r][c].config(text="X", fg="blue")

        if self.check_winner(1):
            messagebox.showinfo("Kết quả", "Bạn thắng rồi!")
            self.game_over = True
            return

        # AI đi (O)
        self.root.config(cursor="watch")
        self.root.update()  # Cập nhật giao diện

        # Gọi thuật toán Minimax
        move, score = self.ai_engine.minimax(self.board_data, AI_DEPTH, -math.inf, math.inf, True)

        self.root.config(cursor="")

        if move:
            ai_r, ai_c = move
            self.board_data[ai_r][ai_c] = 2
            self.buttons[ai_r][ai_c].config(text="O", fg="red")

            if self.check_winner(2):
                messagebox.showinfo("Kết quả", "AI thắng rồi! Gà quá ^^")
                self.game_over = True


if __name__ == "__main__":
    root = tk.Tk()
    app = CaroApp(root)
    root.mainloop()