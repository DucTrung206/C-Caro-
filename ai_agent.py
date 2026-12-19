"""API điều phối AI Caro và đo thời gian phản hồi."""

from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter
from typing import Dict, Optional

from ai_engine import AI, Board, MinimaxSearcher, Move


@dataclass(frozen=True)
class SearchResult:
    """Kết quả một lần tìm kiếm của AI."""

    move: Optional[Move]
    score: int
    nodes_count: int
    elapsed_time: float
    use_alpha_beta: bool
    use_move_ordering: bool


def choose_move(
    board: Board,
    depth: int = 2,
    player: int = AI,
    use_alpha_beta: bool = True,
    use_move_ordering: bool = True,
) -> SearchResult:
    """Chọn nước đi, đo bằng `time.perf_counter()` và không làm đổi bàn cờ."""
    if not isinstance(board, Board):
        raise TypeError("board phải là một đối tượng Board")
    if isinstance(depth, bool) or not isinstance(depth, int) or depth < 1:
        raise ValueError("depth phải lớn hơn hoặc bằng 1")

    searcher = MinimaxSearcher()
    started = perf_counter()
    move, score = searcher.search(
        board,
        depth=depth,
        player=player,
        use_alpha_beta=use_alpha_beta,
        use_move_ordering=use_move_ordering,
    )
    elapsed = perf_counter() - started
    return SearchResult(
        move=move,
        score=score,
        nodes_count=searcher.nodes_count,
        elapsed_time=elapsed,
        use_alpha_beta=use_alpha_beta,
        use_move_ordering=use_move_ordering,
    )


def compare_search_configs(
    board: Board,
    depth: int = 2,
    player: int = AI,
) -> Dict[str, SearchResult]:
    """So sánh Minimax thuần, Alpha-Beta và Alpha-Beta + Move Ordering."""
    configurations = {
        "Minimax thuần": (False, False),
        "Alpha-Beta": (True, False),
        "Alpha-Beta + Move Ordering": (True, True),
    }
    return {
        name: choose_move(
            board,
            depth=depth,
            player=player,
            use_alpha_beta=use_alpha_beta,
            use_move_ordering=use_move_ordering,
        )
        for name, (use_alpha_beta, use_move_ordering) in configurations.items()
    }
