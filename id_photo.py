# -*- coding: utf-8 -*-
"""
证件照相纸排版工具 V2.10.3
更新：
1. --help 输出完整输入规格：1寸 295x413、2寸 413x579（竖版，300DPI，±2px 容差）
2. 明确支持格式（JPG/PNG/BMP/TIFF 等 PIL 可解码格式，内部转 RGB）
3. 缺 -s/-m 时报错追加 --help 指引
4. V2.10.3 混排对齐方式与前端 id_photo.html 对齐：统一锚定底部「4 张横放1寸」的 4 列列网格
   - mix_2x2in_9x1in：首排 2 张横2寸铺满前 3 列（中间为自然宽缝），竖1寸压第 4 列，下两排同左缘
   - mix_5x2in_4x1in：2×2 横2寸铺满前 3 列，竖2寸底缘与 2 寸块底边齐平（原先为垂直居中）
   - mix_4x2in_6x1in：两排 2 寸右缘落在第 3/4 列分界，竖1寸压第 4 列
5. 其余布局逻辑与 V2.10.2 一致
"""

import os
import sys
import argparse
from PIL import Image, ImageDraw, ImageFont

# ==================== 标准化退出码 ====================
EXIT_OK = 0
EXIT_ARG_ERR = 1
EXIT_FILE_NOT_FOUND = 2
EXIT_IMAGE_DECODE_ERR = 3
EXIT_PIXEL_MISMATCH = 4
EXIT_LAYOUT_OVERFLOW = 5
EXIT_IO_WRITE_ERR = 6
EXIT_UNKNOWN = 9

# ==================== 基础参数 ====================
DPI = 300


def mm2px(mm):
    return int(round(mm * DPI / 25.4))


# 标准证件照像素 (width, height)
PX_1IN_V = (295, 413)   # 正放1寸
PX_1IN_H = (413, 295)   # 横放1寸
PX_2IN_V = (413, 579)   # 正放2寸
PX_2IN_H = (579, 413)   # 横放2寸

# 相纸横版尺寸
PAPER_5IN = (mm2px(127), mm2px(89))
PAPER_6IN = (mm2px(152), mm2px(102))

MARGIN = mm2px(2)
GAP = mm2px(1)

BG_COLOR = (255, 255, 255)
RECT_COLOR = (30, 90, 180)
FACE_OUTLINE_COLOR = (90, 130, 190)
TEXT_COLOR = (0, 0, 0)
CUTLINE_COLOR = (170, 170, 170)

# 模式常量（单一来源）
ALL_MODES = [
    "full_1", "full_1h", "full_2",
    "mix_2x2in_4x1in",
    "mix_2x2in_9x1in", "mix_5x2in_4x1in", "mix_4x2in_6x1in",
]
FIVE_INCH_ONLY_MODES = {"mix_2x2in_4x1in"}
SIX_INCH_ONLY_MODES = {"mix_2x2in_9x1in", "mix_5x2in_4x1in", "mix_4x2in_6x1in"}
MIX_MODES = FIVE_INCH_ONLY_MODES | SIX_INCH_ONLY_MODES
ONE_INCH_ONLY_MODES = {"full_1", "full_1h"}

# ==================== 帮助文本（集中维护） ====================
PROG_DESC = (
    "证件照相纸排版工具 V2.10.3 —— 把标准 1 寸 / 2 寸证件照拼版到 5 寸或 6 寸相纸。"
)

