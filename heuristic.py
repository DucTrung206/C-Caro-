"""Hàm đánh giá thế cờ (Heuristic) và bảng trọng số - Caro 15x15, luật Việt Nam."""

from __future__ import annotations

import importlib
import importlib.util
import sys
from functools import lru_cache
from pathlib import Path
from types import ModuleType
from typing import Iterable, List, Optional, Tuple, Union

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

SIZE: int = getattr(_board_module, "BOARD_SIZE", 15)
EMPTY: int = _board_module.EMPTY
HUMAN: int = _board_module.HUMAN
AI: int = _board_module.AI
Board = _board_module.Board

# Giữ alias X, O tương thích với mã gốc của TV3
X: int = HUMAN
O: int = AI

BoardLike = Union[Board, List[List[int]]]

# ----- Tùy chỉnh luật -----
OVERLINE_WINS = True      # 6 quân liền trở lên có thắng không
EDGE_BLOCKS = False       # mép bàn có tính là "chặn đầu" không

# ----- Loại thế cờ -----
NONE, TWO, OPEN_TWO, THREE, OPEN_THREE, FOUR, OPEN_FOUR, FIVE = range(8)

# ----- Bảng trọng số -----
WEIGHTS = {
    NONE: 0,
    TWO: 10,                # 2 bị chặn
    OPEN_TWO: 100,          # 2 mở
    THREE: 150,             # 3 bị chặn
    OPEN_THREE: 1_000,      # 3 mở
    FOUR: 1_500,            # 4 chỉ còn 1 điểm thắng
    OPEN_FOUR: 100_000,     # 4 có từ 2 điểm thắng
    FIVE: 10_000_000,
}
WIN_SCORE = WEIGHTS[FIVE]
FORCED_WIN = 1_000_000      # chắc thắng trong vài nước
DEFENSE_FACTOR = 1.1        # > 1: thiên về thủ, < 1: thiên về công

# Trong chuỗi: x = quân mình, o = quân địch, . = trống, # = mép bàn
BLOCKERS = ("o", "#") if EDGE_BLOCKS else ("o",)


def _opponent(player: int) -> int:
    return HUMAN if player == AI else AI


def _extract_grid(board: BoardLike) -> Tuple[List[List[int]], int]:
    """Lấy ma trận ô cờ và kích thước từ đối tượng `Board` hoặc list 2 chiều."""
    if hasattr(board, "grid") and hasattr(board, "size"):
        return board.grid, board.size
    return board, len(board)


def _has_five(s: str) -> bool:
    i, n = 0, len(s)
    while i < n:
        if s[i] != "x":
            i += 1
            continue
        j = i
        while j < n and s[j] == "x":
            j += 1
        length = j - i
        blocked_both = s[i - 1] in BLOCKERS and s[j] in BLOCKERS
        if not blocked_both and (length == 5 or (length > 5 and OVERLINE_WINS)):
            return True
        i = j
    return False


@lru_cache(maxsize=200_000)
def _classify(s: str, depth: int = 3) -> int:
    """Phân loại một nhóm quân bằng cách thử đặt thêm quân.
    Nhờ vậy xử lý đúng cả thế đứt quãng (xx.x) lẫn luật chặn 2 đầu."""
    if _has_five(s):
        return FIVE
    empties = [
        i
        for i, ch in enumerate(s)
        if ch == "." and "x" in s[max(0, i - 4) : i + 5]
    ]
    children = [s[:i] + "x" + s[i + 1 :] for i in empties]
    wins = sum(_has_five(c) for c in children)
    if wins >= 2:
        return OPEN_FOUR
    if wins == 1:
        return FOUR
    if depth == 1:
        return NONE
    best = max((_classify(c, depth - 1) for c in children), default=NONE)
    return {
        OPEN_FOUR: OPEN_THREE,
        FOUR: THREE,
        OPEN_THREE: OPEN_TWO,
        THREE: TWO,
    }.get(best, NONE)


@lru_cache(maxsize=200_000)
def _line_patterns(s: str) -> Tuple[int, ...]:
    """Tách một đường thành các nhóm quân độc lập rồi phân loại từng nhóm."""
    stones = [i for i, ch in enumerate(s) if ch == "x"]
    if len(stones) < 2:
        return ()
    groups = [[stones[0]]]
    for i in stones[1:]:
        gap = s[groups[-1][-1] + 1 : i]
        if "o" in gap or len(gap) >= 3:
            groups.append([i])
        else:
            groups[-1].append(i)

    result = []
    for g in groups:
        if len(g) < 2:
            continue
        chars = ["." if ch == "x" and i not in g else ch for i, ch in enumerate(s)]
        kind = _classify("".join(chars))
        if kind:
            result.append(kind)
    return tuple(result)


@lru_cache(maxsize=8)
def _get_lines(size: int) -> Tuple[Tuple[Tuple[int, int], ...], ...]:
    """Sinh tất cả các đường (ngang, dọc, 2 đường chéo) có độ dài >= 5."""
    lines: list[tuple[tuple[int, int], ...]] = []
    for i in range(size):
        lines.append(tuple((i, c) for c in range(size)))
        lines.append(tuple((r, i) for r in range(size)))
    for d in range(-(size - 5), size - 4):
        lines.append(tuple((r, r - d) for r in range(size) if 0 <= r - d < size))
    for t in range(4, 2 * size - 5):
        lines.append(tuple((r, t - r) for r in range(size) if 0 <= t - r < size))
    return tuple(lines)


LINES = _get_lines(SIZE)


