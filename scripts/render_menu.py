#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
render_menu.py - 餐牌长条式输出器
- 单页:1 个餐厅的完整菜单板
- 适合:发布到小红书/朋友圈当"美食海报"
- 风格:玻璃拟态 + 菜单板
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from AppKit import NSAttributedString, NSFont, NSColor, NSBitmapImageRep, NSGraphicsContext
from Foundation import NSMakeSize
from io import BytesIO
import os, sys, json, argparse

W, H = 1080, 1440

# 复用 render_trip 的 helper
def measure_text(text, font_size):
    ns_str = NSAttributedString.alloc().initWithString_attributes_(
        text, {'NSFont': NSFont.fontWithName_size_("Hiragino Sans GB", font_size)})
    return int(ns_str.size().width), int(ns_str.size().height)

def render_text_img(text, font_size, fill_rgb=(40, 35, 30)):
    try:
        ns_str = NSAttributedString.alloc().initWithString_attributes_(
            text, {
                'NSFont': NSFont.fontWithName_size_("Hiragino Sans GB", font_size),
                'NSColor': NSColor.colorWithCalibratedRed_green_blue_alpha_(
                    fill_rgb[0]/255, fill_rgb[1]/255, fill_rgb[2]/255, 1.0)
            })
        size = ns_str.size()
        w_px = max(int(size.width) + 20, int(len(text)*font_size*0.7) + 10)
        h_px = max(int(size.height) + 20, int(font_size*1.6))
        rep = NSBitmapImageRep.alloc().initWithBitmapDataPlanes_pixelsWide_pixelsHigh_bitsPerSample_samplesPerPixel_hasAlpha_isPlanar_colorSpaceName_bytesPerRow_bitsPerPixel_(
            None, w_px, h_px, 8, 4, True, False, "NSDeviceRGBColorSpace", 0, 32)
        NSGraphicsContext.saveGraphicsState()
        NSGraphicsContext.setCurrentContext_(NSGraphicsContext.graphicsContextWithBitmapImageRep_(rep))
        ns_str.drawAtPoint_((5, 5))
        NSGraphicsContext.restoreGraphicsState()
        png_data = rep.representationUsingType_properties_(4, {})
        pil = Image.open(BytesIO(bytes(png_data))).convert('RGBA')
        bbox = pil.getbbox()
        if bbox: pil = pil.crop(bbox)
        return pil
    except: return None

def paste_text(img, x, y, text, font_size, fill_rgb=(40, 35, 30)):
    pil = render_text_img(text, font_size, fill_rgb)
    if pil: img.alpha_composite(pil, (int(x), int(y)))
    return pil

