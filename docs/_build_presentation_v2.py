# -*- coding: utf-8 -*-
"""JamikiFund — презентация защиты диплома (modern design)."""
import io, os, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml

DOCS = r"d:\JAMIKIFUND\docs"
OUT = os.path.join(DOCS, "JamikiFund_защита_диплома.pptx")
OUT_ASCII = os.path.join(DOCS, "JamikiFund_defense.pptx")

# Palette
BG_DARK   = RGBColor(0x0A, 0x16, 0x28)
BG_CARD   = RGBColor(0x12, 0x2B, 0x45)
BG_CARD2  = RGBColor(0x0D, 0x22, 0x38)
ACCENT    = RGBColor(0x33, 0xF0, 0xFA)
ACCENT2   = RGBColor(0x00, 0xD4, 0xE8)
PRIMARY   = RGBColor(0x00, 0x36, 0x50)
WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
MUTED     = RGBColor(0x94, 0xA3, 0xB8)
GREEN     = RGBColor(0x34, 0xD3, 0x99)
ORANGE    = RGBColor(0xFB, 0x92, 0x3C)
PURPLE    = RGBColor(0xA7, 0x8B, 0xFA)

W = Inches(13.333)
H = Inches(7.5)


def svg_to_png(svg_path, png_path, width=1600):
    try:
        from svglib.svglib import svg2rlg
        from reportlab.graphics import renderPM
        drawing = svg2rlg(svg_path)
        if not drawing:
            return False
        scale = width / drawing.width
        drawing.width = width
        drawing.height = drawing.height * scale
        drawing.scale(scale, scale)
        renderPM.drawToFile(drawing, png_path, fmt="PNG")
        return os.path.exists(png_path)
    except Exception as e:
        print("SVG:", e)
        return False


def run(r, size=16, bold=False, color=WHITE, name="Segoe UI"):
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    r.font.name = name


def rect(slide, l, t, w, h, fill, line=None, lw=0, radius=None):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                                l, t, w, h)
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line:
        sh.line.color.rgb = line
        sh.line.width = Pt(lw or 1)
    else:
        sh.line.fill.background()
    if radius and hasattr(sh, "adjustments") and len(sh.adjustments) > 0:
        sh.adjustments[0] = radius
    return sh


def textbox(slide, l, t, w, h, text, size=16, bold=False, color=WHITE, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    run(r, size, bold, color)
    return tb


def bullets(slide, items, l, t, w, size=14, color=MUTED, spacing=4):
    tb = slide.shapes.add_textbox(l, t, w, Inches(5))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(spacing)
        r = p.add_run()
        r.text = item
        run(r, size, False, color)


def footer(slide, num, total=10):
    """Нижняя полоса прогресса."""
    bar_w = W * (num / total)
    rect(slide, 0, Inches(7.35), bar_w, Inches(0.15), ACCENT)
    rect(slide, bar_w, Inches(7.35), W - bar_w, Inches(0.15), RGBColor(0x1A, 0x30, 0x48))
    textbox(slide, Inches(12.3), Inches(7.05), Inches(0.9), Inches(0.3),
            f"{num}/{total}", 10, False, MUTED, PP_ALIGN.RIGHT)


def slide_bg(slide, dark=True, slide_num=None, total=10):
    r = rect(slide, 0, 0, W, H, BG_DARK if dark else WHITE)
    # subtle accent blob top-right
    blob = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(9), Inches(-2.5), Inches(6), Inches(6))
    blob.fill.solid()
    blob.fill.fore_color.rgb = RGBColor(0x00, 0x50, 0x70)
    blob.line.fill.background()
    if slide_num:
        footer(slide, slide_num, total)
    else:
        rect(slide, 0, Inches(7.35), W, Inches(0.15), ACCENT)


def header(slide, num, title, subtitle=None):
    badge = rect(slide, Inches(0.45), Inches(0.35), Inches(0.55), Inches(0.55), ACCENT, radius=0.3)
    textbox(slide, Inches(0.45), Inches(0.42), Inches(0.55), Inches(0.4),
            str(num), 14, True, BG_DARK, PP_ALIGN.CENTER)
    textbox(slide, Inches(1.15), Inches(0.32), Inches(10), Inches(0.55),
            title, 30, True, WHITE)
    if subtitle:
        textbox(slide, Inches(1.15), Inches(0.82), Inches(10), Inches(0.4),
                subtitle, 13, False, MUTED)
    rect(slide, Inches(0.45), Inches(1.15), Inches(2.5), Inches(0.04), ACCENT)


