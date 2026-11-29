import zlib
import struct
import os

class SimplePNG:
    def __init__(self, width, height, bg_color=(255, 255, 255, 255)):
        self.width = width
        self.height = height
        # Buffer of RGBA pixels
        self.pixels = [list(bg_color) for _ in range(width * height)]

    def set_pixel(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.pixels[y * self.width + x] = list(color)

    def draw_rect(self, x1, y1, x2, y2, color, fill=True):
        x_min, x_max = max(0, min(x1, x2)), min(self.width - 1, max(x1, x2))
        y_min, y_max = max(0, min(y1, y2)), min(self.height - 1, max(y1, y2))
        if fill:
            for y in range(y_min, y_max + 1):
                for x in range(x_min, x_max + 1):
                    self.set_pixel(x, y, color)
        else:
            for x in range(x_min, x_max + 1):
                self.set_pixel(x, y_min, color)
                self.set_pixel(x, y_max, color)
            for y in range(y_min, y_max + 1):
                self.set_pixel(x_min, y, color)
                self.set_pixel(x_max, y, color)

    def draw_line(self, x1, y1, x2, y2, color, thickness=1):
        # Bresenham's line algorithm
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx - dy
        x, y = x1, y1

        while True:
            for tx in range(-thickness//2, thickness//2 + 1):
                for ty in range(-thickness//2, thickness//2 + 1):
                    self.set_pixel(x + tx, y + ty, color)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def draw_text_simple(self, x, y, text, color, scale=2):
        # Simple 5x7 bitmap font for ASCII
        FONT = {
            'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
            'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
            'C': ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
            'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
            'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
            'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
            'G': ["01111", "10000", "10000", "10111", "10001", "10001", "01111"],
            'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
            'I': ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
            'J': ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
            'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
            'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
            'M': ["10001", "11011", "10101", "10001", "10001", "10001", "10001"],
            'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
            'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
            'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
            'Q': ["01110", "10001", "10001", "10001", "10101", "10011", "01111"],
            'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
            'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
            'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
            'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
            'V': ["10001", "10001", "10001", "10001", "01010", "01010", "00100"],
            'W': ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
            'X': ["10001", "01010", "00100", "00100", "01010", "10001", "10001"],
            'Y': ["10001", "01010", "00100", "00100", "00100", "00100", "00100"],
            'Z': ["11111", "00010", "00100", "01000", "10000", "10000", "11111"],
            '0': ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
            '1': ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
            '2': ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
            '3': ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
            '4': ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
            '5': ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
            '6': ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
            '7': ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
            '8': ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
            '9': ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
            ':': ["00000", "00100", "00000", "00000", "00100", "00000", "00000"],
            '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
            '%': ["11001", "11010", "00100", "01000", "01011", "10011", "00000"],
            '(': ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
            ')': ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
            '-': ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
            '+': ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
            '=': ["00000", "11111", "00000", "11111", "00000", "00000", "00000"],
            ' ': ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
            '/': ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
        }
        cx = x
        for char in text.upper():
            glyph = FONT.get(char, FONT[' '])
            for r_idx, row in enumerate(glyph):
                for c_idx, bit in enumerate(row):
                    if bit == '1':
                        for sx in range(scale):
                            for sy in range(scale):
                                self.set_pixel(cx + c_idx * scale + sx, y + r_idx * scale + sy, color)
            cx += 6 * scale

    def save(self, filepath):
        # Scanlines with filter byte 0
        raw_data = bytearray()
        for y in range(self.height):
            raw_data.append(0)  # Filter type: None
            row_start = y * self.width
            for x in range(self.width):
                raw_data.extend(self.pixels[row_start + x])

        compressed = zlib.compress(bytes(raw_data), 9)

        def make_chunk(chunk_type, data):
            chunk = chunk_type + data
            crc = zlib.crc32(chunk)
            return struct.pack(">I", len(data)) + chunk + struct.pack(">I", crc)

        ihdr_data = struct.pack(">IIBBBBB", self.width, self.height, 8, 6, 0, 0, 0)
        png = (
            b"\x89PNG\r\n\x1a\n"
            + make_chunk(b"IHDR", ihdr_data)
            + make_chunk(b"IDAT", compressed)
            + make_chunk(b"IEND", b"")
        )

        with open(filepath, "wb") as f:
            f.write(png)
        print(f"Chart successfully saved to {filepath} ({len(png)} bytes)")

def create_charts():
    out_dir = "D:/ATT/final_execution/OPTIMIZATION_GRAPHS"
    os.makedirs(out_dir, exist_ok=True)

    # -------------------------------------------------------------------------
    # CHART 1: FITNESS COMPARISON
    # -------------------------------------------------------------------------
    img1 = SimplePNG(900, 550, (248, 250, 252, 255))
    # Title
    img1.draw_text_simple(40, 30, "ATT 2.0: FITNESS SCORE COMPARISON BY VARIATION", (15, 23, 42, 255), scale=3)
    img1.draw_text_simple(40, 75, "AMRITA VISHWA VIDYAPEETHAM - 71 SESSIONS PILOT BENCHMARK", (71, 85, 105, 255), scale=2)

    # Chart bounds
    x_base, y_base = 120, 440
    chart_w, chart_h = 700, 320

    # Gridlines
    for pct in range(0, 101, 20):
        y_pos = y_base - int((pct / 100.0) * chart_h)
        img1.draw_line(x_base, y_pos, x_base + chart_w, y_pos, (226, 232, 240, 255), thickness=1)
        img1.draw_text_simple(x_base - 70, y_pos - 8, f"{pct}%", (100, 116, 139, 255), scale=2)

    # Axes
    img1.draw_line(x_base, y_base, x_base + chart_w, y_base, (15, 23, 42, 255), thickness=2)
    img1.draw_line(x_base, y_base - chart_h, x_base, y_base, (15, 23, 42, 255), thickness=2)

    variations = [
        ("CSP ONLY", 75.29, (14, 165, 233, 255)),       # Blue
        ("GA ONLY", 0.0, (239, 68, 68, 255)),           # Red
        ("CSP + GA", 75.29, (168, 85, 247, 255)),       # Purple
        ("CSP+GA+LS", 75.47, (16, 185, 129, 255)),      # Emerald Green
    ]

    bar_w = 90
    spacing = 160
    for idx, (label, val, col) in enumerate(variations):
        bx = x_base + 45 + idx * spacing
        bh = int((val / 100.0) * chart_h)
        by = y_base - bh
        if bh > 0:
            img1.draw_rect(bx, by, bx + bar_w, y_base, col, fill=True)
            img1.draw_text_simple(bx + 10, by - 25, f"{val:.2f}%", (15, 23, 42, 255), scale=2)
        else:
            img1.draw_rect(bx, y_base - 4, bx + bar_w, y_base, col, fill=True)
            img1.draw_text_simple(bx + 15, y_base - 25, "0.00%", (239, 68, 68, 255), scale=2)

        # Labels
        img1.draw_text_simple(bx - 10, y_base + 15, label, (30, 41, 59, 255), scale=2)

    img1.save(os.path.join(out_dir, "fitness_comparison.png"))

    # -------------------------------------------------------------------------
    # CHART 2: EXECUTION TIME COMPARISON
    # -------------------------------------------------------------------------
    img2 = SimplePNG(900, 550, (248, 250, 252, 255))
    img2.draw_text_simple(40, 30, "ATT 2.0: EXECUTION TIME COMPARISON (SECONDS)", (15, 23, 42, 255), scale=3)
    img2.draw_text_simple(40, 75, "LOWER IS FASTER - PRODUCTION TARGET < 30.0 SECONDS", (71, 85, 105, 255), scale=2)

    # Gridlines (0.0 to 2.0s)
    for s in [0.0, 0.5, 1.0, 1.5, 2.0]:
        y_pos = y_base - int((s / 2.0) * chart_h)
        img2.draw_line(x_base, y_pos, x_base + chart_w, y_pos, (226, 232, 240, 255), thickness=1)
        img2.draw_text_simple(x_base - 80, y_pos - 8, f"{s:.1f}S", (100, 116, 139, 255), scale=2)

    img2.draw_line(x_base, y_base, x_base + chart_w, y_base, (15, 23, 42, 255), thickness=2)
    img2.draw_line(x_base, y_base - chart_h, x_base, y_base, (15, 23, 42, 255), thickness=2)

    times = [
        ("CSP ONLY", 0.090, (14, 165, 233, 255)),
        ("GA ONLY", 1.431, (249, 115, 22, 255)),
        ("CSP + GA", 1.572, (168, 85, 247, 255)),
        ("CSP+GA+LS", 1.560, (16, 185, 129, 255)),
    ]

    for idx, (label, val, col) in enumerate(times):
        bx = x_base + 45 + idx * spacing
        bh = int((val / 2.0) * chart_h)
        by = y_base - bh
        img2.draw_rect(bx, by, bx + bar_w, y_base, col, fill=True)
        img2.draw_text_simple(bx + 10, by - 25, f"{val:.3f}S", (15, 23, 42, 255), scale=2)
        img2.draw_text_simple(bx - 10, y_base + 15, label, (30, 41, 59, 255), scale=2)

    img2.save(os.path.join(out_dir, "execution_time_comparison.png"))

    # -------------------------------------------------------------------------
    # CHART 3: HARD VIOLATION REDUCTION
    # -------------------------------------------------------------------------
    img3 = SimplePNG(900, 550, (248, 250, 252, 255))
    img3.draw_text_simple(40, 30, "ATT 2.0: HARD VIOLATION AUDIT (H1 - H20)", (15, 23, 42, 255), scale=3)
    img3.draw_text_simple(40, 75, "ZERO HARD VIOLATIONS REQUIRED FOR INSTITUTIONAL ADMISSION", (71, 85, 105, 255), scale=2)

    # Gridlines (0 to 160)
    for v in [0, 40, 80, 120, 160]:
        y_pos = y_base - int((v / 160.0) * chart_h)
        img3.draw_line(x_base, y_pos, x_base + chart_w, y_pos, (226, 232, 240, 255), thickness=1)
        img3.draw_text_simple(x_base - 60, y_pos - 8, f"{v}", (100, 116, 139, 255), scale=2)

    img3.draw_line(x_base, y_base, x_base + chart_w, y_base, (15, 23, 42, 255), thickness=2)
    img3.draw_line(x_base, y_base - chart_h, x_base, y_base, (15, 23, 42, 255), thickness=2)

    violations = [
        ("CSP ONLY", 0, (16, 185, 129, 255)),
        ("GA ONLY", 145, (239, 68, 68, 255)),
        ("CSP + GA", 0, (16, 185, 129, 255)),
        ("CSP+GA+LS", 0, (16, 185, 129, 255)),
    ]

    for idx, (label, val, col) in enumerate(violations):
        bx = x_base + 45 + idx * spacing
        bh = int((val / 160.0) * chart_h)
        by = y_base - bh
        if bh > 0:
            img3.draw_rect(bx, by, bx + bar_w, y_base, col, fill=True)
            img3.draw_text_simple(bx + 15, by - 25, f"{val}", (239, 68, 68, 255), scale=2)
        else:
            img3.draw_rect(bx, y_base - 6, bx + bar_w, y_base, col, fill=True)
            img3.draw_text_simple(bx + 25, y_base - 25, "0", (16, 185, 129, 255), scale=2)
        img3.draw_text_simple(bx - 10, y_base + 15, label, (30, 41, 59, 255), scale=2)

    img3.save(os.path.join(out_dir, "hard_violation_reduction.png"))

if __name__ == '__main__':
    create_charts()
