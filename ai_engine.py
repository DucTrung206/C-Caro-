"""Bộ máy AI Cờ Caro: nạp lõi, sắp xếp nước đi và tìm kiếm Minimax Alpha-Beta."""

from __future__ import annotations

import importlib
import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Iterable, List, Optional, Tuple

# Phần 1: Các dòng import và nạp module lõi

_BASE_DIR = Path(__file__).resolve().parent


def _load_module(
    module_name: str, candidate_filenames: Tuple[str, ...]
) -> ModuleType:
    """Nạp module lõi theo danh sách tên file bằng importlib để hỗ trợ tên tiếng Việt."""
    for filename in candidate_filenames:
        file_path = _BASE_DIR / filename
        if file_path.is_file():
            existing = sys.modules.get(module_name)
            if existing is not None and getattr(existing, "__file__", None) == str(
                file_path
            ):
                return existing
            if existing is not None and filename == candidate_filenames[-1]:
                return existing

            spec = importlib.util.spec_from_file_location(module_name, file_path)
            if spec is None or spec.loader is None:
                raise ImportError(f"Không thể tạo module spec cho {file_path}")
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            try:
                spec.loader.exec_module(module)
            except Exception:
                sys.modules.pop(module_name, None)
                raise
            return module

    if module_name in sys.modules:
        return sys.modules[module_name]
    return importlib.import_module(module_name)


_board_module = _load_module("board", ("Lõi bàn cờ.py", "board.py"))
_rules_module = _load_module("rules", ("Luật cờ caro(VietNam).py", "rules.py"))

AI: int = _board_module.AI
EMPTY: int = _board_module.EMPTY
HUMAN: int = _board_module.HUMAN
Board = _board_module.Board

check_win = _rules_module.check_win
is_draw = getattr(_rules_module, "is_draw", lambda b: b.is_full())

# Phần 2: Các hàm sắp xếp nước đi (Move Ordering)

Move = Tuple[int, int]


def _line_score(board: Board, row: int, col: int, player: int) -> int:
    """Chấm điểm theo độ dài chuỗi dài nhất còn khả năng phát triển qua ô vừa đặt."""
    best = 0
    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
        total = 1
        open_ends = 0
        for direction in (1, -1):
            r, c = row + direction * dr, col + direction * dc
            while 0 <= r < board.size and 0 <= c < board.size:
                if board.grid[r][c] != player:
                    break
                total += 1
                r += direction * dr
                c += direction * dc
            if (
                0 <= r < board.size
                and 0 <= c < board.size
                and board.grid[r][c] == EMPTY
            ):
                open_ends += 1
        if open_ends > 0:
            best = max(best, total**3 * 100 * open_ends)
    return best


def _tactical_score(board: Board, move: Move, player: int) -> int:
    """Chấm nhanh một nước dựa trên thắng ngay và độ dài chuỗi tạo ra."""
    row, col = move
    if not board.is_valid_move(row, col):
        return -10**9

    if not board.make_move(row, col, player):
        return -10**9
    try:
        if check_win(board, row, col, player):
            return 1_000_000
        return _line_score(board, row, col, player)
    finally:
        board.undo_move()


def order_moves(
    board: Board,
    moves: Iterable[Move],
    player: int = AI,
    opponent: Optional[int] = None,
) -> List[Move]:
    """Ưu tiên thắng, chặn thắng, chuỗi nguy hiểm rồi đến gần trung tâm."""
    if opponent is None:
        opponent = HUMAN if player == AI else AI
    center = (board.size - 1) / 2
    unique_moves = {
        (row, col)
        for row, col in moves
        if board.is_valid_move(row, col)
    }
    scored: list[tuple[int, Move]] = []
    for move in unique_moves:
        own_score = _tactical_score(board, move, player)
        block_score = _tactical_score(board, move, opponent)
        distance = abs(move[0] - center) + abs(move[1] - center)

        # Nước thắng ngay đứng đầu; sau đó là nước chặn thắng ngay.
        if own_score >= 1_000_000:
            priority = 10**9
        elif block_score >= 1_000_000:
            priority = 900_000_000
        else:
            priority = own_score + block_score * 2
        priority -= int(distance * 10)
        scored.append((priority, move))

    scored.sort(key=lambda item: (-item[0], item[1]))
    return [move for _, move in scored]

# Phần 3: Thuật toán Minimax + cắt tỉa Alpha-Beta và hàm chính

WIN_SCORE = 10**8