PROG_EPILOG = """\
==================== 输入图片规格要求 ====================
【1 寸照片】（--img1）
    像素尺寸 : 295 x 413 像素（宽 x 高，竖版）
    物理尺寸 : 25mm x 35mm @ 300 DPI
    允许误差 : ±2 像素（如 293~297 x 411~415）
    方向要求 : 必须竖版（高 > 宽）；若上传横图会告警并可能方向错误

【2 寸照片】（--img2）
    像素尺寸 : 413 x 579 像素（宽 x 高，竖版）
    物理尺寸 : 35mm x 49mm @ 300 DPI
    允许误差 : ±2 像素（如 411~415 x 577~581）
    方向要求 : 必须竖版（高 > 宽）；程序会自动旋转为横版用于排版

【格式要求】
    支持格式 : JPG / JPEG / PNG / BMP / TIFF 等 PIL 可解码的常见位图格式
    色彩模式 : 内部统一转为 RGB，透明通道会被丢弃（透明处变黑，建议先铺白底）
    文件大小 : 无硬性限制；建议单张 < 20MB 以保证处理速度
    背景建议 : 纯色背景（白 / 蓝 / 红），避免花哨纹理影响裁切线识别

【相纸尺寸】
    -s 5 : 5 寸横版相纸（127mm x 89mm）
    -s 6 : 6 寸横版相纸（152mm x 102mm）

【排版模式 -m】（命名规则：mix_{n2}x2in_{n1}x1in = n2 张 2 寸 + n1 张 1 寸）
    full_1            : 纯 1 寸竖版（5寸 8 张 / 6寸 10 张）
    full_1h           : 纯 1 寸横版（5寸 9 张 / 6寸 12 张）
    full_2            : 纯 2 寸横版（5寸 4 张 / 6寸 4 张）
    mix_2x2in_4x1in   : 2 张 2 寸 + 4 张 1 寸           （仅 5 寸）
    mix_2x2in_9x1in   : 2 张 2 寸 + 9 张 1 寸           （仅 6 寸）
    mix_5x2in_4x1in   : 5 张 2 寸 + 4 张 1 寸           （仅 6 寸）
    mix_4x2in_6x1in   : 4 张 2 寸 + 6 张 1 寸           （仅 6 寸）

    对齐规则：混排模式统一以底部「4 张横放 1 寸」形成的 4 列列网格为基准
              （第 4 列放竖版照片，2 寸横放铺满前 3 列，与前端 id_photo.html 完全一致）

【使用示例】
    # 1) 生成所有布局预览图（不消耗照片，用于挑选模式）
    python id_photo.py --export-layout-preview

    # 2) 6 寸，2 张 2 寸 + 9 张 1 寸
    python id_photo.py -s 6 -m mix_2x2in_9x1in --img1 1inch.jpg --img2 2inch.jpg -o out.jpg

    # 3) 只校验坐标不生成图片（推荐先跑一次）
    python id_photo.py -s 6 -m mix_2x2in_9x1in --img1 1inch.jpg --img2 2inch.jpg --dry-run

【退出码】
    0 成功 | 1 参数错误 | 2 文件不存在 | 3 图片解码失败
    4 像素尺寸不符 | 5 布局越界 | 6 写出失败 | 9 未知错误
==========================================================
"""


# ==================== 工具函数 ====================
def err_print(msg):
    print(f"❌ {msg}", file=sys.stderr)


def check_bounds(canvas_w, canvas_h, x, y, pic_w, pic_h):
    """判断单张照片是否超出画布边界"""
    if x < 0 or y < 0 or (x + pic_w) > canvas_w or (y + pic_h) > canvas_h:
        return True
    return False


def _append_checked(place_list, W, H, x, y, pw, ph, mode):
    """越界则报错退出，否则加入占位列表"""
    if check_bounds(W, H, x, y, pw, ph):
        err_print(f"布局越界：mode={mode}")
        sys.exit(EXIT_LAYOUT_OVERFLOW)
    place_list.append((x, y, pw, ph))


def _place_grid(place_list, W, H, start_x, start_y, cols, rows, pw, ph, mode, gap=GAP):
    """按 rows 行 cols 列排布相同尺寸照片"""
    for r in range(rows):
        for c in range(cols):
            x = start_x + c * (pw + gap)
            y = start_y + r * (ph + gap)
            _append_checked(place_list, W, H, x, y, pw, ph, mode)


