"""
turinglab/visualizer.py
-----------------------
Turing makinesi çalışmasının her adımını Pillow ile PNG olarak kaydeder.

Kullanım:
    from turinglab.visualizer import visualize_run
    from turinglab import TuringMachine

    tm = TuringMachine.from_yaml("machines/unary_to_binary.yaml")
    result = tm.run("111")
    visualize_run(result, output_dir="steps")
"""

import os
from pathlib import Path
from typing import Optional

from .tm_engine import RunResult, Configuration

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "Pillow kurulu değil. Lütfen çalıştırın: pip install pillow"
    ) from exc

# ── Renk paleti ────────────────────────────────────────────────────────────────
BG_COLOR       = (18, 18, 32)       # koyu lacivert arka plan
TAPE_BG        = (30, 30, 50)       # şerit hücre arka planı
TAPE_BORDER    = (80, 100, 160)     # hücre çerçevesi
HEAD_BG        = (255, 200, 0)      # okuyucu kafa: sarı
HEAD_FG        = (20, 20, 30)       # okuyucu kafa yazı rengi
CELL_FG        = (210, 220, 255)    # normal hücre yazı rengi
STATE_ACCEPT   = (50, 200, 100)     # kabul durumu rengi
STATE_REJECT   = (220, 60, 60)      # red durumu rengi
STATE_NORMAL   = (100, 160, 255)    # normal durum rengi
TEXT_COLOR     = (200, 210, 230)    # genel yazı rengi
STEP_COLOR     = (150, 150, 180)    # adım bilgisi rengi

# ── Boyutlar ───────────────────────────────────────────────────────────────────
IMG_WIDTH    = 900
IMG_HEIGHT   = 320
CELL_W       = 52
CELL_H       = 52
CELL_MARGIN  = 4
TAPE_Y       = 160          # şeridin dikey merkezi


def _load_font(size: int) -> "ImageFont.ImageFont":
    """Sistem fontu yoksa varsayılan PIL fontunu döner."""
    candidates = [
        "consola.ttf", "Consolas.ttf",
        "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf",
        "cour.ttf", "Courier New Bold.ttf",
    ]
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except (OSError, IOError):
            continue
    # Fallback: PIL'in varsayılan bitmap fontu (büyütülemez)
    return ImageFont.load_default()


# Fontları bir kere yükle
_FONT_BIG   = _load_font(26)
_FONT_MED   = _load_font(18)
_FONT_SMALL = _load_font(14)