def card(slide, l, t, w, h, title=None, accent=ACCENT):
    c = rect(slide, l, t, w, h, BG_CARD, accent, 1.5, 0.08)
    rect(slide, l, t, w, Inches(0.06), accent)
    if title:
        textbox(slide, l + Inches(0.2), t + Inches(0.15), w - Inches(0.4), Inches(0.4),
                title, 13, True, ACCENT)
    return c


def icon_circle(slide, l, t, emoji, label, sub="", accent=ACCENT):
    circ = slide.shapes.add_shape(MSO_SHAPE.OVAL, l, t, Inches(0.75), Inches(0.75))
    circ.fill.solid()
    circ.fill.fore_color.rgb = BG_CARD2
    circ.line.color.rgb = accent
    circ.line.width = Pt(2)
    textbox(slide, l, t + Inches(0.12), Inches(0.75), Inches(0.5),
            emoji, 22, False, WHITE, PP_ALIGN.CENTER)
    textbox(slide, l - Inches(0.1), t + Inches(0.85), Inches(1.5), Inches(0.35),
            label, 11, True, WHITE, PP_ALIGN.CENTER)
    if sub:
        textbox(slide, l - Inches(0.15), t + Inches(1.15), Inches(1.6), Inches(0.5),
                sub, 9, False, MUTED, PP_ALIGN.CENTER)


def add_transition(slide, kind="fade"):
    """Отключено: кастомные transition-элементы ломают открытие в некоторых версиях PowerPoint."""
    return


def pic(slide, path, l, t, w):
    if path and os.path.exists(path):
        slide.shapes.add_picture(path, l, t, width=w)


# --- assets ---
er_png = os.path.join(DOCS, "_er_v2.png")
comp_png = os.path.join(DOCS, "_comp_v2.png")
svg_to_png(os.path.join(DOCS, "jamikifund-er-diagram.svg"), er_png, 1500)
svg_to_png(os.path.join(DOCS, "jamikifund-component-diagram.svg"), comp_png, 1300)
deploy_png = os.path.join(DOCS, "jamikifund-deployment-diagram.png")

prs = Presentation()
prs.slide_width = W
prs.slide_height = H
blank = prs.slide_layouts[6]

# ===================== SLIDE 1 — HERO =====================
s = prs.slides.add_slide(blank)
slide_bg(s)
# big glow
glow = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(3), Inches(1), Inches(7), Inches(7))
glow.fill.solid()
glow.fill.fore_color.rgb = RGBColor(0x00, 0x60, 0x80)
glow.line.fill.background()

# logo circle
logo = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(5.9), Inches(0.6), Inches(1.5), Inches(1.5))
logo.fill.solid()
logo.fill.fore_color.rgb = ACCENT
logo.line.fill.background()
textbox(s, Inches(5.9), Inches(0.85), Inches(1.5), Inches(0.8), "♥", 40, False, BG_DARK, PP_ALIGN.CENTER)

textbox(s, Inches(0.8), Inches(2.3), Inches(11.5), Inches(0.8),
        "JamikiFund", 52, True, ACCENT, PP_ALIGN.CENTER)
textbox(s, Inches(0.8), Inches(3.1), Inches(11.5), Inches(0.7),
        "Мобильное программное средство краудфандинга", 22, False, WHITE, PP_ALIGN.CENTER)
textbox(s, Inches(0.8), Inches(3.75), Inches(11.5), Inches(0.5),
        "Flutter  ·  FastAPI  ·  PostgreSQL  ·  Redis", 14, False, MUTED, PP_ALIGN.CENTER)