def _col_grid(avail_W, cols, col_w):
    """
    以「cols 列 × 每列 col_w 宽」的等宽列网格为水平基准（对齐前端 id_photo.html）。
    混排布局统一对齐到底部「4 张横放 1 寸」形成的列网格：
        第 4 列左缘 = start_x + 3 * step
        前 3 列总宽 = 3 * col_w + 2 * GAP
    返回：(网格左缘 start_x, 列步长 step)
    """
    total_w = cols * col_w + (cols - 1) * GAP
    start_x = MARGIN + (avail_W - total_w) // 2
    return start_x, col_w + GAP


def _pair_gap(col4_x, grid_x, pic_w):
    """
    两张宽 pic_w 的照片铺满「前 3 列」时，两图之间自然形成的宽缝。
    保证第 2 张的右缘落在第 3、4 列分界线上（即 col4_x - GAP）。
    """
    pair_w = col4_x - GAP - grid_x
    return pair_w - 2 * pic_w


def validate_and_load(img_path, expected_size, name):
    """严格校验输入图片像素尺寸"""
    if not os.path.exists(img_path):
        err_print(f"找不到文件：{img_path}")
        sys.exit(EXIT_FILE_NOT_FOUND)

    try:
        img = Image.open(img_path).convert("RGB")
    except Exception as e:
        err_print(f"无法读取图片 {img_path}：{e}")
        sys.exit(EXIT_IMAGE_DECODE_ERR)

    w, h = img.size
    tw, th = expected_size

    if abs(w - tw) > 2 or abs(h - th) > 2:
        err_print(
            f"拒绝处理：{name} 尺寸为 {w}x{h}，"
            f"不符合 300DPI 标准尺寸 {tw}x{th}。"
        )
        err_print("请先裁剪为标准像素后再重试。运行 --help 可查看完整规格。")
        sys.exit(EXIT_PIXEL_MISMATCH)

    if w > h:
        print(
            f"⚠️ 警告：{name} 宽大于高，"
            f"请确认人脸方向是否正确（标准证件照应为竖版）。",
            file=sys.stderr
        )

    print(f"✅ {name} 尺寸校验通过 ({w}x{h})")
    return img


def draw_face_outline(draw, x, y, pw, ph):
    """绘制人脸外形椭圆框（无五官），自动跟随照片方向"""
    if pw >= ph:
        face_w = int(pw * 0.55)
        face_h = int(ph * 0.38)
    else:
        face_w = int(pw * 0.42)
        face_h = int(ph * 0.55)

    fx0 = x + (pw - face_w) // 2
    fy0 = y + (ph - face_h) // 2
    fx1 = fx0 + face_w
    fy1 = fy0 + face_h
    draw.ellipse([fx0, fy0, fx1, fy1], outline=FACE_OUTLINE_COLOR, width=2)