class MinimaxSearcher:
    """Bộ tìm kiếm có thể bật/tắt Alpha-Beta và Move Ordering."""

    def __init__(self, win_score: int = WIN_SCORE) -> None:
        self.nodes_count: int = 0
        self.win_score = win_score

    def reset_nodes_count(self) -> None:
        """Đặt lại bộ đếm số nút đã duyệt."""
        self.nodes_count = 0

    def _pattern_score(
        self, length: int, open_ends: int, blocked_ends: int = 0
    ) -> int:
        if length >= 5:
            return 0 if blocked_ends >= 2 else 100_000
        if open_ends <= 0:
            return 0
        values = {1: 2, 2: 30, 3: 500, 4: 10_000}
        return values.get(length, 0) * open_ends

    def evaluate_board(self, board: Board, player: int = AI) -> int:
        """Đánh giá nhanh thế cờ; TODO: nối evaluator chi tiết của Phần 3 tại đây."""
        opponent = HUMAN if player == AI else AI
        total = 0
        for side, sign in ((player, 1), (opponent, -1)):
            side_score = 0
            for row in range(board.size):
                for col in range(board.size):
                    if board.grid[row][col] != side:
                        continue
                    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                        previous = (row - dr, col - dc)
                        if (
                            0 <= previous[0] < board.size
                            and 0 <= previous[1] < board.size
                            and board.grid[previous[0]][previous[1]] == side
                        ):
                            continue
                        length = 0
                        r, c = row, col
                        while 0 <= r < board.size and 0 <= c < board.size:
                            if board.grid[r][c] != side:
                                break
                            length += 1
                            r += dr
                            c += dc
                        if length == 0:
                            continue
                        open_ends = 0
                        blocked_ends = 0
                        for end_r, end_c in ((row - dr, col - dc), (r, c)):
                            if 0 <= end_r < board.size and 0 <= end_c < board.size:
                                if board.grid[end_r][end_c] == EMPTY:
                                    open_ends += 1
                                else:
                                    blocked_ends += 1
                        side_score += self._pattern_score(
                            length, open_ends, blocked_ends
                        )
            total += sign * side_score
        return total

    def _terminal_score(
        self,
        board: Board,
        move: Optional[Move],
        player: int,
        depth: int,
    ) -> Optional[int]:
        if move is not None and check_win(board, move[0], move[1], player):
            return self.win_score + depth
        if is_draw(board):
            return 0
        return None

    def _search(
        self,
        board: Board,
        depth: int,
        alpha: float,
        beta: float,
        player: int,
        root_player: int,
        last_move: Optional[Move],
        use_alpha_beta: bool,
        use_move_ordering: bool,
    ) -> tuple[int, Optional[Move]]:
        self.nodes_count += 1
        terminal = self._terminal_score(
            board, last_move, HUMAN if player == AI else AI, depth
        )
        if terminal is not None:
            return (
                terminal if (HUMAN if player == AI else AI) == root_player else -terminal,
                None,
            )
        if depth <= 0:
            return self.evaluate_board(board, root_player), None

        moves = board.get_candidate_moves()
        if use_move_ordering:
            moves = order_moves(board, moves, player, HUMAN if player == AI else AI)
        if not moves:
            return 0, None

        maximizing = player == root_player
        best_score = float("-inf") if maximizing else float("inf")
        best_move: Optional[Move] = None
        opponent = HUMAN if player == AI else AI
        for move in moves:
            if not board.make_move(move[0], move[1], player):
                continue
            try:
                score, _ = self._search(
                    board,
                    depth - 1,
                    alpha,
                    beta,
                    opponent,
                    root_player,
                    move,
                    use_alpha_beta,
                    use_move_ordering,
                )
            finally:
                board.undo_move()

            if maximizing and score > best_score:
                best_score, best_move = score, move
            elif not maximizing and score < best_score:
                best_score, best_move = score, move

            if use_alpha_beta:
                if maximizing:
                    alpha = max(alpha, best_score)
                else:
                    beta = min(beta, best_score)
                if beta <= alpha:
                    break
        if best_move is None:
            return 0, None
        return int(best_score), best_move

    def search(
        self,
        board: Board,
        depth: int = 2,
        player: int = AI,
        use_alpha_beta: bool = True,
        use_move_ordering: bool = True,
    ) -> tuple[Optional[Move], int]:
        """Tìm nước tốt nhất và trả về `(move, score)` ở độ sâu giới hạn."""
        if isinstance(depth, bool) or not isinstance(depth, int) or depth < 1:
            raise ValueError("depth phải lớn hơn hoặc bằng 1")
        if isinstance(player, bool) or player not in (HUMAN, AI):
            raise ValueError("player phải là HUMAN hoặc AI")
        self.reset_nodes_count()
        score, move = self._search(
            board,
            depth,
            float("-inf"),
            float("inf"),
            player,
            player,
            None,
            use_alpha_beta,
            use_move_ordering,
        )
        return move, score


def reset_nodes_count(searcher: MinimaxSearcher) -> None:
    """Hàm tiện ích reset bộ đếm cho một searcher đã tạo."""
    searcher.reset_nodes_count()


def minimax_search(
    board: Board,
    depth: int = 2,
    player: int = AI,
    use_alpha_beta: bool = True,
    use_move_ordering: bool = True,
) -> tuple[Optional[Move], int, int]:
    """API hàm tiện ích trả về nước đi, điểm và số nút duyệt."""
    searcher = MinimaxSearcher()
    move, score = searcher.search(
        board, depth, player, use_alpha_beta, use_move_ordering
    )
    return move, score, searcher.nodes_count


def get_best_move(
    board: Board,
    depth: int = 2,
    player: int = AI,
    use_alpha_beta: bool = True,
    use_move_ordering: bool = True,
) -> Optional[Move]:
    """Hàm chính trả về nước đi tốt nhất `(row, col)` cho lượt hiện tại."""
    searcher = MinimaxSearcher()
    move, _ = searcher.search(
        board, depth, player, use_alpha_beta, use_move_ordering
    )
    return move
