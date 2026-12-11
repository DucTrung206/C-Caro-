# Luật Chơi Cờ Caro Truyền Thống (Luật Việt Nam) — Bàn Cờ 15×15
---
## 1. Giới thiệu chung

**Cờ Caro** là trò chơi trí tuệ đối kháng dành cho **2 người chơi**. Điểm đặc trưng lớn nhất làm nên bản sắc của **luật Caro Việt Nam** (so với luật Gomoku tự do của quốc tế) là **quy tắc chặn hai đầu**: một hàng 5 quân liên tiếp sẽ **không được tính thắng** nếu cả hai đầu của hàng đó đều đã bị quân đối phương chặn kín.

Khi chuyển từ lối chơi dân gian trên giấy ô ly vô hạn sang bàn cờ cố định (cờ bàn, thi đấu, phần mềm), kích thước phổ biến và tiêu chuẩn nhất là **15×15**.

---

## 2. Bàn cờ và Quân cờ (15×15)

### 2.1. Cấu trúc bàn cờ 15×15
- **Kích thước:** Lưới vuông gồm **15 hàng × 15 cột**, tạo thành tổng cộng **225 ô** (vị trí đánh cờ).
- **Cách đặt quân:**
  - Theo **thói quen truyền thống Việt Nam** (bắt nguồn từ vở ô ly), người chơi đánh ký hiệu **vào bên trong ô vuông**.
  - Theo **bàn cờ chuẩn quốc tế (Gomoku)**, quân cờ có thể đặt **trên các giao điểm** của lưới 15×15. Về mặt logic và luật chơi, hai cách thể hiện này hoàn toàn tương đương nhau (đều là ma trận 15×15 = 225 điểm).
- **Hệ tọa độ quy ước (tham khảo khi ghi biên bản hoặc lập trình):**
  - **Cột (trục ngang):** Đánh chữ cái từ **`A` đến `O`** (15 cột, từ trái sang phải).
  - **Hàng (trục dọc):** Đánh số từ **`1` đến `15`** (từ trên xuống dưới hoặc từ dưới lên trên tùy quy ước).
  - **Ô trung tâm (tâm bàn cờ):** Vị trí **`H8`** (hàng 8, cột H).
### 2.2. Quân cờ và phân lượt
- **Số lượng người chơi:** 2 người.
- **Ký hiệu / Quân cờ:**
  - **Người chơi 1 (`X` hoặc quân Đen):** Mặc định là bên **đi trước**.
  - **Người chơi 2 (`O` hoặc quân Trắng):** Mặc định là bên **đi sau**.
- Trong các loạt nhiều ván, hai người chơi thường **luân phiên đổi bên đi trước** sau mỗi ván để đảm bảo công bằng.

---

## 3. Cách chơi (Trình tự một ván đấu)

1. **Khởi tạo:** Bàn cờ 15×15 ban đầu trống hoàn toàn (0 quân).
2. **Nước đi đầu tiên:** Người cầm quân **`X`** đánh quân đầu tiên vào **1 ô bất kỳ** trên bàn cờ (thường chọn khu vực trung tâm như `H8` để dễ mở rộng 4 hướng).
3. **Luân phiên đánh cờ:**
   - Hai người chơi lần lượt thay phiên nhau đặt **1 quân cờ** của mình vào **1 ô còn trống** trên bàn cờ.
   - Mỗi lượt chỉ được đi đúng **1 nước**.
4. **Nguyên tắc cố định quân:**
   - Không được đánh đè lên ô đã có quân (`X` hoặc `O`).
   - Quân cờ sau khi đã đặt xuống bàn thì **không được di chuyển, không được ăn quân, và không được rút lại** (trừ trường hợp chơi giải trí có thỏa thuận cho "xin đi lại").
5. **Kết thúc ván đấu:** Ván cờ dừng lại ngay lập tức khi một bên đạt điều kiện **thắng**, khi bàn cờ kín hết 225 ô (**hòa**), hoặc một bên **xin thua**.

---

## 4. Luật Thắng – Thua – Hòa (Trọng tâm Luật Việt Nam)