# ==================== 布局坐标计算 ====================
def calc_layout_coords(paper_size, mode):
    """
    统一计算布局坐标。
    返回：画布宽高、可用区域宽高、照片占位列表 [(x, y, w, h), ...]
    """
    W, H = paper_size
    avail_W = W - 2 * MARGIN
    avail_H = H - 2 * MARGIN

    # 尺寸统一命名：(width, height)
    w1v, h1v = PX_1IN_V   # 295 x 413
    w1h, h1h = PX_1IN_H   # 413 x 295
    w2v, h2v = PX_2IN_V   # 413 x 579
    w2h, h2h = PX_2IN_H   # 579 x 413

    place_list = []

    if mode in SIX_INCH_ONLY_MODES and W == PAPER_5IN[0]:
        err_print(f"{mode} 仅支持6寸相纸")
        sys.exit(EXIT_LAYOUT_OVERFLOW)
    if mode in FIVE_INCH_ONLY_MODES and W == PAPER_6IN[0]:
        err_print(f"{mode} 仅支持5寸相纸")
        sys.exit(EXIT_LAYOUT_OVERFLOW)

    # ---------- full_1：全正放1寸 ----------
    if mode == "full_1":
        cols, rows = (4, 2) if W == PAPER_5IN[0] else (5, 2)
        total_w = cols * w1v + (cols - 1) * GAP
        total_h = rows * h1v + (rows - 1) * GAP
        if total_w > avail_W or total_h > avail_H:
            err_print(f"布局空间不足：mode={mode}，需要 {total_w}x{total_h}，可用 {avail_W}x{avail_H}")
            sys.exit(EXIT_LAYOUT_OVERFLOW)
        start_x = MARGIN + (avail_W - total_w) // 2
        start_y = MARGIN + (avail_H - total_h) // 2
        _place_grid(place_list, W, H, start_x, start_y, cols, rows, w1v, h1v, mode)

    # ---------- full_1h：全横放1寸 ----------
    elif mode == "full_1h":
        cols, rows = (3, 3) if W == PAPER_5IN[0] else (4, 3)
        total_w = cols * w1h + (cols - 1) * GAP
        total_h = rows * h1h + (rows - 1) * GAP
        if total_w > avail_W or total_h > avail_H:
            err_print(f"布局空间不足：mode={mode}，需要 {total_w}x{total_h}，可用 {avail_W}x{avail_H}")
            sys.exit(EXIT_LAYOUT_OVERFLOW)
        start_x = MARGIN + (avail_W - total_w) // 2
        start_y = MARGIN + (avail_H - total_h) // 2
        _place_grid(place_list, W, H, start_x, start_y, cols, rows, w1h, h1h, mode)

    # ---------- full_2：全横放2寸 ----------
    elif mode == "full_2":
        cols, rows = 2, 2
        total_w = cols * w2h + (cols - 1) * GAP
        total_h = rows * h2h + (rows - 1) * GAP
        if total_w > avail_W or total_h > avail_H:
            err_print(f"布局空间不足：mode={mode}，需要 {total_w}x{total_h}，可用 {avail_W}x{avail_H}")
            sys.exit(EXIT_LAYOUT_OVERFLOW)
        start_x = MARGIN + (avail_W - total_w) // 2
        start_y = MARGIN + (avail_H - total_h) // 2
        _place_grid(place_list, W, H, start_x, start_y, cols, rows, w2h, h2h, mode)

    # ---------- mix_2x2in_4x1in：5寸，上排2横2寸 + 下排4竖1寸 ----------
    elif mode == "mix_2x2in_4x1in":
        top_w = 2 * w2h + GAP
        top_h = h2h
        bottom_w = 4 * w1v + 3 * GAP
        bottom_h = h1v
        total_w = max(top_w, bottom_w)
        total_h = top_h + GAP + bottom_h
        if total_w > avail_W or total_h > avail_H:
            err_print(f"布局空间不足：mode={mode}，需要 {total_w}x{total_h}，可用 {avail_W}x{avail_H}")
            sys.exit(EXIT_LAYOUT_OVERFLOW)

        start_x = MARGIN + (avail_W - total_w) // 2
        start_y = MARGIN + (avail_H - total_h) // 2

        top_x = start_x + (total_w - top_w) // 2
        _place_grid(place_list, W, H, top_x, start_y, 2, 1, w2h, h2h, mode)

        bottom_x = start_x + (total_w - bottom_w) // 2
        bottom_y = start_y + top_h + GAP
        _place_grid(place_list, W, H, bottom_x, bottom_y, 4, 1, w1v, h1v, mode)

    # ---------- mix_2x2in_9x1in：6寸，首排 2 横2寸 + 右侧 1 竖1寸，下两排各 4 横1寸 ----------
    # 对齐方式与前端一致：整体锚定底部 4 列 1 寸列网格，两排 1 寸与首排左缘同起
    elif mode == "mix_2x2in_9x1in":
        grid_x, step = _col_grid(avail_W, 4, w1h)
        col4_x = grid_x + 3 * step
        pair_gap = _pair_gap(col4_x, grid_x, w2h)

        bottom_w = 4 * w1h + 3 * GAP
        total_h = h2h + GAP + h1h + GAP + h1h
        if bottom_w > avail_W or total_h > avail_H:
            err_print(f"布局空间不足：mode={mode}，需要 {bottom_w}x{total_h}，可用 {avail_W}x{avail_H}")
            sys.exit(EXIT_LAYOUT_OVERFLOW)

        r1_y = MARGIN
        # 首排：两张横2寸铺满前 3 列，竖1寸压第 4 列
        _append_checked(place_list, W, H, grid_x, r1_y, w2h, h2h, mode)
        _append_checked(place_list, W, H, grid_x + w2h + pair_gap, r1_y, w2h, h2h, mode)
        _append_checked(place_list, W, H, col4_x, r1_y, w1v, h1v, mode)

        r2_y = r1_y + h2h + GAP
        r3_y = r2_y + h1h + GAP
        _place_grid(place_list, W, H, grid_x, r2_y, 4, 1, w1h, h1h, mode)
        _place_grid(place_list, W, H, grid_x, r3_y, 4, 1, w1h, h1h, mode)

    # ---------- mix_5x2in_4x1in：6寸，左上 2×2 横2寸 + 右侧跨两行竖2寸，底部 4 横1寸 ----------
    # 对齐方式与前端一致：列网格对齐；竖2寸左缘压第 4 列，底缘与 2 寸块底边齐平（一刀横裁到底）
    elif mode == "mix_5x2in_4x1in":
        grid_x, step = _col_grid(avail_W, 4, w1h)
        col4_x = grid_x + 3 * step
        pair_gap = _pair_gap(col4_x, grid_x, w2h)

        bottom_h = h1h
        bottom_w = 4 * w1h + 3 * GAP
        top_y = MARGIN
        block_bottom = top_y + 2 * h2h + GAP
        total_h = (block_bottom - top_y) + GAP + bottom_h
        if bottom_w > avail_W or total_h > avail_H:
            err_print(f"布局空间不足：mode={mode}，需要 {bottom_w}x{total_h}，可用 {avail_W}x{avail_H}")
            sys.exit(EXIT_LAYOUT_OVERFLOW)

        # 左上 2×2 张横2寸：横向铺满前 3 列，右缘落在第 3/4 列分界上
        _append_checked(place_list, W, H, grid_x, top_y, w2h, h2h, mode)
        _append_checked(place_list, W, H, grid_x + w2h + pair_gap, top_y, w2h, h2h, mode)
        _append_checked(place_list, W, H, grid_x, top_y + h2h + GAP, w2h, h2h, mode)
        _append_checked(place_list, W, H, grid_x + w2h + pair_gap, top_y + h2h + GAP, w2h, h2h, mode)

        # 右侧 1 张竖2寸：底缘与上方 2 寸块底边齐平
        _append_checked(place_list, W, H, col4_x, block_bottom - h2v, w2v, h2v, mode)

        # 底部一行 4 张横1寸，与列网格同起
        _place_grid(place_list, W, H, grid_x, block_bottom + GAP, 4, 1, w1h, bottom_h, mode)

    # ---------- mix_4x2in_6x1in：6寸，两排(2 横2寸 + 右侧 1 竖1寸) + 底部 4 横1寸 ----------
    # 对齐方式与前端一致：三处右缘分别落在第 3/4 列分界与第 4 列，竖1寸与所在排顶边齐平
    elif mode == "mix_4x2in_6x1in":
        grid_x, step = _col_grid(avail_W, 4, w1h)
        col4_x = grid_x + 3 * step
        pair_gap = _pair_gap(col4_x, grid_x, w2h)

        row_count = 2
        bottom_w = 4 * w1h + 3 * GAP
        total_h = row_count * h2h + (row_count - 1) * GAP + GAP + h1h
        if bottom_w > avail_W or total_h > avail_H:
            err_print(f"布局空间不足：mode={mode}，需要 {bottom_w}x{total_h}，可用 {avail_W}x{avail_H}")
            sys.exit(EXIT_LAYOUT_OVERFLOW)

        for r in range(row_count):
            y = MARGIN + r * (h2h + GAP)
            _append_checked(place_list, W, H, grid_x, y, w2h, h2h, mode)
            _append_checked(place_list, W, H, grid_x + w2h + pair_gap, y, w2h, h2h, mode)
            _append_checked(place_list, W, H, col4_x, y, w1v, h1v, mode)

        bottom_y = MARGIN + row_count * h2h + (row_count - 1) * GAP + GAP
        _place_grid(place_list, W, H, grid_x, bottom_y, 4, 1, w1h, h1h, mode)

    else:
        err_print(f"不支持的排版模式：{mode}")
        sys.exit(EXIT_ARG_ERR)

    return W, H, avail_W, avail_H, place_list