def render_emoji(emoji, size=80):
    try:
        ns_str = NSAttributedString.alloc().initWithString_attributes_(
            emoji, {'NSFont': NSFont.fontWithName_size_("Apple Color Emoji", size)})
        pad = max(20, size // 2)
        w_px = size + pad * 2
        h_px = size + pad * 2
        rep = NSBitmapImageRep.alloc().initWithBitmapDataPlanes_pixelsWide_pixelsHigh_bitsPerSample_samplesPerPixel_hasAlpha_isPlanar_colorSpaceName_bytesPerRow_bitsPerPixel_(
            None, w_px, h_px, 8, 4, True, False, "NSDeviceRGBColorSpace", 0, 32)
        NSGraphicsContext.saveGraphicsState()
        NSGraphicsContext.setCurrentContext_(NSGraphicsContext.graphicsContextWithBitmapImageRep_(rep))
        ns_str.drawAtPoint_((pad, pad))
        NSGraphicsContext.restoreGraphicsState()
        png_data = rep.representationUsingType_properties_(4, {})
        pil = Image.open(BytesIO(bytes(png_data))).convert('RGBA')
        bbox = pil.getbbox()
        if bbox: pil = pil.crop(bbox)
        return pil
    except: return None

def paste_emoji(img, x, y, emoji, size=80):
    pil = render_emoji(emoji, size)
    if pil:
        img.alpha_composite(pil, (int(x - pil.width/2), int(y - pil.height)))

def draw_background(img, palette="cream"):
    palettes = {
        "cream": [(255, 250, 240), (245, 240, 225), (235, 225, 200)],
        "warm":  [(255, 235, 215), (240, 220, 195), (220, 195, 165)],
    }
    c1, c2, c3 = palettes.get(palette, palettes["cream"])
    for y in range(H):
        t = y / H
        r = int(c1[0] + (c3[0]-c1[0])*t)
        g = int(c1[1] + (c3[1]-c1[1])*t)
        b = int(c1[2] + (c3[2]-c1[2])*t)
        ImageDraw.Draw(img).line([(0,y),(W,y)], fill=(r,g,b,255))

def render_menu_page(page_data, page_idx, total):
    """单张菜单牌页"""
    img = Image.new('RGBA', (W, H), (0,0,0,255))
    draw_background(img, "cream")

    # 顶部:餐厅名(大)+ 菜系标签
    restaurant = page_data.get('place', '餐厅')
    cuisine = page_data.get('cuisine', '')
    paste_text(img, 60, 80, restaurant, 42, (40, 35, 30))

    # 菜系色块
    cuisine_w, _ = measure_text(cuisine, 16)
    if cuisine_w > 0:
        # 简单矩形背景
        d = ImageDraw.Draw(img)
        d.rectangle([60, 145, 60+cuisine_w+30, 180], fill=(200, 60, 50, 255))
    paste_text(img, 75, 150, cuisine, 16, (255, 255, 255))

    # 评分(右)
    rating = page_data.get('rating', '')
    if rating:
        rating_w, _ = measure_text(f"⭐ {rating}", 22)
        paste_text(img, W - rating_w - 60, 80, f"⭐ {rating}", 22, (200, 60, 50))

    # 分隔线
    d = ImageDraw.Draw(img)
    d.line([(60, 210), (W-60, 210)], fill=(180, 170, 155, 255), width=2)

    # 推荐菜列表(横排)
    dishes = page_data.get('signature_dishes', [])[:6]
    y = 250
    paste_text(img, 60, y, "🍽 招牌菜", 28, (40, 35, 30))
    y += 50
    for i, dish in enumerate(dishes):
        # 序号
        d.rectangle([60, y, 90, y+44], fill=(200, 60, 50, 255), )
        paste_text(img, 67, y+10, f"{i+1:02d}", 20, (255, 255, 255))
        # 菜名
        paste_text(img, 110, y+8, dish, 26, (40, 35, 30))
        # 价格(右对齐)
        price = page_data.get('price_per_person', '')
        if price:
            price_w, _ = measure_text(price, 18)
            paste_text(img, W - price_w - 60, y+12, price, 18, (200, 60, 50))
        y += 60

    # 分隔
    d.line([(60, y+20), (W-60, y+20)], fill=(180, 170, 155, 255), width=1)

    # 餐厅信息
    y += 50
    paste_text(img, 60, y, "📍 位置", 22, (200, 60, 50))
    y += 35
    address = page_data.get('address', '')[:36]
    paste_text(img, 60, y, address, 18, (90, 80, 70))
    y += 30

    if page_data.get('queue_time'):
        paste_text(img, 60, y, "⏱ 排队", 22, (200, 60, 50))
        y += 35
        paste_text(img, 60, y, page_data.get('queue_time', ''), 18, (90, 80, 70))
        y += 30

    # 评分(米其林 / 大众 / Google)
    if page_data.get('michelin_stars'):
        y += 10
        stars = page_data['michelin_stars']
        paste_text(img, 60, y, "🌟 " + stars + " 米其林", 24, (180, 30, 50))
        y += 35
    if page_data.get('dianping_rating'):
        paste_text(img, 60, y, f"📍 大众点评 {page_data['dianping_rating']}", 20, (40, 35, 30))

    # 底部:封面 / 餐厅
    paste_text(img, 60, H-80, f"🍜 餐牌 · No.{page_idx:02d} / {total:02d}", 16, (130, 120, 110))
    paste_text(img, W-200, H-80, "长按可保存", 16, (130, 120, 110))

    return img

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("food_json")
    parser.add_argument("outdir")
    parser.add_argument("--filter", help="只输出特定 meal,例如 lunch/dinner")
    args = parser.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    with open(args.food_json) as f:
        data = json.load(f)

    pages = data.get('pages', [])
    if args.filter:
        pages = [p for p in pages if p.get('meal') == args.filter]

    total = len(pages)
    print(f"📋 输出 {total} 张菜单牌...")

    for i, page in enumerate(pages):
        cuisine = page.get('cuisine', '其他')
        meal = page.get('meal', 'meal')
        place = page.get('place', '餐厅')[:14]
        out_name = f"{i+1:02d}_{meal}_{place}_{cuisine}.png"
        out_path = os.path.join(args.outdir, out_name)
        img = render_menu_page(page, i+1, total)
        img.convert('RGB').save(out_path, 'PNG', optimize=True)
        print(f"  ✅ {out_name}")

    print(f"\n全部 {total} 张输出到 {args.outdir}/")

if __name__ == "__main__":
    main()
