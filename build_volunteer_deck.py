# -*- coding: utf-8 -*-
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# Цветовая схема (Modern Dark)
BG_DARK = RGBColor(10, 22, 40)
ACCENT = RGBColor(51, 240, 250)
WHITE = RGBColor(255, 255, 255)
MUTED = RGBColor(148, 163, 184)

def setup_slide_bg(slide):
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = BG_DARK

def add_title_slide(prs, title_text, subtitle_text):
    slide_layout = prs.slide_layouts[6] # Blank
    slide = prs.slides.add_slide(slide_layout)
    setup_slide_bg(slide)

    # Title
    txBox = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(11), Inches(1.5))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.bold = True
    p.font.size = Pt(54)
    p.font.color.rgb = ACCENT
    p.alignment = PP_ALIGN.CENTER

    # Subtitle
    txBox2 = slide.shapes.add_textbox(Inches(1), Inches(4), Inches(11), Inches(1))
    tf2 = txBox2.text_frame
    p2 = tf2.paragraphs[0]
    p2.text = subtitle_text
    p2.font.size = Pt(24)
    p2.font.color.rgb = WHITE
    p2.alignment = PP_ALIGN.CENTER

def add_content_slide(prs, title_text, bullet_points):
    slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(slide_layout)
    setup_slide_bg(slide)

    # Title
    txBox = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(12), Inches(1))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.bold = True
    p.font.size = Pt(36)
    p.font.color.rgb = ACCENT

    # Bullets
    txBox2 = slide.shapes.add_textbox(Inches(1), Inches(1.8), Inches(11), Inches(5))
    tf2 = txBox2.text_frame
    tf2.word_wrap = True

    for point in bullet_points:
        p = tf2.add_paragraph()
        p.text = f"• {point}"
        p.font.size = Pt(20)
        p.font.color.rgb = WHITE
        p.space_before = Pt(15)

def create_presentation():
    prs = Presentation()
    # Set 16:9 ratio
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # 1. Title
    add_title_slide(prs, "JamikiFund", "Инвестируй время в добрые дела\nПлатформа волонтерской деятельности")

    # 2. Problem/Solution
    add_content_slide(prs, "Новый вектор развития", [
        "Переход от финансового краудфандинга к платформе добрых дел.",
        "Главный дефицит социальных инициатив — не деньги, а люди и компетенции.",
        "JamikiFund объединяет авторов проектов и активных помощников."
    ])

    # 3. Volunteer Features
    add_content_slide(prs, "Инструменты волонтера", [
        "Интеллектуальный поиск проектов по категориям и тегам.",
        "Анкета компетенций: навыки, мотивация и доступность.",
        "Прозрачная система участия: мониторинг набора команды.",
        "Прямое общение с автором через встроенную систему комментариев."
    ])

    # 4. For Creators
    add_content_slide(prs, "Инструменты автора", [
        "Управление лимитами: настройка максимального числа волонтеров.",
        "Формирование требований к участникам (Requirements).",
        "Модерация и контроль качества контента.",
        "Push-уведомления для мгновенной связи с командой."
    ])

    # 5. Technology Stack
    add_content_slide(prs, "Технологическая надежность", [
        "Backend: FastAPI — высокая производительность и кэширование (Redis).",
        "Frontend: Flutter — единый опыт на iOS и Android.",
        "QA: Автоматизированные сценарии Maestro для волонтерских путей.",
        "Безопасность: Ролевая модель доступа и модерация заявок."
    ])

    # 6. Conclusion
    add_title_slide(prs, "JamikiFund — Больше, чем фонд", "Это сообщество тех, кому не всё равно.")

    output_path = "JamikiFund_Volunteer_Presentation.pptx"
    prs.save(output_path)
    print(f"Презентация сохранена в: {output_path}")

if __name__ == "__main__":
    try:
        create_presentation()
    except ImportError:
        print("Ошибка: Библиотека python-pptx не установлена. Запустите: pip install python-pptx")