# ==================== 布局预览导出 ====================
def export_all_layout_preview():
    """批量导出全部布局预览图"""
    paper_def = [("5寸", PAPER_5IN), ("6寸", PAPER_6IN)]

    for paper_name, paper_size in paper_def:
        for m in ALL_MODES:
            if m in SIX_INCH_ONLY_MODES and paper_name == "5寸":
                print(f"⏭ 跳过：{paper_name}_{m}，该模式仅支持6寸")
                continue
            if m in FIVE_INCH_ONLY_MODES and paper_name == "6寸":
                print(f"⏭ 跳过：{paper_name}_{m}，该模式仅支持5寸")
                continue

            W, H, avail_W, avail_H, pos_list = calc_layout_coords(paper_size, m)
            canvas = Image.new("RGB", (W, H), BG_COLOR)
            draw = ImageDraw.Draw(canvas)

            draw.rectangle(
                [MARGIN, MARGIN, W - MARGIN, H - MARGIN],
                outline=(120, 120, 120),
                width=2
            )

            for (x, y, pw, ph) in pos_list:
                draw.rectangle([x, y, x + pw, y + ph], outline=RECT_COLOR, width=3)
                draw_face_outline(draw, x, y, pw, ph)

            try:
                font = ImageFont.truetype("simhei.ttf", 48)
            except Exception:
                font = ImageFont.load_default()

            draw.text((MARGIN + 10, MARGIN + 10), f"{paper_name} 模式:{m}",
                      font=font, fill=TEXT_COLOR)

            out_filename = f"{paper_name}_{m}.png"
            try:
                canvas.save(out_filename)
                print(f"✅ 已输出布局预览：{out_filename}，照片数量:{len(pos_list)}")
            except IOError as e:
                err_print(f"保存预览图失败 {out_filename}：{e}")
                sys.exit(EXIT_IO_WRITE_ERR)

    print("\n🎉 全部布局预览图导出完成！")