# info cards bottom
for i, (lbl, val) in enumerate([
    ("Выполнил", "ФИО студента · группа ___"),
    ("Руководитель", "ФИО · учёная степень"),
    ("Год", "2026"),
]):
    x = Inches(0.8 + i * 4.2)
    card(s, x, Inches(5.0), Inches(3.8), Inches(1.1))
    textbox(s, x + Inches(0.25), Inches(5.15), Inches(3.3), Inches(0.3), lbl, 11, True, ACCENT)
    textbox(s, x + Inches(0.25), Inches(5.5), Inches(3.3), Inches(0.4), val, 13, False, WHITE)

textbox(s, Inches(0.8), Inches(6.55), Inches(11.5), Inches(0.4),
        "Защита дипломной работы", 12, False, MUTED, PP_ALIGN.CENTER)
add_transition(s, "fade")

# ===================== SLIDE 2 — GOAL =====================
s = prs.slides.add_slide(blank)
slide_bg(s, slide_num=2)
header(s, 1, "Цель и задачи", "Предметная область — краудфандинг социальных проектов")

card(s, Inches(0.45), Inches(1.45), Inches(6.1), Inches(2.2), "Цель")
textbox(s, Inches(0.7), Inches(1.95), Inches(5.6), Inches(1.5),
        "Разработать программное средство JamikiFund: мобильное приложение (Android) "
        "и серверную часть для создания проектов, модерации и поддержки донатами.",
        14, False, MUTED)

card(s, Inches(0.45), Inches(3.85), Inches(6.1), Inches(2.8), "Предметная область")
textbox(s, Inches(0.7), Inches(4.35), Inches(5.6), Inches(2),
        "Краудфандинг — коллективный сбор средств на социальные и благотворительные "
        "инициативы. Автор создаёт проект → модерация → публикация → поддержка пользователями.",
        14, False, MUTED)

# numbered tasks
card(s, Inches(6.8), Inches(1.45), Inches(6.1), Inches(5.2), "Задачи")
tasks = [
    "Анализ предметной области и аналогов",
    "Проектирование архитектуры и БД",
    "Реализация REST API и Flutter-приложения",
    "Авторизация, модерация, кэш Redis",
    "Тестирование и деплой на Railway",
]
for i, t in enumerate(tasks):
    y = Inches(2.0 + i * 0.85)
    num = rect(s, Inches(7.05), y, Inches(0.45), Inches(0.45), ACCENT, radius=0.5)
    textbox(s, Inches(7.05), y + Inches(0.05), Inches(0.45), Inches(0.35),
            str(i + 1), 14, True, BG_DARK, PP_ALIGN.CENTER)
    textbox(s, Inches(7.65), y + Inches(0.05), Inches(5), Inches(0.4), t, 14, False, WHITE)
add_transition(s, "push")

# ===================== SLIDE 3 — ANALOGS =====================
s = prs.slides.add_slide(blank)
slide_bg(s, slide_num=3)
header(s, 2, "Аналоги", "Сравнение с существующими решениями")

analogs = [
    ("Planeta.ru", "✓ Аудитория\n✓ Проверенные проекты", "✗ Нет моб. клиента\n✗ Общая платформа", MUTED),
    ("Boosty", "✓ Подписки\n✓ Платежи", "✗ Контент-креаторы\n✗ Не для соц. проектов", MUTED),
    ("GoFundMe", "✓ Простой сбор", "✗ Зарубежный\n✗ Другая юрисдiction", MUTED),
    ("JamikiFund ★", "✓ Моб. клиент\n✓ Модерация\n✓ Push + Redis", "✗ MVP без платежей", ACCENT),
]
for i, (name, pros, cons, col) in enumerate(analogs):
    x = Inches(0.35 + i * 3.25)
    card(s, x, Inches(1.5), Inches(3.05), Inches(5.3), name if i < 3 else None)
    if i == 3:
        rect(s, x, Inches(1.5), Inches(3.05), Inches(5.3), BG_CARD2, ACCENT, 2, 0.08)
        rect(s, x, Inches(1.5), Inches(3.05), Inches(0.06), ACCENT)
        textbox(s, x + Inches(0.2), Inches(1.65), Inches(2.6), Inches(0.35), name, 14, True, ACCENT)
    textbox(s, x + Inches(0.2), Inches(2.2), Inches(2.6), Inches(1.5), pros, 12, False, GREEN)
    rect(s, x + Inches(0.2), Inches(3.8), Inches(2.6), Inches(0.02), MUTED)
    textbox(s, x + Inches(0.2), Inches(4.0), Inches(2.6), Inches(1.5), cons, 12, False, ORANGE)