def _center_text(draw: "ImageDraw.ImageDraw", text: str,
                 x: int, y: int, font, color):
    """Metni (x, y) merkezine hizalı yazar."""
    bbox = draw.textbbox((0, 0), text, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    draw.text((x - w // 2, y - h // 2), text, font=font, fill=color)


def _draw_step(config: Configuration, step_index: int, total_steps: int,
               machine_name: str, is_final: bool, final_reason: str,
               accepted: Optional[bool]) -> "Image.Image":
    """Tek bir adım için PIL Image döner."""
    img = Image.new("RGB", (IMG_WIDTH, IMG_HEIGHT), BG_COLOR)
    draw = ImageDraw.Draw(img)

    # ── Başlık ──────────────────────────────────────────────────────────────
    draw.text((20, 14), machine_name, font=_FONT_BIG, fill=TEXT_COLOR)
    step_txt = f"Adım {step_index} / {total_steps}"
    bbox = draw.textbbox((0, 0), step_txt, font=_FONT_MED)
    draw.text((IMG_WIDTH - bbox[2] - 20, 18), step_txt,
              font=_FONT_MED, fill=STEP_COLOR)

    # ── Durum kutusu ────────────────────────────────────────────────────────
    state = config.state
    if is_final and accepted is True:
        state_color = STATE_ACCEPT
    elif is_final and accepted is False:
        state_color = STATE_REJECT
    else:
        state_color = STATE_NORMAL

    state_box_x, state_box_y = 20, 70
    draw.rounded_rectangle(
        [state_box_x, state_box_y, state_box_x + 180, state_box_y + 50],
        radius=10, fill=state_color
    )
    _center_text(draw, f"q: {state}",
                 state_box_x + 90, state_box_y + 25, _FONT_MED, HEAD_FG)

    # ── Şerit ───────────────────────────────────────────────────────────────
    tape_chars = list(config.tape) if config.tape else ["B"]
    head = config.head_position

    # Solda ve sağda birer boş hücre ekle (görsel konfor)
    visible_start = max(0, head - 6)
    visible_end   = min(len(tape_chars) - 1, head + 7)
    visible_chars = tape_chars[visible_start: visible_end + 1]
    # Görünür bölgede kafa indeksi
    head_in_view  = head - visible_start

    total_cells  = len(visible_chars)
    tape_total_w = total_cells * (CELL_W + CELL_MARGIN) - CELL_MARGIN
    tape_start_x = (IMG_WIDTH - tape_total_w) // 2
    tape_top     = TAPE_Y - CELL_H // 2

    for i, ch in enumerate(visible_chars):
        cx = tape_start_x + i * (CELL_W + CELL_MARGIN)
        is_head = (i == head_in_view)

        cell_bg  = HEAD_BG    if is_head else TAPE_BG
        cell_fg  = HEAD_FG    if is_head else CELL_FG
        border   = HEAD_BG    if is_head else TAPE_BORDER

        draw.rectangle(
            [cx, tape_top, cx + CELL_W, tape_top + CELL_H],
            fill=cell_bg, outline=border, width=2
        )
        _center_text(draw, ch,
                     cx + CELL_W // 2, tape_top + CELL_H // 2,
                     _FONT_BIG, cell_fg)

    # Kafa oku (▼)
    arrow_x = tape_start_x + head_in_view * (CELL_W + CELL_MARGIN) + CELL_W // 2
    draw.text((arrow_x - 8, tape_top - 26), "▼", font=_FONT_MED, fill=HEAD_BG)

    # ── Alt bilgi ───────────────────────────────────────────────────────────
    if is_final:
        if accepted:
            fin_txt = f"✓ KABUL EDİLDİ ({final_reason})"
            fin_col = STATE_ACCEPT
        else:
            fin_txt = f"✗ REDDEDİLDİ ({final_reason})"
            fin_col = STATE_REJECT
        _center_text(draw, fin_txt, IMG_WIDTH // 2, IMG_HEIGHT - 28,
                     _FONT_MED, fin_col)
    else:
        _center_text(draw,
                     f"Şerit uzunluğu: {len(tape_chars)}  |  Kafa: {head}",
                     IMG_WIDTH // 2, IMG_HEIGHT - 28,
                     _FONT_SMALL, STEP_COLOR)

    return img


def visualize_run(
    result: RunResult,
    machine_name: str = "Turing Machine",
    output_dir: str = "steps",
    prefix: str = "step",
) -> list[str]:
    """
    RunResult içindeki her Configuration adımı için PNG kaydeder.

    Parametreler
    ----------
    result       : tm.run() çıktısı
    machine_name : PNG başlığında gösterilecek isim
    output_dir   : PNG dosyalarının kaydedileceği klasör
    prefix       : dosya adı öneki (ör. "step" → step_000.png)

    Döner
    -----
    Kaydedilen PNG dosya yollarının listesi
    """
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    history = result.history
    total   = len(history)
    saved   = []

    for idx, config in enumerate(history):
        is_final = (idx == total - 1)
        img = _draw_step(
            config        = config,
            step_index    = idx,
            total_steps   = total - 1,
            machine_name  = machine_name,
            is_final      = is_final,
            final_reason  = result.reason if is_final else "",
            accepted      = result.accepted if is_final else None,
        )
        fname = out / f"{prefix}_{idx:04d}.png"
        img.save(str(fname))
        saved.append(str(fname))

    print(f"[visualizer] {len(saved)} PNG kaydedildi -> {out.resolve()}")
    return saved