# ==================== 正式排版 ====================
def layout(paper_size, mode, img1, img2, out_path, dry_run=False):
    W, H, avail_W, avail_H, pos_list = calc_layout_coords(paper_size, mode)
    canvas = Image.new("RGB", (W, H), BG_COLOR)
    draw = ImageDraw.Draw(canvas)

    p1_v = img1
    p1_h = img1.rotate(90, expand=True) if img1 else None
    p2_v = img2
    p2_h = img2.rotate(90, expand=True) if img2 else None

    placed = 0
    coordinates = []

    for (x, y, pw, ph) in pos_list:
        coordinates.append((x, y, pw, ph))
        placed += 1

        if dry_run:
            continue

        if (pw, ph) == PX_1IN_V:
            pic = p1_v
        elif (pw, ph) == PX_1IN_H:
            pic = p1_h
        elif (pw, ph) == PX_2IN_V:
            pic = p2_v
        elif (pw, ph) == PX_2IN_H:
            pic = p2_h
        else:
            raise RuntimeError(f"未知照片尺寸: {pw}x{ph}")

        canvas.paste(pic, (x, y))
        draw.rectangle(
            [max(0, x - 1), max(0, y - 1), x + pw, y + ph],
            outline=CUTLINE_COLOR
        )

    if dry_run:
        print(f"\n[DRY-RUN] 排版模式: {mode}, 画布: {W}x{H}")
        print(f"可用区域: {avail_W}x{avail_H}")
        print(f"预计排入照片: {placed} 张")
        for i, (x, y, w, h) in enumerate(coordinates):
            print(f"  - 照片 {i + 1}: 坐标 ({x}, {y}), 尺寸 {w}x{h}")
        print("✅ 越界校验通过，未生成图片。")
        return

    try:
        canvas.save(out_path, dpi=(DPI, DPI), quality=100)
        print(f"✅ 排版完成：{out_path} (共 {placed} 张)")
    except IOError as e:
        err_print(f"输出文件写入失败：{out_path}：{e}")
        sys.exit(EXIT_IO_WRITE_ERR)
    except Exception as e:
        err_print(f"未知保存异常：{e}")
        sys.exit(EXIT_UNKNOWN)


