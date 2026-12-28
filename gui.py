#  GIAO DIỆN CỜ CARO 15x15 BẰNG PYGAME
from __future__ import annotations

import importlib
import importlib.util
import sys
import threading
import time
from pathlib import Path
from types import ModuleType
from typing import Optional
import pygame

_BASE_DIR = Path(__file__).resolve().parent


def _load_module(
    module_name: str, candidate_filenames: tuple[str, ...]
) -> ModuleType:
    """Nạp module theo tên file bằng importlib.util để hỗ trợ tên có dấu cách/tiếng Việt."""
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
_ai_module = _load_module("ai_engine", ("ai_engine.py",))

AI = _board_module.AI
EMPTY = _board_module.EMPTY
HUMAN = _board_module.HUMAN
Board = _board_module.Board

check_win = _rules_module.check_win
get_winning_line = _rules_module.get_winning_line
is_draw = _rules_module.is_draw
minimax_search = _ai_module.minimax_search

# KÍCH THƯỚC VÀ MÀU SẮC 
SO_O = getattr(_board_module, "BOARD_SIZE", 15)
CO_O = 40                  # mỗi ô rộng 40 điểm ảnh
RONG = SO_O * CO_O         # 600
CAO = RONG + 100           # thêm 100 cho thanh trạng thái
DO_SAU = 2                 # AI nghĩ trước mấy nước

TRANG = (255, 255, 255)
DEN = (0, 0, 0)
XAM = (170, 170, 170)
XAM_DAM = (95, 105, 120)
XAM_NHAT = (195, 195, 195)
DO = (220, 30, 30)
XANH = (30, 80, 200)
VANG = (255, 240, 130)     # nước vừa đánh
XANH_LA = (150, 230, 150)  # hàng quân thắng


