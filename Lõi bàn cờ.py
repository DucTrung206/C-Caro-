
from typing import List, Optional, Set, Tuple

# kích thước bàn cờ và giá trị của từng ô cờ
BOARD_SIZE: int = 15
EMPTY: int = 0
HUMAN: int = 1  # Người chơi (X)
AI: int = 2     # Máy (O)

_CELL_SYMBOLS = {
    EMPTY: ".",
    HUMAN: "X",
    AI: "O",
}


class Board:
    """Biểu diễn bàn cờ Caro và các thao tác cơ bản phục vụ cho AI Minimax."""

    def __init__(self, size: int = BOARD_SIZE) -> None:
        """Khởi tạo bàn cờ và lịch sử nước đi."""
        if isinstance(size, bool) or not isinstance(size, int) or size <= 0:
            raise ValueError("Kích thước bàn cờ phải là số nguyên dương.")

        self.size: int = size
        self.grid: List[List[int]] = []
        self.move_history: List[Tuple[int, int, int]] = []
        self.reset()

    def reset(self) -> None:
        """Đưa bàn cờ về trạng thái trống ban đầu và xóa lịch sử nước đi."""
        self.grid = [[EMPTY for _ in range(self.size)] for _ in range(self.size)]
        self.move_history.clear()

    def is_valid_move(self, row: int, col: int) -> bool:
        """Kiểm tra tọa độ (row, col) có hợp lệ và đang trống hay không."""
        if (
            isinstance(row, bool)
            or isinstance(col, bool)
            or not isinstance(row, int)
            or not isinstance(col, int)
        ):
            return False

        return (
            0 <= row < self.size
            and 0 <= col < self.size
            and self.grid[row][col] == EMPTY
        )

    def make_move(self, row: int, col: int, player: int) -> bool:
        """Đặt quân của player vào (row, col) nếu hợp lệ và lưu vào lịch sử."""
        if isinstance(player, bool) or player not in (HUMAN, AI):
            return False

        if not self.is_valid_move(row, col):
            return False

        self.grid[row][col] = player
        self.move_history.append((row, col, player))
        return True

    def undo_move(self) -> Optional[Tuple[int, int, int]]:
        """Hoàn tác nước đi gần nhất và trả về (row, col, player) hoặc None."""
        if not self.move_history:
            return None

        row, col, player = self.move_history.pop()
        self.grid[row][col] = EMPTY
        return row, col, player

    def is_full(self) -> bool:
        """Kiểm tra bàn cờ đã kín hết tất cả các ô (hòa) hay chưa."""
        return all(EMPTY not in row for row in self.grid)

    def get_candidate_moves(self, radius: int = 1) -> List[Tuple[int, int]]:
        """Trả về danh sách các ô trống quanh quân đã đánh trong bán kính radius."""
        if isinstance(radius, bool) or not isinstance(radius, int) or radius < 0:
            raise ValueError("Bán kính tìm kiếm phải là số nguyên không âm.")

        candidates: Set[Tuple[int, int]] = set()
        has_stone = False
        size = self.size
        grid = self.grid

        # duyệt vùng lân cận quanh các quân cờ đã có để giảm nhánh tìm kiếm cho Minimax
        for r in range(size):
            row = grid[r]
            for c in range(size):
                if row[c] != EMPTY:
                    has_stone = True
                    r_start = max(0, r - radius)
                    r_end = min(size, r + radius + 1)
                    c_start = max(0, c - radius)
                    c_end = min(size, c + radius + 1)

                    for nr in range(r_start, r_end):
                        nrow = grid[nr]
                        for nc in range(c_start, c_end):
                            if nrow[nc] == EMPTY:
                                candidates.add((nr, nc))

        # Bàn cờ trống hoàn toàn thì gợi ý đánh vào ô trung tâm
        if not has_stone:
            return [(size // 2, size // 2)]

        return sorted(candidates)

    def print_board(self) -> None:
        """In bàn cờ ra terminal kèm chỉ số hàng và cột."""
        row_width = len(str(self.size - 1))
        col_width = max(2, row_width)

        header = " " * (row_width + 3) + " ".join(
            f"{col:>{col_width}}" for col in range(self.size)
        )
        separator = (
            " " * (row_width + 1) + "+" + "-" * (len(header) - row_width - 2)
        )

        print(header)
        print(separator)
        for r, row in enumerate(self.grid):
            cells = " ".join(
                f"{_CELL_SYMBOLS.get(cell, '?'):>{col_width}}" for cell in row
            )
            print(f"{r:>{row_width}} | {cells}")