# ==================== 主入口 ====================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=PROG_DESC,
        epilog=PROG_EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--img1", metavar="PATH",
        help="1寸照片路径（竖版 295x413 px，300DPI，±2px 容差，支持 JPG/PNG/BMP/TIFF）"
    )
    parser.add_argument(
        "--img2", metavar="PATH",
        help="2寸照片路径（竖版 413x579 px，300DPI，±2px 容差，支持 JPG/PNG/BMP/TIFF）"
    )
    parser.add_argument(
        "-s", "--size", choices=["5", "6"], metavar="{5,6}",
        help="相纸尺寸：5 = 5寸横版(127x89mm)，6 = 6寸横版(152x102mm)"
    )
    parser.add_argument(
        "-m", "--mode", choices=ALL_MODES, metavar="MODE",
        help="排版模式，可选：" + " / ".join(ALL_MODES)
    )
    parser.add_argument(
        "-o", "--output", default="排版输出.jpg", metavar="PATH",
        help="输出文件路径（默认：排版输出.jpg，按扩展名决定格式）"
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="只计算坐标并做越界校验，不生成图片（推荐先跑一次）"
    )
    parser.add_argument(
        "--export-layout-preview", action="store_true",
        help="批量导出全部布局预览图，文件名格式：5寸_模式名.png / 6寸_模式名.png"
    )

    try:
        args = parser.parse_args()
    except SystemExit:
        sys.exit(EXIT_ARG_ERR)

    if args.export_layout_preview:
        export_all_layout_preview()
        sys.exit(EXIT_OK)

    if not (args.size and args.mode):
        err_print("正式排版需要指定 -s 和 -m，或使用 --export-layout-preview 导出预览图。")
        err_print(f"运行 `python {os.path.basename(sys.argv[0])} --help` 查看完整规格与示例。")
        sys.exit(EXIT_ARG_ERR)

    if args.mode in ONE_INCH_ONLY_MODES and not args.img1:
        err_print(f"{args.mode} 模式必须提供 --img1（1寸照片，295x413）。")
        sys.exit(EXIT_ARG_ERR)

    if args.mode == "full_2" and not args.img2:
        err_print("full_2 模式必须提供 --img2（2寸照片，413x579）。")
        sys.exit(EXIT_ARG_ERR)

    if args.mode in MIX_MODES and (not args.img1 or not args.img2):
        err_print("mix 系列模式必须同时提供 --img1（295x413）和 --img2（413x579）。")
        sys.exit(EXIT_ARG_ERR)

    img1_obj = validate_and_load(args.img1, PX_1IN_V, "1寸照片") if args.img1 else None
    img2_obj = validate_and_load(args.img2, PX_2IN_V, "2寸照片") if args.img2 else None
    paper = PAPER_5IN if args.size == "5" else PAPER_6IN

    layout(paper, args.mode, img1_obj, img2_obj, args.output, dry_run=args.dry_run)