### 4.1. Điều kiện thắng hợp lệ
Một người chơi giành chiến thắng ngay tại lượt đi của mình nếu tạo được một **hàng gồm 5 quân liên tiếp** cùng loại theo **1 trong 4 hướng**:
- **Hàng ngang** (trái ↔ phải)
- **Hàng dọc** (trên ↕ dưới)
- **Đường chéo chính** (`\`, trên-trái ↔ dưới-phải)
- **Đường chéo phụ** (`/`, dưới-trái ↔ trên-phải)

**VÀ thỏa mãn điều kiện cốt lõi của luật Việt Nam:** Hàng 5 quân đó **KHÔNG bị chặn cả hai đầu** bởi quân của đối phương.

Các trường hợp **THẮNG hợp lệ** (ví dụ với quân `X`):
- **Hở cả hai đầu (5 thông):**
  ```text
  _ X X X X X _
  ```
- **Chỉ bị chặn một đầu, đầu còn lại trống:**
  ```text
  O X X X X X _     hoặc     _ X X X X X O
  ```

### 4.2. Trường hợp bị vô hiệu — Chặn hai đầu
Nếu 5 quân `X` liên tiếp nhau nhưng **cả hai ô kề sát hai đầu** của dãy đó đều đang có quân `O` của đối thủ đứng chặn:

```text
O X X X X X O   -->   KHÔNG THẮNG (ván đấu tiếp tục!)
```

**Lưu ý quan trọng:**
- Nếu một nước đi vừa tạo thành một hàng 5 bị chặn hai đầu (không thắng), **nhưng đồng thời** tạo thành một hàng 5 khác theo hướng khác **không** bị chặn hai đầu, thì người chơi **vẫn thắng** nhờ đường hợp lệ kia.
- Các quân trong một dãy 5 đã bị chặn hai đầu (`O X X X X X O`) vẫn nằm bình thường trên bàn cờ và có thể kết hợp với các quân khác để tạo thành đường thắng mới theo các hướng còn lại.

### 4.3. Các trường hợp đặc biệt cần thống nhất trên bàn 15×15

Khi áp dụng luật dân gian lên bàn cờ cố định 15×15, có 3 tình huống biên phổ biến cần nắm rõ:

#### a) Hàng 5 quân nằm sát cạnh (biên) bàn cờ `|`
- **Một đầu sát biên, một đầu trống (`| X X X X X _`):** **Thắng hợp lệ** theo mọi quy ước (vì nhiều nhất chỉ bị giới hạn bởi biên ở 1 phía).
- **Một đầu sát biên, một đầu bị quân đối thủ chặn (`| X X X X X O`):** Tồn tại 2 cách hiểu nhỏ:
  1. **Quy ước phổ biến nhất (theo đúng câu chữ "chặn hai đầu bởi quân địch"):** Biên bàn cờ **không phải** quân đối thủ, nên mới chỉ bị chặn 1 đầu bởi `O` → **Vẫn thắng**.
  2. **Quy ước chặt (một số phần mềm/nhóm chơi):** Coi cạnh bàn cờ như bức tường chặn không thể đi tiếp được nữa → tương đương bị chặn 2 đầu → **Không thắng**.
  > **Khuyến nghị:** Hai người chơi (hoặc luật giải đấu/app) nên thống nhất quy ước cho trường hợp `| X X X X X O` trước khi bắt đầu.

#### b) Hàng từ 6 quân liên tiếp trở lên (Trường liên / Overline)
- **Theo luật Caro Việt Nam truyền thống (phổ thông):** Tạo được **từ 5 quân liên tiếp trở lên** (5, 6, 7... quân) mà **không bị chặn cả hai đầu** đều được tính là **Thắng** (ví dụ `_ X X X X X X _` thắng; còn `O X X X X X X O` bị chặn 2 đầu thì không thắng). Tình huống 6 quân thường xảy ra khi người chơi đặt 1 quân nối liền hai đoạn rời nhau (`X X _ X X X` → điền vào ô giữa thành 6 quân).
- **Theo biến thể chuẩn hóa "Đúng 5 quân" (Exact 5):** Một số hệ thống thi đấu yêu cầu **chính xác 5 quân liên tiếp** (nếu thành 6 quân trở lên thì không thắng). Trong luật Việt Nam truyền thống, cách tính **5 quân trở lên (≥ 5)** vẫn thông dụng hơn cả.

#### c) Các nước đôi (3-3, 4-4)
- Trong **luật Caro Việt Nam truyền thống**, người chơi **được phép** đi tất cả các nước đôi như **3-3**, **4-4**, **4-3** hay nối hàng dài **≥ 6 quân** cho cả hai bên `X` và `O`. (Không áp dụng các lệnh cấm nước như trong cờ Renju của Nhật Bản).

### 4.4. Điều kiện Hòa và Đầu hàng
- **Hòa cờ do kín bàn:** Khi toàn bộ **225 ô** trên bàn cờ 15×15 đã được đánh kín mà không có bên nào tạo được hàng 5 hợp lệ → Ván đấu kết thúc **Hòa**.
- **Hòa theo thỏa thuận:** Hai người chơi có thể chủ động đề nghị và đồng ý hòa khi nhận thấy bàn cờ không còn khả năng tạo thế thắng.
- **Xin thua (đầu hàng):** Một bên có thể nhận thua sớm bất kỳ lúc nào khi nhận thấy đối phương đã thiết lập được thế thắng chắc chắn không thể đỡ.

---

## 5. Các thế cờ và Thuật ngữ phổ biến

Nắm rõ các thế cờ giúp người chơi nhận diện nguy hiểm và tổ chức tấn công hiệu quả (lấy `X` làm ví dụ, `_` là ô trống):

| Thế cờ | Hình thái mẫu | Ý nghĩa & Mức độ nguy hiểm |
| :--- | :--- | :--- |
| **5 mở / 5 chặn 1 đầu** | `_ X X X X X _`<br>`O X X X X X _` | **Thắng ngay lập tức** (theo luật Việt Nam). |
| **5 bị chặn 2 đầu** | `O X X X X X O` | **Vô hiệu**, chưa thể thắng ở đường này. |
| **4 thông (Tứ thông)** | `_ X X X X _` | **Thắng chắc 100%** ở lượt sau: đối thủ chỉ chặn được 1 đầu, đầu còn lại vẫn mở để tạo 5 hợp lệ. |
| **4 chặn 1 đầu (Tứ chặn)** | `O X X X X _` | **Đe dọa trực tiếp:** Buộc đối thủ phải chặn ngay đầu trống còn lại, nếu không sẽ thua ở lượt kế tiếp. |
| **4 hở cách** | `X X _ X X`<br>`X _ X X X` | **Nguy hiểm tương đương 4 chặn 1 đầu:** Nếu đối thủ không điền chặn vào ô trống ở giữa, lượt sau đánh vào đó sẽ thành 5. |
| **3 thông (Tam thông)** | `_ X X X _`<br>`O _ X X X _ _` | Có thể phát triển thành **4 thông** ở lượt tiếp theo nếu đối phương bỏ qua. Lưu ý cần đủ khoảng trống 2 bên để không bị thành 4 chặn 2 đầu (`O X X X _ O` tuy 3 quân nhưng bị khóa mất không gian phát triển thành 5!). |
| **3 hở cách (Tam hở)** | `_ X _ X X _` | Rất dễ đánh lừa người mới; tương đương **3 thông** vì chỉ cần điền vào ô giữa là thành 4 thông. |

### Các đòn "Nước đôi" quyết định ván đấu
Vì đối thủ mỗi lượt chỉ chặn được **1 ô**, mục tiêu chiến thuật của Caro là tạo **ít nhất 2 mối đe dọa cùng lúc** chỉ bằng **1 nước đi**:
1. **Thế 4–3 (Tứ – Tam):** Một nước đi vừa tạo **4 chặn 1 đầu**, vừa tạo **3 thông**. Đối thủ buộc phải đỡ nước 4, ta lập tức biến nước 3 thành **4 thông** → chắc chắn thắng.
2. **Thế 4–4 (Song tứ):** Một nước đi tạo **2 đường 4** cùng lúc. Đối thủ chỉ chặn được 1 đường, đường kia thành 5 → thắng ngay lượt sau.
3. **Thế 3–3 (Song tam):** Một nước đi tạo **2 đường 3 thông**. Nếu đối thủ không có nước 4 để phản công (cướp lượt), lượt sau ta biến đường 3 còn lại thành **4 thông** → chắc chắn thắng.

---


## 6. So sánh nhanh: Caro Việt Nam vs Gomoku vs Renju (15×15)

| Tiêu chí | Caro truyền thống (Việt Nam) | Gomoku tự do (Freestyle) | Gomoku chuẩn (Standard) | Renju (Chuyên nghiệp) |
| :--- | :--- | :--- | :--- | :--- |
| **Kích thước bàn chuẩn** | 15×15 (hoặc vô hạn trên giấy) | 15×15 | 15×15 | 15×15 |
| **Luật chặn hai đầu** | **Có** (chặn 2 đầu không thắng) | Không | Không | Không |
| **Số quân để thắng** | 5 quân (hoặc ≥ 5 tùy quy ước) | ≥ 5 quân | Đúng 5 quân | Đen: đúng 5 / Trắng: ≥ 5 |
| **Cấm nước đôi (3-3, 4-4, 6+)** | **Không cấm** | Không cấm | Không cấm | **Cấm đối với Đen** |
| **Quy tắc khai cuộc đổi quân** | Không bắt buộc | Tùy chọn | Tùy chọn | Có (Swap / Soosyrv / Taraguchi) |

