from flask import Blueprint, render_template, request, session, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash, generate_password_hash
from models import Course, Article, User
from database import db

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def home():
    # Get language from session or default to English
    from flask import session
    language = session.get('language', 'en')
    
    # Get the 3 most popular courses using SQLAlchemy
    popular_courses = Course.query.order_by(
        Course.students_count.desc(),
        Course.rating.desc()
    ).limit(3).all()
    
    # If user is logged in, add progress information to courses
    if current_user.is_authenticated:
        from models import Enrollment
        user_enrollments = Enrollment.query.filter_by(user_id=current_user.id).all()
        
        # Create a mapping of course_id to enrollment progress
        enrollment_progress = {enrollment.course_id: enrollment for enrollment in user_enrollments}
        
        # Add progress attribute to each course if user is enrolled
        for course in popular_courses:
            if course.id in enrollment_progress:
                course.progress = enrollment_progress[course.id].progress or 0
                course.hours_spent = enrollment_progress[course.id].hours_spent or 0
            else:
                course.progress = 0
                course.hours_spent = 0
    
    return render_template('home.html', featured_courses=popular_courses, language=language)

@main_bp.route('/subscribe')
def subscribe():
    return render_template('subscribe.html')

@main_bp.route('/about')
def about():
    # Get language from session or default to English
    from flask import session
    language = session.get('language', 'en')
    return render_template('about.html', language=language)

@main_bp.route('/faq')
def faq():
    # Get language from session or default to English
    from flask import session
    language = session.get('language', 'en')
    return render_template('faq.html', language=language)

@main_bp.route('/contact')
def contact():
    # Get language from session or default to English
    from flask import session
    language = session.get('language', 'en')
    return render_template('contact.html', language=language)

@main_bp.route('/reports')
def reports():
    # Get language from session or default to English
    from flask import session
    language = session.get('language', 'en')
    return render_template('reports.html', language=language)

@main_bp.route('/articles')
def articles():
    # Get language from session or default to English
    from flask import session
    language = session.get('language', 'en')
    
    # Get filter parameters
    category_filter = request.args.get('category', 'all')
    search_query = request.args.get('search', '')
    
    # Base query for published articles
    query = Article.query.filter_by(status='published')
    
    # Apply category filter
    if category_filter != 'all':
        query = query.filter(Article.category == category_filter)
    
    # Apply search filter
    if search_query:
        query = query.filter(
            (Article.title.contains(search_query)) |
            (Article.content.contains(search_query)) |
            (Article.excerpt.contains(search_query))
        )
    
    # Get all articles ordered by published date (newest first)
    all_articles = query.order_by(Article.published_at.desc()).all()
    
    # Get featured article
    featured_article = Article.query.filter_by(status='published', featured=True).first()
    
    # Get unique categories
    categories = db.session.query(Article.category).filter(Article.category.isnot(None)).distinct().all()
    categories = [cat[0] for cat in categories if cat[0]]
    
    return render_template('articles.html', 
                         articles=all_articles,
                         featured_article=featured_article,
                         categories=categories,
                         language=language)

@main_bp.route('/article/<int:id>')
def article_detail(id):
    # Get language from session or default to English
    from flask import session
    language = session.get('language', 'en')
    
    # Get article by ID
    article = Article.query.get_or_404(id)
    
    # Increment view count
    article.view_count += 1
    db.session.commit()
    
    # Get related articles (same category, excluding current article)
    related_articles = []
    if article.category:
        related_articles = Article.query.filter(
            Article.category == article.category,
            Article.id != id,
            Article.status == 'published'
        ).limit(3).all()
    
    return render_template('article_detail.html',
                         article=article,
                         related_articles=related_articles,
                         language=language)

@main_bp.route('/insights')
def insights():
    from flask import session
    from models import Insight
    language = session.get('language', 'en')
    
    # Get published insights
    insights = Insight.query.filter_by(status='published').order_by(Insight.published_at.desc()).all()
    
    return render_template('insights.html', insights=insights, language=language)

@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login route"""
    # If user is already logged in, redirect to home
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False
        
        # Check if user exists
        user = User.query.filter_by(email=email).first()
        
        # Validate user and password
        if user and check_password_hash(user.password_hash, password):
            login_user(user, remember=remember)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('main.home'))
        else:
            flash('Invalid email or password', 'error')
    
    # Get language from session or default to English
    language = session.get('language', 'en')
    return render_template('auth/login.html', language=language)

@main_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration route"""
    # If user is already logged in, redirect to home
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        # Check if user already exists
        user_exists = User.query.filter_by(email=email).first()
        if user_exists:
            flash('Email already registered', 'error')
            return redirect(url_for('main.register'))
        
        username_exists = User.query.filter_by(username=username).first()
        if username_exists:
            flash('Username already taken', 'error')
            return redirect(url_for('main.register'))
        
        # Create new user
        from werkzeug.security import generate_password_hash
        new_user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            is_admin=False
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('main.login'))
    
    # Get language from session or default to English
    language = session.get('language', 'en')
    return render_template('auth/register.html', language=language)

