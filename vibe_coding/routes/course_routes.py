from flask import Blueprint, render_template, redirect, url_for, session, request
from database import db
from models import Course

course_bp = Blueprint('courses', __name__)

@course_bp.route('/courses')
def courses_list():
    # Get search query from URL parameters
    search_query = request.args.get('search', '').strip()
    
    # Start with all courses
    courses_query = Course.query
    
    # Apply search filter if provided
    if search_query:
        # Search in title, description, and category (both English and Arabic)
        search_filter = Course.title.contains(search_query) | \
                        Course.description.contains(search_query) | \
                        Course.category.contains(search_query) | \
                        Course.title_ar.contains(search_query) | \
                        Course.description_ar.contains(search_query) | \
                        Course.category_ar.contains(search_query)
        courses_query = courses_query.filter(search_filter)
    
    courses = courses_query.all()
    current_lang = session.get('language', 'en')
    
    # If user is logged in, add progress information to courses
    from flask_login import current_user
    if current_user.is_authenticated:
        from models import Enrollment
        user_enrollments = Enrollment.query.filter_by(user_id=current_user.id).all()
        
        # Create a mapping of course_id to enrollment progress
        enrollment_progress = {enrollment.course_id: enrollment for enrollment in user_enrollments}
        
        # Add progress attribute to each course if user is enrolled
        for course in courses:
            if course.id in enrollment_progress:
                course.progress = enrollment_progress[course.id].progress or 0
                course.hours_spent = enrollment_progress[course.id].hours_spent or 0
            else:
                course.progress = 0
                course.hours_spent = 0
    
    # Calculate filter counts with localization
    category_counts = {}
    rating_counts = {}
    level_counts = {}
    
    for course in courses:
        # Category counts - use localized category if available
        if hasattr(course, 'get_localized_category'):
            category = course.get_localized_category(current_lang) or 'Programming'
        else:
            category = course.category or 'Programming'
        category_counts[category] = category_counts.get(category, 0) + 1
        
        # Rating counts
        rating = float(getattr(course, 'rating', 4.0))
        if rating >= 4.5:
            rating_counts[4.5] = rating_counts.get(4.5, 0) + 1
        if rating >= 4.0:
            rating_counts[4.0] = rating_counts.get(4.0, 0) + 1
        if rating >= 3.5:
            rating_counts[3.5] = rating_counts.get(3.5, 0) + 1
        
        # Level counts (assuming you have a level field)
        level = getattr(course, 'level', 'Beginner')
        level_counts[level] = level_counts.get(level, 0) + 1
    
    # Check if this is an AJAX request
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        # Return the updated course content as HTML
        return render_template('courses.html',
                             courses=courses,
                             category_counts=category_counts,
                             rating_counts=rating_counts,
                             level_counts=level_counts,
                             current_lang=current_lang,
                             search_query=search_query)
    
    return render_template('courses.html',
                         courses=courses,
                         category_counts=category_counts,
                         rating_counts=rating_counts,
                         level_counts=level_counts,
                         current_lang=current_lang,
                         search_query=search_query)

@course_bp.route('/course/<int:id>')
def course_detail(id):
    course = Course.query.get_or_404(id)
    current_lang = session.get('language', 'en')
    
    # If user is logged in, add progress information to the course
    from flask_login import current_user
    if current_user.is_authenticated:
        from models import Enrollment
        enrollment = Enrollment.query.filter_by(user_id=current_user.id, course_id=id).first()
        if enrollment:
            course.progress = enrollment.progress or 0
            course.hours_spent = enrollment.hours_spent or 0
        else:
            course.progress = 0
            course.hours_spent = 0
    
    return render_template('course_detail.html', course=course, current_lang=current_lang)

@course_bp.route('/buy/<int:id>')
def buy_course(id):
    course = Course.query.get_or_404(id)
    current_lang = session.get('language', 'en')
    
    # If user is logged in, add progress information to the course
    from flask_login import current_user
    if current_user.is_authenticated:
        from models import Enrollment
        enrollment = Enrollment.query.filter_by(user_id=current_user.id, course_id=id).first()
        if enrollment:
            course.progress = enrollment.progress or 0
            course.hours_spent = enrollment.hours_spent or 0
        else:
            course.progress = 0
            course.hours_spent = 0
    
    return render_template('buy.html', course=course, current_lang=current_lang)