class CaroGUI:
    def __init__(self):
        pygame.init()
        self.man_hinh = pygame.display.set_mode((RONG, CAO))
        pygame.display.set_caption("Cờ caro 15x15 - Luật Việt Nam")
        self.phong_chu = pygame.font.SysFont(["segoeui", "arial", "tahoma"], 20)
        self.phong_chu_nut = pygame.font.SysFont(
            ["segoeui", "arial", "tahoma"], 20, bold=True
        )
        self.nut_di_lai = pygame.Rect(340, RONG + 30, 110, 40)
        self.nut_choi_moi = pygame.Rect(465, RONG + 30, 120, 40)

        self._ai_lock = threading.Lock()
        self._ai_phien_id = 0
        self._ai_dang_nghi = False
        self._ai_ket_qua: Optional[
            tuple[int, Optional[tuple[int, int]], int, float]
        ] = None

        self.ban_co = Board(SO_O)
        self.choi_moi()

    #  XỬ LÝ VÁN CỜ 
    def _huy_luot_ai(self) -> None:
        with self._ai_lock:
            self._ai_phien_id += 1
            self._ai_ket_qua = None
        self._ai_dang_nghi = False

    def _sao_chep_ban_co(self):
        ban_sao = Board(self.ban_co.size)
        ban_sao.grid = [hang[:] for hang in self.ban_co.grid]
        ban_sao.move_history = list(self.ban_co.move_history)
        return ban_sao

    def choi_moi(self) -> None:
        self._huy_luot_ai()
        self.ban_co.reset()
        self.luot = HUMAN          # người (X) đi trước
        self.ket_qua = ""          # "" nghĩa là chưa kết thúc
        self.hang_thang = []
        self.so_nut = 0
        self.thoi_gian = 0.0

    choi_lai = choi_moi

    def di_lai(self) -> None:
        if not self.ban_co.move_history:
            return
        self._huy_luot_ai()
        _, _, nguoi_cuoi = self.ban_co.move_history[-1]
        self.ban_co.undo_move()
        if nguoi_cuoi == AI and self.ban_co.move_history:
            self.ban_co.undo_move()
        self.luot = HUMAN
        self.ket_qua = ""
        self.hang_thang = []

    def danh_quan(self, hang: int, cot: int) -> None:
        quan = self.luot
        if not self.ban_co.make_move(hang, cot, quan):
            return                                     # ô đã có quân hoặc ngoài bàn

        if check_win(self.ban_co, hang, cot, quan):
            self.hang_thang = get_winning_line(self.ban_co, hang, cot, quan) or []
            self.ket_qua = "Bạn thắng!" if quan == HUMAN else "AI thắng!"
        elif is_draw(self.ban_co):
            self.ket_qua = "Hòa!"
        else:
            self.luot = AI if quan == HUMAN else HUMAN  # đổi lượt

    def bat_dau_luot_ai(self) -> None:
        if self._ai_dang_nghi or self.luot != AI or self.ket_qua:
            return
        self._ai_dang_nghi = True
        with self._ai_lock:
            self._ai_phien_id += 1
            phien_id = self._ai_phien_id
            self._ai_ket_qua = None
        ban_sao = self._sao_chep_ban_co()

        def _tinh_nuoc_ai() -> None:
            bat_dau = time.perf_counter()
            nuoc_di, _, so_nut = minimax_search(ban_sao, depth=DO_SAU, player=AI)
            thoi_gian = time.perf_counter() - bat_dau
            with self._ai_lock:
                if phien_id == self._ai_phien_id:
                    self._ai_ket_qua = (phien_id, nuoc_di, so_nut, thoi_gian)

        threading.Thread(target=_tinh_nuoc_ai, daemon=True).start()

    def xu_ly_ket_qua_ai(self) -> None:
        with self._ai_lock:
            ket_qua = self._ai_ket_qua
            if ket_qua is None:
                return
            self._ai_ket_qua = None

        phien_id, nuoc_di, so_nut, thoi_gian = ket_qua
        if phien_id != self._ai_phien_id:
            return
        self._ai_dang_nghi = False
        self.so_nut = so_nut
        self.thoi_gian = thoi_gian
        if self.luot == AI and not self.ket_qua:
            if nuoc_di is not None:
                self.danh_quan(nuoc_di[0], nuoc_di[1])
            elif is_draw(self.ban_co):
                self.ket_qua = "Hòa!"

    def bam_chuot(self, x: int, y: int) -> None:
        if self.nut_choi_moi.collidepoint(x, y):
            self.choi_moi()
        elif self.nut_di_lai.collidepoint(x, y):
            self.di_lai()
        elif (
            0 <= x < RONG
            and 0 <= y < RONG
            and self.luot == HUMAN
            and not self.ket_qua
            and not self._ai_dang_nghi
        ):
            self.danh_quan(y // CO_O, x // CO_O)       # tọa độ chuột -> ô

    # VẼ
    def to_o(self, hang: int, cot: int, mau: tuple[int, int, int]) -> None:
        pygame.draw.rect(self.man_hinh, mau, (cot * CO_O, hang * CO_O, CO_O, CO_O))

    def ve_ban_co(self) -> None:
        # tô màu trước để không che lưới và quân
        if self.ban_co.move_history:
            hang, cot, _ = self.ban_co.move_history[-1]
            self.to_o(hang, cot, VANG)
        for hang, cot in self.hang_thang:
            self.to_o(hang, cot, XANH_LA)

        for i in range(SO_O + 1):
            pygame.draw.line(self.man_hinh, XAM, (0, i * CO_O), (RONG, i * CO_O))
            pygame.draw.line(self.man_hinh, XAM, (i * CO_O, 0), (i * CO_O, RONG))

        for hang in range(SO_O):
            for cot in range(SO_O):
                quan = self.ban_co.grid[hang][cot]
                if quan == EMPTY:
                    continue
                x, y = cot * CO_O, hang * CO_O
                if quan == HUMAN:      # chữ X
                    pygame.draw.line(self.man_hinh, DO, (x + 8, y + 8), (x + 32, y + 32), 4)
                    pygame.draw.line(self.man_hinh, DO, (x + 32, y + 8), (x + 8, y + 32), 4)
                elif quan == AI:       # chữ O
                    pygame.draw.circle(self.man_hinh, XANH, (x + 20, y + 20), 14, 4)

    def ve_thanh_trang_thai(self) -> None:
        pygame.draw.line(self.man_hinh, DEN, (0, RONG), (RONG, RONG), 2)

        if self.ket_qua:
            dong_1 = self.ket_qua
        elif self.luot == HUMAN:
            dong_1 = "Lượt đi: X (bạn)"
        else:
            dong_1 = "Lượt đi: O (AI đang nghĩ...)"
        dong_2 = "Số nút AI duyệt: " + str(self.so_nut)
        dong_3 = "Thời gian AI nghĩ: " + format(self.thoi_gian, ".3f") + " giây"

        for thu_tu, noi_dung in enumerate([dong_1, dong_2, dong_3]):
            chu = self.phong_chu.render(noi_dung, True, DEN)
            self.man_hinh.blit(chu, (15, RONG + 10 + thu_tu * 28))

        mau_undo = XAM_DAM if self.ban_co.move_history else XAM_NHAT
        pygame.draw.rect(self.man_hinh, mau_undo, self.nut_di_lai, border_radius=8)
        chu_undo = self.phong_chu_nut.render("Đi lại", True, TRANG)
        self.man_hinh.blit(chu_undo, chu_undo.get_rect(center=self.nut_di_lai.center))

        pygame.draw.rect(self.man_hinh, XANH, self.nut_choi_moi, border_radius=8)
        chu_moi = self.phong_chu_nut.render("Chơi mới", True, TRANG)
        self.man_hinh.blit(chu_moi, chu_moi.get_rect(center=self.nut_choi_moi.center))

    def ve_tat_ca(self) -> None:
        self.man_hinh.fill(TRANG)
        self.ve_ban_co()
        self.ve_thanh_trang_thai()
        pygame.display.flip()          # đưa hình lên cửa sổ

    #  VÒNG LẶP CHÍNH
    def run(self) -> None:
        dong_ho = pygame.time.Clock()
        dang_chay = True
        while dang_chay:
            for su_kien in pygame.event.get():
                if su_kien.type == pygame.QUIT:
                    dang_chay = False
                elif su_kien.type == pygame.MOUSEBUTTONDOWN and su_kien.button == 1:
                    self.bam_chuot(*su_kien.pos)

            self.xu_ly_ket_qua_ai()
            if (
                dang_chay
                and self.luot == AI
                and not self.ket_qua
                and not self._ai_dang_nghi
            ):
                self.bat_dau_luot_ai()

            self.ve_tat_ca()
            dong_ho.tick(30)
        self._huy_luot_ai()
        pygame.quit()


if __name__ == "__main__":
    CaroGUI().run()
