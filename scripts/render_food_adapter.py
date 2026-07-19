#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
美食 JSON → trip-planner JSON 适配器
- 把"meal" 字段转成 trip-planner 的 "events" 结构
- 合并 "signature_dishes" 到 "tips" 第一条
- 颜色按 cuisine 自动映射
"""
import json, sys, re

MEAL_TIMES = {'breakfast': '08:00', 'lunch': '12:30',
              'snack': '16:00', 'dinner': '19:00', 'supper': '22:00'}
MEAL_EMOJI = {'breakfast': '🍜', 'lunch': '🍱', 'snack': '🍰',
              'dinner': '🍲', 'supper': '🌃'}
CUISINE_COLOR = {
    '川式火锅': (200, 80, 80), '川菜': (200, 80, 80),
    '川式早餐': (255, 180, 80), '粤菜': (220, 130, 80),
    '日料': (180, 80, 200), '海鲜': (80, 180, 200),
    '老茶馆': (140, 180, 130), '宵夜': (200, 80, 100),
    '街头小吃': (255, 200, 100), '甜品': (255, 180, 200),
}

def adapt(food_data):
    pages = []
    for page in food_data.get('pages', []):
        m = re.search(r'Day\s*(\d+)', page.get('title', ''))
        day_num = int(m.group(1)) if m else len(pages) + 1
        meal = page.get('meal', '')
        ev = {
            'time': page.get('time', MEAL_TIMES.get(meal, '12:00')),
            'emoji': MEAL_EMOJI.get(meal, '🍽'),
            'place': page.get('place', ''),
            'desc': f"{page.get('cuisine', '')} · ¥{page.get('price_per_person', '')}"
        }
        ev2 = {
            'time': '排队',
            'emoji': '⏱',
            'place': page.get('queue_time', '现场排队'),
            'desc': f"评分 {page.get('rating', '')}"
        }
        dish_str = ' · '.join(page.get('signature_dishes', []))[:36]
        tips = [f"🍽 必点: {dish_str}"] + page.get('tips', [])
        pages.append({
            'day': day_num,
            'day_title': page.get('title', f'Day {day_num}'),
            'date': '',
            'theme': page.get('cuisine', '美食'),
            'color': CUISINE_COLOR.get(page.get('cuisine', ''), (200, 80, 80)),
            'cost': page.get('price_per_person', ''),
            'events': [ev, ev2],
            'tips': tips
        })
    return {
        'cover': food_data['cover'],
        'pages': pages,
        'essentials': food_data.get('essentials'),
        'cost': food_data.get('cost'),
        'back': food_data.get('back')
    }

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print('usage: python render_food_adapter.py <food.json> <out.json>')
        sys.exit(1)
    with open(sys.argv[1]) as f:
        data = json.load(f)
    adapted = adapt(data)
    with open(sys.argv[2], 'w', encoding='utf-8') as f:
        json.dump(adapted, f, ensure_ascii=False, indent=2)
    print(f"✅ 适配: {len(adapted['pages'])} 页 → {sys.argv[2]}")
