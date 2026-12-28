"""Module kiểm tra luật thắng - thua - hòa cho Cờ Caro (Gomoku) theo luật Việt Nam."""

from __future__ import annotations

from board import AI, HUMAN, Board

# 4 hướng kiểm tra hàng liên tiếp: ngang, dọc, chéo chính, chéo phụ
DIRECTIONS: tuple[tuple[int, int], ...] = (
    (0, 1),   # sang phải
    (1, 0),   # xuống dưới
    (1, 1),   # xuống phải
    (1, -1),  # xuống trái
)


def _count_consecutive(
    grid: list[list[int]],
    size: int,
    row: int,
    col: int,
    dr: int,
    dc: int,
    player: int,
) -> int:
    """Đếm số quân liên tiếp của player tính từ (row, col) theo hướng (dr, dc)."""
    count = 0
    r = row + dr
    c = col + dc
    while 0 <= r < size and 0 <= c < size and grid[r][c] == player:
        count += 1
        r += dr
        c += dc
    return count


def _is_opponent_cell(
    grid: list[list[int]],
    size: int,
    row: int,
    col: int,
    opponent: int,
) -> bool:
    """Kiểm tra ô (row, col) có nằm trong bàn cờ và thuộc về đối phương không."""
    return 0 <= row < size and 0 <= col < size and grid[row][col] == opponent


def get_winning_line(
    board: Board,
    last_row: int,
    last_col: int,
    player: int,
) -> list[tuple[int, int]] | None:
    """Trả về danh sách tọa độ dãy quân thắng (luật Việt Nam) hoặc None."""
    if isinstance(player, bool) or player not in (HUMAN, AI):
        return None

    if (
        isinstance(last_row, bool)
        or isinstance(last_col, bool)
        or not isinstance(last_row, int)
        or not isinstance(last_col, int)
    ):
        return None

    size = board.size
    grid = board.grid
    if not (0 <= last_row < size and 0 <= last_col < size):
        return None

    if grid[last_row][last_col] != player:
        return None

    opponent = AI if player == HUMAN else HUMAN

    for dr, dc in DIRECTIONS:
        forward_count = _count_consecutive(
            grid, size, last_row, last_col, dr, dc, player
        )
        backward_count = _count_consecutive(
            grid, size, last_row, last_col, -dr, -dc, player
        )
        total = 1 + forward_count + backward_count

        if total >= 5:
            # Kiểm tra 2 ô sát hai đầu dãy quân; biên bàn cờ không tính là bị chặn
            front_blocked = _is_opponent_cell(
                grid,
                size,
                last_row + (forward_count + 1) * dr,
                last_col + (forward_count + 1) * dc,
                opponent,
            )
            back_blocked = _is_opponent_cell(
                grid,
                size,
                last_row - (backward_count + 1) * dr,
                last_col - (backward_count + 1) * dc,
                opponent,
            )

            # Thắng khi không bị quân đối phương chặn đồng thời cả hai đầu
            if not (front_blocked and back_blocked):
                return [
                    (last_row + step * dr, last_col + step * dc)
                    for step in range(-backward_count, forward_count + 1)
                ]

    return None


def check_win(board: Board, last_row: int, last_col: int, player: int) -> bool:
    """Kiểm tra nước đi tại (last_row, last_col) của player có thắng không."""
    return get_winning_line(board, last_row, last_col, player) is not None


def is_draw(board: Board) -> bool:
    """Kiểm tra bàn cờ đã đầy hết ô (hòa) hay chưa."""
    return board.is_full()