add_transition(s, "fade")

# ===================== SLIDE 4 — USE CASE =====================
s = prs.slides.add_slide(blank)
slide_bg(s, slide_num=4)
header(s, 3, "Варианты использования", "UML Use Case — функционал системы")

# system boundary
boundary = rect(s, Inches(3.5), Inches(1.6), Inches(6.5), Inches(5.0), BG_CARD2, ACCENT, 1.5, 0.05)
textbox(s, Inches(3.7), Inches(1.75), Inches(6), Inches(0.35),
        "« JamikiFund »", 12, True, ACCENT, PP_ALIGN.CENTER)

use_cases = [
    (Inches(4.2), Inches(2.3), "Лента проектов"),
    (Inches(6.5), Inches(2.3), "Поиск"),
    (Inches(8.8), Inches(2.3), "Донат"),
    (Inches(4.2), Inches(3.5), "Создание проекта"),
    (Inches(6.5), Inches(3.5), "Комментарии"),
    (Inches(8.8), Inches(3.5), "Профиль"),
    (Inches(5.5), Inches(4.8), "Модерация"),
    (Inches(7.5), Inches(4.8), "Push-уведомления"),
]
for x, y, label in use_cases:
    uc = rect(s, x, y, Inches(1.9), Inches(0.55), BG_CARD, ACCENT2, 1, 0.15)
    textbox(s, x, y + Inches(0.1), Inches(1.9), Inches(0.4), label, 10, False, WHITE, PP_ALIGN.CENTER)

# actors left
for i, (name, emoji, cases) in enumerate([
    ("Гость", "👁", "Лента · Поиск"),
    ("Пользователь", "👤", "Все функции"),
    ("Администратор", "⚙", "Модерация"),
]):
    y = Inches(2.0 + i * 1.6)
    icon_circle(s, Inches(0.6), y, emoji, name, cases, ACCENT if i == 1 else MUTED)
add_transition(s, "push")

# ===================== SLIDE 5 — MODELS =====================
s = prs.slides.add_slide(blank)
slide_bg(s, slide_num=5)
header(s, 4, "Модели и алгоритмы", "БД · бизнес-логика · методы проектирования")

card(s, Inches(0.45), Inches(1.45), Inches(5.5), Inches(5.5))
bullets(s, [
    "📦  PostgreSQL 16 — 9 таблиц",
    "    users · projects · donations",
    "    comments · likes · favorites",
    "    sessions · device_tokens · media",
    "",
    "⚙  Алгоритмы:",
    "    • bcrypt + JWT + Redis-сессии",
    "    • Модерация: pending → approved",
    "    • Донат → пересчёт current",
    "    • Кэш ленты TTL 5–10 мин",
    "",
    "📐  REST · Provider · RBAC",
], Inches(0.65), Inches(1.75), Inches(5.1), 13, MUTED, 3)

# ER in framed card
card(s, Inches(6.2), Inches(1.45), Inches(6.7), Inches(5.5))
pic(s, er_png if os.path.exists(er_png) else None, Inches(6.35), Inches(1.7), Inches(6.4))
textbox(s, Inches(6.2), Inches(6.55), Inches(6.7), Inches(0.3),
        "Рис. X.Y — Физическая модель БД", 10, False, MUTED, PP_ALIGN.CENTER)
add_transition(s, "fade")

# ===================== SLIDE 6 — TECH STACK =====================
s = prs.slides.add_slide(blank)
slide_bg(s, slide_num=6)
header(s, 5, "Технологии", "Клиент · Сервер · Инфраструктура")