def _to_string(
    grid: List[List[int]], cells: Iterable[Tuple[int, int]], player: int
) -> str:
    body = "".join(
        "."
        if grid[r][c] == EMPTY
        else "x"
        if grid[r][c] == player
        else "o"
        for r, c in cells
    )
    return "#" + body + "#"


def count_patterns(board: BoardLike, player: int) -> List[int]:
    """Đếm số lượng từng loại thế cờ của `player` trên toàn bàn cờ."""
    grid, size = _extract_grid(board)
    counts = [0] * 8
    for cells in _get_lines(size):
        for kind in _line_patterns(_to_string(grid, cells, player)):
            counts[kind] += 1
    return counts


def evaluate(board: BoardLike, ai_player: int, to_move: int) -> int:
    """Điểm của bàn cờ theo góc nhìn `ai_player` (dương = `ai_player` đang lợi).
    `to_move`: người sắp đi (`HUMAN` hoặc `AI`)."""
    me = count_patterns(board, to_move)
    opp = count_patterns(board, _opponent(to_move))
    sign = 1 if to_move == ai_player else -1

    # Các thế quyết định, xét theo thứ tự ai ra tay trước
    if me[FIVE]:
        return sign * WIN_SCORE
    if opp[FIVE]:
        return -sign * WIN_SCORE
    if me[FOUR] or me[OPEN_FOUR]:                       # đi là thắng
        return sign * FORCED_WIN
    if opp[OPEN_FOUR] or opp[FOUR] >= 2:                # không đỡ kịp
        return -sign * FORCED_WIN
    if me[OPEN_THREE] and not opp[FOUR]:                # mình tạo 4 mở trước
        return sign * (FORCED_WIN // 2)
    if (opp[FOUR] and opp[OPEN_THREE]) or opp[OPEN_THREE] >= 2:
        # ước lượng: vẫn có thể phản công nếu mình còn thế 3
        if not me[THREE]:
            return -sign * (FORCED_WIN // 4)

    total = lambda cnt: sum(WEIGHTS[k] * n for k, n in enumerate(cnt))
    ai_counts, human_counts = (me, opp) if sign == 1 else (opp, me)
    return int(round(total(ai_counts) - DEFENSE_FACTOR * total(human_counts)))


def evaluate_board(
    board: BoardLike,
    player: int = AI,
    to_move: Optional[int] = None,
) -> int:
    """Hàm chuẩn hóa cho `ai_engine.py`: đánh giá thế cờ theo góc nhìn `player`."""
    if isinstance(player, bool) or player not in (HUMAN, AI):
        raise ValueError("player phải là HUMAN hoặc AI")
    if to_move is None:
        to_move = player
    elif isinstance(to_move, bool) or to_move not in (HUMAN, AI):
        raise ValueError("to_move phải là HUMAN hoặc AI")
    return evaluate(board, player, to_move)


def score_move(board: BoardLike, r: int, c: int, player: int) -> int:
    """Chấm nhanh một ô trống dựa trên mức thay đổi thế cờ của hai bên."""
    grid, size = _extract_grid(board)
    if not (0 <= r < size and 0 <= c < size) or grid[r][c] != EMPTY:
        raise ValueError("Ô không hợp lệ hoặc đã có quân")

    through = [cells for cells in _get_lines(size) if (r, c) in cells]

    def total(p: int) -> int:
        return sum(
            WEIGHTS[k]
            for cells in through
            for k in _line_patterns(_to_string(grid, cells, p))
        )

    score = 0.0
    for p, factor in ((player, 1.0), (_opponent(player), DEFENSE_FACTOR)):
        before = total(p)
        grid[r][c] = p
        try:
            score += factor * (total(p) - before)
        finally:
            grid[r][c] = EMPTY
    return int(round(score))


if __name__ == "__main__":
    def _make(xs=(), os_=()) -> Board:
        b = Board(SIZE)
        for r, c in xs:
            b.make_move(r, c, HUMAN)
        for r, c in os_:
            b.make_move(r, c, AI)
        return b

    row = lambda *cols: [(7, c) for c in cols]
    cases = [
        ("5 liền",            row(3, 4, 5, 6, 7),    [],           FIVE),
        ("5 bị chặn 2 đầu",   row(3, 4, 5, 6, 7),    row(2, 8),    NONE),
        ("4 mở",              row(4, 5, 6, 7),       [],           OPEN_FOUR),
        ("4 chặn 1 đầu",      row(4, 5, 6, 7),       row(3),       FOUR),
        ("4 đứt quãng",       row(4, 5, 7, 8),       [],           FOUR),
        ("3 mở",              row(5, 6, 7),          [],           OPEN_THREE),
        ("3 đứt quãng mở",    row(5, 6, 8),          [],           OPEN_THREE),
        ("3 chặn 1 đầu",      row(5, 6, 7),          row(4),       THREE),
        ("2 mở",              row(6, 7),             [],           OPEN_TWO),
        ("3 bị kẹp, vô dụng", row(5, 6, 7),          row(3, 9),    NONE),
    ]
    failed = 0
    for name, xs, os_, expected in cases:
        counts = count_patterns(_make(xs, os_), HUMAN)
        got = max((k for k in range(8) if counts[k]), default=NONE)
        failed += got != expected
        print(f"{'OK ' if got == expected else 'SAI'} {name}: {got}")

    sample = _make(row(5, 6, 7), [(0, 0), (0, 1)])
    print(
        "HUMAN đi:",
        evaluate_board(sample, HUMAN, HUMAN),
        "| AI đi:",
        evaluate_board(sample, HUMAN, AI),
    )
    print("Điểm chặn (7,8) của AI:", score_move(sample, 7, 8, AI))
    print("Số test sai:", failed)
