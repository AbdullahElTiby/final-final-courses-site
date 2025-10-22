#!/usr/bin/env python3
"""
Script to add Arabic content to the database for testing
"""

import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'vibe_coding'))

from vibe_coding.database import init_database, db
from vibe_coding.models import Course, Article, Insight
from vibe_coding.app import create_app

def add_arabic_content():
    """Add Arabic content to existing courses and create sample content"""
    
    app = create_app()
    
    with app.app_context():
        # Update existing courses with Arabic content
        courses = Course.query.all()
        for course in courses:
            if not course.title_ar:
                course.title_ar = f"دورة {course.title}"
            if not course.description_ar:
                course.description_ar = f"هذه وصف عربي لدورة {course.title}. تعلم المهارات الأساسية في هذا المجال."
            if not course.category_ar:
                if course.category == 'Web Development':
                    course.category_ar = 'تطوير الويب'
                elif course.category == 'Python':
                    course.category_ar = 'بايثون'
                elif course.category == 'AI & Machine Learning':
                    course.category_ar = 'الذكاء الاصطناعي وتعلم الآلة'
                elif course.category == 'Mobile Development':
                    course.category_ar = 'تطوير الجوال'
                else:
                    course.category_ar = course.category
            if not course.what_youll_learn_ar:
                course.what_youll_learn_ar = "- أساسيات الموضوع\n- تقنيات متقدمة\n- تطبيقات عملية\n- مشروع نهائي"
        
        # Add sample Arabic article
        existing_article = Article.query.filter_by(title='مقدمة في البرمجة').first()
        if not existing_article:
            arabic_article = Article(
                title='Introduction to Programming',
                title_ar='مقدمة في البرمجة',
                content='This is a comprehensive introduction to programming concepts.',
                content_ar='هذا مقدمة شاملة لمفاهيم البرمجة. سنتعلم أساسيات البرمجة وكيفية كتابة الأكواد البرمجية.',
                excerpt='Learn programming basics',
                excerpt_ar='تعلم أساسيات البرمجة',
                author='Tech Trainer',
                category='Technology',
                category_ar='التقنية',
                tags='programming, coding, basics',
                tags_ar='برمجة, أكواد, أساسيات',
                status='published'
            )
            db.session.add(arabic_article)
        
        # Add sample Arabic insight
        existing_insight = Insight.query.filter_by(title_en='Future of Technology').first()
        if not existing_insight:
            arabic_insight = Insight(
                title_en='Future of Technology',
                title_ar='مستقبل التقنية',
                content_en='The future of technology holds amazing possibilities for innovation and growth.',
                content_ar='يحمل مستقبل التقنية إمكانيات مذهلة للابتكار والنمو. سنشهد تطورات هائلة في السنوات القادمة.',
                excerpt_en='Exploring technological advancements',
                excerpt_ar='استكشاف التطورات التقنية',
                author='Tech Expert',
                category='Technology',
                status='published'
            )
            db.session.add(arabic_insight)
        
        # Commit all changes
        db.session.commit()
        print("Arabic content added successfully!")
        print(f"Updated {len(courses)} courses with Arabic content")
        print("Added sample Arabic article and insight")

if __name__ == "__main__":
    add_arabic_content()