stacks = [
    ("📱", "Flutter 3.5", "Dart · Provider · Dio", ACCENT),
    ("🔐", "Security", "JWT · bcrypt · SecureStorage", GREEN),
    ("🔔", "Firebase FCM", "Push-уведомления", ORANGE),
    ("⚡", "FastAPI", "Python 3.11 · async", ACCENT2),
    ("🗄", "PostgreSQL 16", "SQLAlchemy · Alembic", PURPLE),
    ("⚡", "Redis", "Кэш · сессии", ORANGE),
    ("🐳", "Docker", "Railway · CI/CD", MUTED),
    ("📡", "WebSocket", "Real-time обновления", GREEN),
]
for i, (icon, title, sub, col) in enumerate(stacks):
    col_i = i % 4
    row_i = i // 4
    x = Inches(0.45 + col_i * 3.2)
    y = Inches(1.55 + row_i * 2.7)
    card(s, x, y, Inches(2.95), Inches(2.3))
    textbox(s, x + Inches(0.2), y + Inches(0.25), Inches(0.6), Inches(0.5), icon, 28, False, col)
    textbox(s, x + Inches(0.2), y + Inches(0.85), Inches(2.5), Inches(0.4), title, 16, True, WHITE)
    textbox(s, x + Inches(0.2), y + Inches(1.3), Inches(2.5), Inches(0.5), sub, 11, False, MUTED)
add_transition(s, "wipe")

# ===================== SLIDE 7 — ARCHITECTURE =====================
s = prs.slides.add_slide(blank)
slide_bg(s, slide_num=7)
header(s, 6, "Архитектура", "Клиент–сервер · три уровня")

img = comp_png if os.path.exists(comp_png) else deploy_png
card(s, Inches(0.45), Inches(1.4), Inches(12.45), Inches(5.6))
pic(s, img, Inches(0.55), Inches(1.5), Inches(12.25))

# layer labels overlay
for lbl, x, col in [("VIEW", Inches(1), ACCENT), ("CONTROLLER", Inches(5), GREEN), ("BACKEND", Inches(9.5), ORANGE)]:
    pill = rect(s, x, Inches(1.55), Inches(1.8), Inches(0.35), col, radius=0.5)
    textbox(s, x, Inches(1.58), Inches(1.8), Inches(0.3), lbl, 10, True, BG_DARK, PP_ALIGN.CENTER)
add_transition(s, "push")

# ===================== SLIDE 8 — FEATURES =====================
s = prs.slides.add_slide(blank)
slide_bg(s, slide_num=8)
header(s, 7, "Особенности", "Что отличает JamikiFund от аналогов")

features = [
    ("🛡", "Модерация", "Контроль перед публикацией"),
    ("💱", "Мультивалютность", "USD · RUB · UZS · KZT"),
    ("🎬", "Видео-лента", "Кэш медиа на клиенте"),
    ("🔔", "Push FCM", "Донаты и комментарии"),
    ("🔒", "Rate limiting", "Защита от брутфорса"),
    ("⚡", "Redis-кэш", "Быстрая лента проектов"),
    ("📡", "WebSocket", "Real-time обновления"),
    ("🖥", "Админ-панель", "Модерация в браузере"),
]
for i, (icon, title, sub) in enumerate(features):
    col_i = i % 4
    row_i = i // 4
    x = Inches(0.45 + col_i * 3.2)
    y = Inches(1.5 + row_i * 2.65)
    card(s, x, y, Inches(2.95), Inches(2.2))
    textbox(s, x + Inches(0.2), y + Inches(0.2), Inches(0.6), Inches(0.5), icon, 26, False, ACCENT)
    textbox(s, x + Inches(0.2), y + Inches(0.85), Inches(2.5), Inches(0.35), title, 14, True, WHITE)
    textbox(s, x + Inches(0.2), y + Inches(1.25), Inches(2.5), Inches(0.5), sub, 11, False, MUTED)
add_transition(s, "fade")

# ===================== SLIDE 9 — DEMO =====================
s = prs.slides.add_slide(blank)
slide_bg(s, slide_num=9)
header(s, 8, "Демонстрация", "Сценарий: вход → лента → донат → поиск")

# phone mockup
phone = rect(s, Inches(4.5), Inches(1.4), Inches(4.3), Inches(5.5), BG_CARD2, ACCENT, 2, 0.12)
rect(s, Inches(5.8), Inches(1.55), Inches(1.7), Inches(0.12), MUTED, radius=0.5)  # notch
screen = rect(s, Inches(4.65), Inches(1.85), Inches(4.0), Inches(4.7), RGBColor(0x05, 0x10, 0x20), ACCENT2, 1, 0.05)

