#!/usr/bin/env python3
"""
Test script to verify that course data (chapters, lessons, cities, and dates) are being saved correctly.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'vibe_coding'))

from app import create_app
from database import db
from models import Course, CourseCity, CourseDate, Chapter, Lesson

def test_course_data():
    """Test that course data is being saved correctly"""
    app = create_app()
    
    with app.app_context():
        print("Testing course data saving functionality...")
        
        # Check if we have any courses in the database
        courses = Course.query.all()
        print(f"Found {len(courses)} courses in the database")
        
        if courses:
            # Check the most recent course
            course = courses[-1]  # Get the last course
            print(f"\nChecking course: {course.title} (ID: {course.id})")
            
            # Check cities
            cities = CourseCity.query.filter_by(course_id=course.id).all()
            print(f"Found {len(cities)} cities for this course")
            for city in cities:
                print(f"  - City: {city.city_name}, Country: {city.country}, Active: {city.is_active}")
            
            # Check dates
            dates = CourseDate.query.filter_by(course_id=course.id).all()
            print(f"Found {len(dates)} dates for this course")
            for date in dates:
                print(f"  - Date: {date.start_date}, Location: {date.location}, Status: {date.status}")
            
            # Check chapters
            chapters = Chapter.query.filter_by(course_id=course.id).all()
            print(f"Found {len(chapters)} chapters for this course")
            for chapter in chapters:
                print(f"  - Chapter: {chapter.title} (Order: {chapter.sort_order})")
                # Check lessons for this chapter
                lessons = Lesson.query.filter_by(chapter_id=chapter.id).all()
                print(f"    Found {len(lessons)} lessons for this chapter")
                for lesson in lessons:
                    print(f"      - Lesson: {lesson.title}")
        else:
            print("No courses found in the database. Please create a course first.")
        
        print("\nTest completed.")

if __name__ == "__main__":
    test_course_data()