@main_bp.route('/logout')
@login_required
def logout():
    """User logout route"""
    logout_user()
    return redirect(url_for('main.home'))

@main_bp.route('/profile')
@login_required
def profile():
    """User profile page"""
    # Get language from session or default to English
    language = session.get('language', 'en')
    
    # Get user's enrolled courses with progress
    from models import Enrollment, Course
    enrollments = Enrollment.query.filter_by(user_id=current_user.id).all()
    enrolled_courses = []
    
    for enrollment in enrollments:
        if enrollment.course:
            # Add progress attribute to the course object
            enrollment.course.progress = enrollment.progress or 0
            enrollment.course.hours_spent = enrollment.hours_spent or 0
            enrolled_courses.append(enrollment.course)
    
    # Calculate completed courses
    completed_courses = [course for course in enrolled_courses if course.progress >= 100]
    
    # Calculate total learning hours
    total_hours = sum([course.hours_spent for course in enrolled_courses])
    
    # Calculate total spent (placeholder - would need actual payment tracking)
    total_spent = 0.0
    
    return render_template('profile.html',
                         user=current_user,
                         enrolled_courses=enrolled_courses,
                         completed_courses=completed_courses,
                         total_hours=total_hours,
                         total_spent=total_spent,
                         language=language)

@main_bp.route('/update_profile', methods=['POST'])
@login_required
def update_profile():
    """Update user profile"""
    try:
        # Get form data
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        email = request.form.get('email')
        bio = request.form.get('bio')
        
        # Update user
        current_user.first_name = first_name
        current_user.last_name = last_name
        current_user.email = email
        current_user.bio = bio
        
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Profile updated successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@main_bp.route('/change_password', methods=['POST'])
@login_required
def change_password():
    """Change user password"""
    try:
        # Get form data
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        # Validate current password
        if not check_password_hash(current_user.password_hash, current_password):
            return jsonify({'success': False, 'message': 'Current password is incorrect'})
        
        # Validate new passwords match
        if new_password != confirm_password:
            return jsonify({'success': False, 'message': 'New passwords do not match'})
        
        # Update password
        current_user.password_hash = generate_password_hash(new_password)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Password changed successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@main_bp.route('/set_language/<lang>')
def set_language(lang):
    """Set the language preference in session with enhanced error handling"""
    try:
        # Validate language
        if lang not in ['en', 'ar']:
            error_msg = f"Unsupported language: {lang}"
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify({
                    'success': False,
                    'message': error_msg,
                    'language': session.get('language', 'en')
                }), 400
            flash(error_msg, 'error')
            return redirect(request.referrer or url_for('main.home'))
        
        # Set language in session
        session['language'] = lang
        session.permanent = True  # Make the session permanent to remember language
        
        # Check if this is an AJAX request
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            # For AJAX requests, return success with additional data
            response_data = {
                'success': True,
                'language': lang,
                'message': f"Language changed to {lang.upper()} successfully"
            }
            
            # Add page-specific content if requested
            if request.args.get('include_content') == 'true':
                current_path = request.referrer or url_for('main.home')
                
                # Try to get translated content for the current page
                try:
                    if '/courses' in current_path:
                        # For courses page, include course data
                        from models import Course
                        courses = Course.query.all()
                        response_data['courses'] = [
                            {
                                'id': course.id,
                                'title': getattr(course, f'title_{lang}', course.title),
                                'description': getattr(course, f'description_{lang}', course.description),
                                'category': getattr(course, f'category_{lang}', course.category)
                            } for course in courses
                        ]
                    elif '/article/' in current_path:
                        # For article pages, include article data
                        article_id = current_path.split('/')[-1]
                        try:
                            article = Article.query.get(int(article_id))
                            if article:
                                response_data['article'] = {
                                    'id': article.id,
                                    'title': getattr(article, f'title_{lang}', article.title),
                                    'content': getattr(article, f'content_{lang}', article.content)
                                }
                        except (ValueError, AttributeError):
                            pass
                except Exception as e:
                    # Log error but don't fail the language change
                    print(f"Error getting translated content: {e}")
            
            return jsonify(response_data)
        
        # For non-AJAX requests, redirect as before
        flash(f"Language changed to {lang.upper()}", 'success')
        return redirect(request.referrer or url_for('main.home'))
    
    except Exception as e:
        # Handle any unexpected errors
        error_msg = f"Error changing language: {str(e)}"
        print(error_msg)  # Log the error
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({
                'success': False,
                'message': error_msg,
                'language': session.get('language', 'en')
            }), 500
        
        flash(error_msg, 'error')
        return redirect(request.referrer or url_for('main.home'))