# play button
play_c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(6.1), Inches(3.5), Inches(1.2), Inches(1.2))
play_c.fill.solid()
play_c.fill.fore_color.rgb = ACCENT
play_c.line.fill.background()
textbox(s, Inches(6.1), Inches(3.65), Inches(1.2), Inches(0.8), "▶", 36, True, BG_DARK, PP_ALIGN.CENTER)

textbox(s, Inches(4.65), Inches(2.5), Inches(4.0), Inches(0.8),
        "Вставьте видео\n(45–60 сек)", 14, False, MUTED, PP_ALIGN.CENTER)

# steps right
steps = ["1  Запуск приложения", "2  Авторизация", "3  Лента проектов",
         "4  Поддержка (донат)", "5  Поиск проекта"]
card(s, Inches(9.1), Inches(1.8), Inches(3.8), Inches(4.5), "Сценарий")
for i, st in enumerate(steps):
    y = Inches(2.35 + i * 0.72)
    dot = rect(s, Inches(9.35), y, Inches(0.35), Inches(0.35), ACCENT, radius=0.5)
    textbox(s, Inches(9.35), y + Inches(0.02), Inches(0.35), Inches(0.3),
            str(i + 1), 10, True, BG_DARK, PP_ALIGN.CENTER)
    textbox(s, Inches(9.85), y + Inches(0.02), Inches(2.8), Inches(0.35), st[2:], 12, False, WHITE)
add_transition(s, "fade")

# ===================== SLIDE 10 — CONCLUSION =====================
s = prs.slides.add_slide(blank)
slide_bg(s, slide_num=10)
header(s, 9, "Заключение", "Результаты · перспективы · выводы")

card(s, Inches(0.45), Inches(1.45), Inches(5.8), Inches(5.5), "Результаты ✓")
results = [
    "Мобильное приложение Android (Flutter)",
    "REST API — 40+ endpoints (FastAPI)",
    "БД PostgreSQL — 9 таблиц",
    "Тестирование — 10+ тест-кейсов",
    "Production-деплой (Railway + Docker)",
]
for i, r in enumerate(results):
    y = Inches(2.0 + i * 0.75)
    textbox(s, Inches(0.7), y, Inches(5.3), Inches(0.4), f"✓  {r}", 13, False, GREEN)

card(s, Inches(6.5), Inches(1.45), Inches(3.2), Inches(5.5), "Перспективы →")
persp = ["Платёжные системы", "iOS-версия", "Аналитика для авторов", "2FA авторизация"]
for i, p in enumerate(persp):
    textbox(s, Inches(6.75), Inches(2.0 + i * 0.7), Inches(2.8), Inches(0.4),
            f"→  {p}", 13, False, ORANGE)

# big CTA
cta = rect(s, Inches(9.9), Inches(1.45), Inches(3.0), Inches(5.5), ACCENT, radius=0.08)
textbox(s, Inches(10.0), Inches(2.5), Inches(2.8), Inches(1.2),
        "Система готова к практическому использованию", 16, True, BG_DARK, PP_ALIGN.CENTER)
textbox(s, Inches(10.0), Inches(4.5), Inches(2.8), Inches(0.8),
        "Спасибо\nза внимание!", 28, True, BG_DARK, PP_ALIGN.CENTER)
textbox(s, Inches(10.0), Inches(5.8), Inches(2.8), Inches(0.4),
        "❓ Вопросы?", 14, False, PRIMARY, PP_ALIGN.CENTER)
add_transition(s, "fade")

# --- save ---
prs.save(OUT)
import shutil
for dst in (OUT_ASCII, os.path.join(DOCS, "JamikiFund_defense_v2.pptx")):
    try:
        shutil.copy(OUT, dst)
        print("Copy:", dst)
    except PermissionError:
        print("Skip (file open):", dst)
for tmp in (er_png, comp_png):
    if os.path.exists(tmp):
        os.remove(tmp)

print("OK:", OUT)
print("Слайдов:", len(prs.slides))
