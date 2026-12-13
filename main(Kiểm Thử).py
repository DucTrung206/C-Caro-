"""Điểm khởi chạy chương trình và kiểm thử lõi game Cờ Caro 15x15."""

from __future__ import annotations

from board import AI, HUMAN, Board
from rules import check_win, get_winning_line, is_draw


def _report_test(name: str, passed: bool, detail: str = "") -> bool:
    """In kết quả PASS/FAIL cho từng kịch bản kiểm thử."""
    status = "PASS" if passed else "FAIL"
    info = f" - {detail}" if detail else ""
    print(f"[{status}] {name}{info}")
    return passed


def run_unit_tests() -> bool:
    """Chạy tự động 4 kịch bản kiểm thử cốt lõi của bàn cờ và luật chơi."""
    print("=== BẮT ĐẦU KIỂM THỬ LÕI GAME CỜ CARO 15x15 ===")
    results: list[bool] = []

    # Test 1: Luật chặn 2 đầu (5 quân HUMAN hàng ngang bị AI chặn cả 2 đầu)
    board = Board()
    board.make_move(7, 4, AI)
    board.make_move(7, 10, AI)
    for col in (5, 6, 8, 9):
        board.make_move(7, col, HUMAN)
    board.make_move(7, 7, HUMAN)  # Nước nối thành hàng 5 bị chặn 2 đầu

    test1_ok = check_win(board, 7, 7, HUMAN) is False
    results.append(
        _report_test(
            "Test 1 (Luật chặn 2 đầu)",
            test1_ok,
            "5 quân HUMAN hàng ngang bị chặn 2 đầu -> check_win = False",
        )
    )

    # Test 2: Thắng hợp lệ - hở 1 đầu (5 quân HUMAN đường chéo, AI chỉ chặn 1 đầu)
    board.reset()
    board.make_move(2, 2, AI)
    for i in range(5):
        board.make_move(3 + i, 3 + i, HUMAN)

    win_t2 = check_win(board, 7, 7, HUMAN)
    winning_line = get_winning_line(board, 7, 7, HUMAN)
    expected_line = [(3, 3), (4, 4), (5, 5), (6, 6), (7, 7)]
    test2_ok = win_t2 is True and winning_line == expected_line
    results.append(
        _report_test(
            "Test 2 (Thắng hợp lệ - hở 1 đầu)",
            test2_ok,
            f"Tọa độ thắng: {winning_line}",
        )
    )

    # Test 3: Thắng sát biên (5 quân AI từ cột 0..4, cột 5 bị HUMAN chặn)
    board.reset()
    for col in range(5):
        board.make_move(0, col, AI)
    board.make_move(0, 5, HUMAN)

    win_t3 = check_win(board, 0, 4, AI)
    test3_ok = win_t3 is True
    results.append(
        _report_test(
            "Test 3 (Thắng sát biên)",
            test3_ok,
            f"5 quân AI ở (0, 0)..(0, 4), chặn tại (0, 5) -> check_win = {win_t3}",
        )
    )

    # Test 4: Kiểm tra make_move, undo_move, get_candidate_moves và is_draw
    board.reset()
    center_candidates = board.get_candidate_moves()
    move1_ok = board.make_move(7, 7, HUMAN)
    move2_ok = board.make_move(7, 8, AI)
    dup_move_blocked = board.make_move(7, 8, HUMAN) is False
    move3_ok = board.make_move(6, 7, HUMAN)

    undone = board.undo_move()
    undo_valid_again = board.is_valid_move(6, 7)
    candidates = board.get_candidate_moves(radius=1)
    expected_candidates = [
        (6, 6), (6, 7), (6, 8), (6, 9),
        (7, 6), (7, 9),
        (8, 6), (8, 7), (8, 8), (8, 9),
    ]

    test4_ok = (
        center_candidates == [(7, 7)]
        and move1_ok
        and move2_ok
        and dup_move_blocked
        and move3_ok
        and undone == (6, 7, HUMAN)
        and undo_valid_again
        and candidates == expected_candidates
        and not is_draw(board)
    )
    results.append(
        _report_test(
            "Test 4 (Undo & Candidate moves)",
            test4_ok,
            f"Hoàn tác {undone}; số ô ứng viên = {len(candidates)}",
        )
    )

    print("\nBàn cờ minh họa sau Test 4:")
    board.print_board()

    passed_count = sum(results)
    total_count = len(results)
    print(f"\n=== KẾT QUẢ: {passed_count}/{total_count} TEST PASS ===")
    return passed_count == total_count


if __name__ == "__main__":
    run_unit_tests()

    # ------------------------------------------------------------------
    # Vị trí khởi chạy giao diện Tkinter (gui.py) sau khi Thành viên 4 hoàn thiện:
    # Ví dụ:
    # from gui import CaroGUI
    # app = CaroGUI()
    # app.run()
    # ------------------------------------------------------------------
