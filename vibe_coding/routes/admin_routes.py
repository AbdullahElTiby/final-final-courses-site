from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import random
import os
import uuid
from database import init_database, db
from models import Report, User, Course, Enrollment, Webinar, Article, Instructor, Category, Payment, Insight, CourseCity, CourseDate, Chapter, Lesson, Review

admin_bp = Blueprint('admin', __name__, url_prefix='/admin', template_folder='../templates/admin')

# Configuration will be set by the main app
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'pdf', 'doc', 'docx', 'txt'}
ALLOWED_DOCUMENT_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def allowed_document_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_DOCUMENT_EXTENSIONS

def save_uploaded_file(file, folder='courses', current_app=None):
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        upload_folder = os.path.join(current_app.config['UPLOAD_FOLDER'], folder)
        os.makedirs(upload_folder, exist_ok=True)
        file_path = os.path.join(upload_folder, unique_filename)
        file.save(file_path)
        return f"/static/uploads/{folder}/{unique_filename}"
    return None

def save_uploaded_document(file, folder='syllabi', current_app=None):
    if file and allowed_document_file(file.filename):
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        upload_folder = os.path.join(current_app.config['UPLOAD_FOLDER'], folder)
        os.makedirs(upload_folder, exist_ok=True)
        file_path = os.path.join(upload_folder, unique_filename)
        file.save(file_path)
        return f"/static/uploads/{folder}/{unique_filename}"
    return None

def process_course_cities(form_data, course_id):
    """Process and save course cities from form data"""
    # Delete existing cities for this course
    existing_cities = CourseCity.query.filter_by(course_id=course_id).all()
    for city in existing_cities:
        db.session.delete(city)
    
    # Get form data for cities
    city_names = form_data.getlist('city_name[]')
    city_names_ar = form_data.getlist('city_name_ar[]')
    countries = form_data.getlist('country[]')
    countries_ar = form_data.getlist('country_ar[]')
    city_active_flags = form_data.getlist('city_active[]')
    
    # Create new city records
    for i in range(len(city_names)):
        if city_names[i]:  # Only create if city name is provided
            city = CourseCity(
                course_id=course_id,
                city_name=city_names[i],
                city_name_ar=city_names_ar[i] if i < len(city_names_ar) else '',
                country=countries[i] if i < len(countries) else '',
                country_ar=countries_ar[i] if i < len(countries_ar) else '',
                is_active=(str(i) in city_active_flags)  # Check if this index is in active flags
            )
            db.session.add(city)
    
    db.session.commit()

def process_course_dates(form_data, course_id):
    """Process and save course dates from form data"""
    # Delete existing dates for this course
    existing_dates = CourseDate.query.filter_by(course_id=course_id).all()
    for date in existing_dates:
        db.session.delete(date)
    
    # Get form data for dates
    start_dates = form_data.getlist('start_date[]')
    end_dates = form_data.getlist('end_date[]')
    timezones = form_data.getlist('timezone[]')
    locations = form_data.getlist('location[]')
    locations_ar = form_data.getlist('location_ar[]')
    max_participants = form_data.getlist('max_participants[]')
    meeting_links = form_data.getlist('meeting_link[]')
    date_statuses = form_data.getlist('date_status[]')
    is_online_flags = form_data.getlist('is_online[]')
    
    # Create new date records
    for i in range(len(start_dates)):
        if start_dates[i]:  # Only create if start date is provided
            start_date = datetime.strptime(start_dates[i], '%Y-%m-%dT%H:%M') if start_dates[i] else None
            end_date = datetime.strptime(end_dates[i], '%Y-%m-%dT%H:%M') if end_dates[i] and end_dates[i] else None
            
            course_date = CourseDate(
                course_id=course_id,
                start_date=start_date,
                end_date=end_date,
                timezone=timezones[i] if i < len(timezones) else '',
                location=locations[i] if i < len(locations) else '',
                location_ar=locations_ar[i] if i < len(locations_ar) else '',
                max_participants=int(max_participants[i]) if max_participants[i] and i < len(max_participants) else None,
                meeting_link=meeting_links[i] if i < len(meeting_links) else '',
                status=date_statuses[i] if i < len(date_statuses) else 'upcoming',
                is_online=(str(i) in is_online_flags)  # Check if this index is in online flags
            )
            db.session.add(course_date)
    
    db.session.commit()

def process_course_chapters_lessons(form_data, course_id):
    """Process and save course chapters and lessons from form data"""
    # Delete existing chapters and lessons for this course
    existing_chapters = Chapter.query.filter_by(course_id=course_id).all()
    for chapter in existing_chapters:
        db.session.delete(chapter)
    
    # Get form data for chapters
    chapter_titles = form_data.getlist('chapter_title[]')
    chapter_titles_ar = form_data.getlist('chapter_title_ar[]')
    chapter_descriptions = form_data.getlist('chapter_description[]')
    chapter_descriptions_ar = form_data.getlist('chapter_description_ar[]')
    
    # Create new chapter records
    for i in range(len(chapter_titles)):
        if chapter_titles[i]:  # Only create if chapter title is provided
            chapter = Chapter(
                course_id=course_id,
                title=chapter_titles[i],
                title_ar=chapter_titles_ar[i] if i < len(chapter_titles_ar) else '',
                description=chapter_descriptions[i] if i < len(chapter_descriptions) else '',
                description_ar=chapter_descriptions_ar[i] if i < len(chapter_descriptions_ar) else '',
                sort_order=i
            )
            db.session.add(chapter)
            db.session.flush()  # Get the chapter ID without committing
            
            # Process lessons for this chapter
            # Note: This is a simplified approach. In a real implementation,
            # you'd need to associate lessons with their parent chapters more carefully
            # This would require modifying the form structure to include chapter indices for lessons
    
    db.session.commit()

# Routes
@admin_bp.route('/')
def admin_index():
    if current_user.is_authenticated and current_user.is_admin:
        return redirect(url_for('admin.admin_dashboard'))
    return redirect(url_for('admin.admin_login'))

@admin_bp.route('/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        from models import User
        user = User.query.filter_by(username=username).first()
        
        if user and user.is_admin and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('admin.admin_dashboard'))
        else:
            flash('Invalid credentials or insufficient permissions', 'error')
    
    return render_template('login.html')

@admin_bp.route('/logout')
@login_required
def admin_logout():
    logout_user()
    return redirect(url_for('admin.admin_login'))

@admin_bp.route('/dashboard')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('Access denied', 'error')
        return redirect(url_for('admin.admin_login'))
    
    from models import Course, User, Instructor, Payment, Enrollment
    from database import db
    
    # Get dashboard stats
    total_courses = Course.query.count()
    total_users = User.query.count()
    total_instructors = Instructor.query.count()
    total_revenue = db.session.query(db.func.sum(Payment.amount)).filter_by(status='completed').scalar() or 0
    
    # Recent enrollments
    recent_enrollments = db.session.query(Enrollment).join(Course).order_by(Enrollment.enrolled_at.desc()).limit(5).all()
    
    # Top courses
    top_courses = db.session.query(
        Course.title, 
        db.func.count(Enrollment.id).label('enrollments')
    ).join(Enrollment).group_by(Course.id).order_by(db.desc('enrollments')).limit(5).all()
    
    # Chart data (placeholder for now - will be populated with real data)
    revenue_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
    revenue_data = [0, 0, 0, 0, 0, 0]  # Will be calculated from actual payments
    user_growth_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
    user_growth_data = [0, 0, 0, 0, 0, 0]  # Will be calculated from actual user registrations
    
    return render_template('dashboard.html', 
                         total_courses=total_courses,
                         total_users=total_users,
                         total_instructors=total_instructors,
                         total_revenue=total_revenue,
                         recent_enrollments=recent_enrollments,
                         top_courses=top_courses,
                         revenue_labels=revenue_labels,
                         revenue_data=revenue_data,
                         user_growth_labels=user_growth_labels,
                         user_growth_data=user_growth_data)

@admin_bp.route('/courses')
@login_required
def admin_courses():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    
    query = Course.query
    
    if search:
        query = query.filter(Course.title.contains(search))
    
    if status_filter:
        query = query.filter(Course.status == status_filter)
    
    courses = query.order_by(Course.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    # Calculate category counts for the filter sidebar
    category_counts = {}
    for category in db.session.query(Course.category).distinct().all():
        category_counts[category[0]] = Course.query.filter_by(category=category[0]).count()
    
    return render_template('admin/courses.html',
                         courses=courses,
                         search=search,
                         status_filter=status_filter,
                         category_counts=category_counts)

@admin_bp.route('/courses/new', methods=['GET', 'POST'])
@login_required
def admin_new_course():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        title_ar = request.form.get('title_ar')
        description_ar = request.form.get('description_ar')
        price = float(request.form.get('price'))
        category = request.form.get('category')
        category_ar = request.form.get('category_ar')
        instructor_id = request.form.get('instructor_id')
        status = request.form.get('status', 'draft')
        
        # Handle file upload
        image_url = None
        course_image = request.files.get('course_image')
        if course_image and course_image.filename != '':
            from flask import current_app
            image_url = save_uploaded_file(course_image, 'courses', current_app)
            if not image_url:
                flash('Invalid file format. Please upload a valid image file.', 'error')
                instructors = Instructor.query.all()
                categories = Category.query.filter_by(is_active=True).order_by(Category.sort_order.asc(), Category.name.asc()).all()
                return render_template('course_form.html', course=None, instructors=instructors, categories=categories)
        
        # Handle syllabus upload
        syllabus_url = None
        course_syllabus = request.files.get('syllabus')
        if course_syllabus and course_syllabus.filename != '':
            from flask import current_app
            syllabus_url = save_uploaded_document(course_syllabus, 'syllabi', current_app)
            if not syllabus_url:
                flash('Invalid syllabus format. Please upload a valid document file (PDF, DOC, DOCX, TXT).', 'error')
                instructors = Instructor.query.all()
                categories = Category.query.filter_by(is_active=True).order_by(Category.sort_order.asc(), Category.name.asc()).all()
                return render_template('course_form.html', course=None, instructors=instructors, categories=categories)
        
        course = Course(
            title=title,
            description=description,
            title_ar=title_ar,
            description_ar=description_ar,
            price=price,
            category=category,
            category_ar=category_ar,
            what_youll_learn=request.form.get('what_youll_learn'),
            what_youll_learn_ar=request.form.get('what_youll_learn_ar'),
            instructor_id=instructor_id if instructor_id else None,
            status=status,
            image_url=image_url,
            syllabus_url=syllabus_url,
            created_at=datetime.utcnow()
        )
        
        from database import db
        db.session.add(course)
        db.session.commit()
        
        # Process cities, dates, chapters, and lessons
        process_course_cities(request.form, course.id)
        process_course_dates(request.form, course.id)
        process_course_chapters_lessons(request.form, course.id)
        
        flash('Course created successfully!', 'success')
        return redirect(url_for('admin.admin_courses'))
    
    instructors = Instructor.query.all()
    categories = Category.query.filter_by(is_active=True).order_by(Category.sort_order.asc(), Category.name.asc()).all()
    return render_template('course_form.html', course=None, instructors=instructors, categories=categories)

@admin_bp.route('/courses/<int:course_id>/edit', methods=['GET', 'POST'])
@login_required
def admin_edit_course(course_id):
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    course = Course.query.get_or_404(course_id)
    
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        title_ar = request.form.get('title_ar')
        description_ar = request.form.get('description_ar')
        price = float(request.form.get('price'))
        category = request.form.get('category')
        category_ar = request.form.get('category_ar')
        instructor_id = request.form.get('instructor_id')
        status = request.form.get('status', 'draft')
        
        # Handle file upload
        image_url = course.image_url  # Keep existing image by default
        course_image = request.files.get('course_image')
        if course_image and course_image.filename != '':
            from flask import current_app
            uploaded_image_url = save_uploaded_file(course_image, 'courses', current_app)
            if uploaded_image_url:
                image_url = uploaded_image_url
        
        # Handle syllabus upload
        syllabus_url = course.syllabus_url  # Keep existing syllabus by default
        course_syllabus = request.files.get('syllabus')
        if course_syllabus and course_syllabus.filename != '':
            from flask import current_app
            uploaded_syllabus_url = save_uploaded_document(course_syllabus, 'syllabi', current_app)
            if uploaded_syllabus_url:
                syllabus_url = uploaded_syllabus_url
        
        # Update course
        course.title = title
        course.description = description
        course.title_ar = title_ar
        course.description_ar = description_ar
        course.price = price
        course.category = category
        course.category_ar = category_ar
        course.what_youll_learn = request.form.get('what_youll_learn')
        course.what_youll_learn_ar = request.form.get('what_youll_learn_ar')
        course.instructor_id = instructor_id if instructor_id else None
        course.status = status
        course.image_url = image_url
        course.syllabus_url = syllabus_url
        course.updated_at = datetime.utcnow()
        
        from database import db
        db.session.commit()
        
        # Process cities, dates, chapters, and lessons
        process_course_cities(request.form, course.id)
        process_course_dates(request.form, course.id)
        process_course_chapters_lessons(request.form, course.id)
        
        flash('Course updated successfully!', 'success')
        return redirect(url_for('admin.admin_courses'))
    
    instructors = Instructor.query.all()
    categories = Category.query.filter_by(is_active=True).order_by(Category.sort_order.asc(), Category.name.asc()).all()
    return render_template('course_form.html', course=course, instructors=instructors, categories=categories)

@admin_bp.route('/courses/<int:course_id>/delete', methods=['POST'])
@login_required
def admin_delete_course(course_id):
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    course = Course.query.get_or_404(course_id)
    
    # Check if course has enrollments
    from models import Enrollment
    enrollments_count = Enrollment.query.filter_by(course_id=course_id).count()
    
    if enrollments_count > 0:
        flash(f'Cannot delete course. {enrollments_count} student(s) are enrolled in this course.', 'error')
        return redirect(url_for('admin.admin_courses'))
    
    # Delete the course
    from database import db
    db.session.delete(course)
    db.session.commit()
    
    flash('Course deleted successfully!', 'success')
    return redirect(url_for('admin.admin_courses'))

@admin_bp.route('/reviews')
@login_required
def admin_reviews():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    rating_filter = request.args.get('rating', '')
    
    query = Review.query
    
    if search:
        query = query.filter(Review.comment.contains(search))
    
    if status_filter:
        if status_filter == 'approved':
            query = query.filter(Review.is_approved == True)
        elif status_filter == 'pending':
            query = query.filter(Review.is_approved == False)
    
    if rating_filter:
        query = query.filter(Review.rating == int(rating_filter))
    
    reviews = query.order_by(Review.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    # Calculate statistics
    total_reviews = Review.query.count()
    approved_reviews = Review.query.filter(Review.is_approved == True).count()
    pending_reviews = Review.query.filter(Review.is_approved == False).count()
    average_rating = 0.0
    if approved_reviews > 0:
        avg_result = db.session.query(db.func.avg(Review.rating)).filter(Review.is_approved == True).scalar()
        average_rating = float(avg_result) if avg_result else 0.0
    
    return render_template('reviews.html',
                         reviews=reviews,
                         search=search,
                         status_filter=status_filter,
                         rating_filter=rating_filter,
                         total_reviews=total_reviews,
                         approved_reviews=approved_reviews,
                         pending_reviews=pending_reviews,
                         average_rating=average_rating)

@admin_bp.route('/reviews/<int:review_id>/approve', methods=['POST'])
@login_required
def admin_approve_review(review_id):
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    review = Review.query.get_or_404(review_id)
    
    # Approve the review
    review.is_approved = True
    db.session.commit()
    
    # Update course rating
    if review.course:
        review.course.update_rating()
    
    flash('Review approved successfully!', 'success')
    return redirect(url_for('admin.admin_reviews'))

@admin_bp.route('/reviews/<int:review_id>/unapprove', methods=['POST'])
@login_required
def admin_unapprove_review(review_id):
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    review = Review.query.get_or_404(review_id)
    
    # Unapprove the review
    review.is_approved = False
    db.session.commit()
    
    # Update course rating
    if review.course:
        review.course.update_rating()
    
    flash('Review unapproved successfully!', 'success')
    return redirect(url_for('admin.admin_reviews'))

@admin_bp.route('/reviews/<int:review_id>/delete', methods=['POST'])
@login_required
def admin_delete_review(review_id):
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    review = Review.query.get_or_404(review_id)
    course_id = review.course_id  # Store before deletion
    
    # Delete the review
    db.session.delete(review)
    db.session.commit()
    
    # Update course rating
    course = Course.query.get(course_id)
    if course:
        course.update_rating()
    
    flash('Review deleted successfully!', 'success')
    return redirect(url_for('admin.admin_reviews'))

@admin_bp.route('/categories')
@login_required
def admin_categories():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = Category.query
    
    if search:
        query = query.filter(Category.name.contains(search) | Category.description.contains(search))
    
    categories = query.order_by(Category.sort_order.asc(), Category.name.asc()).paginate(
        page=page, per_page=9, error_out=False
    )
    
    return render_template('categories.html', categories=categories, search=search)

@admin_bp.route('/categories/new', methods=['GET', 'POST'])
@login_required
def admin_new_category():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        color = request.form.get('color', '#3B82F6')
        icon = request.form.get('icon', 'fas fa-folder')
        sort_order = int(request.form.get('sort_order', 0))
        is_active = 'is_active' in request.form
        
        # Validate required fields
        if not name:
            flash('Category name is required', 'error')
            return render_template('category_form.html', category=None)
        
        # Check if category name already exists
        existing_category = Category.query.filter_by(name=name).first()
        if existing_category:
            flash('Category with this name already exists', 'error')
            return render_template('category_form.html', category=None)
        
        # Create new category
        category = Category(
            name=name,
            description=description,
            color=color,
            icon=icon,
            sort_order=sort_order,
            is_active=is_active,
            created_at=datetime.utcnow()
        )
        
        db.session.add(category)
        db.session.commit()
        
        flash('Category created successfully!', 'success')
        return redirect(url_for('admin.admin_categories'))
    
    return render_template('category_form.html', category=None)

@admin_bp.route('/categories/<int:category_id>/edit', methods=['GET', 'POST'])
@login_required
def admin_edit_category(category_id):
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    category = Category.query.get_or_404(category_id)
    
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        color = request.form.get('color', '#3B82F6')
        icon = request.form.get('icon', 'fas fa-folder')
        sort_order = int(request.form.get('sort_order', 0))
        is_active = 'is_active' in request.form
        
        # Validate required fields
        if not name:
            flash('Category name is required', 'error')
            return render_template('category_form.html', category=category)
        
        # Check if category name already exists (excluding current category)
        existing_category = Category.query.filter(Category.name == name, Category.id != category_id).first()
        if existing_category:
            flash('Category with this name already exists', 'error')
            return render_template('category_form.html', category=category)
        
        # Update category
        category.name = name
        category.description = description
        category.color = color
        category.icon = icon
        category.sort_order = sort_order
        category.is_active = is_active
        category.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        flash('Category updated successfully!', 'success')
        return redirect(url_for('admin.admin_categories'))
    
    return render_template('category_form.html', category=category)

@admin_bp.route('/categories/<int:category_id>/delete', methods=['POST'])
@login_required
def admin_delete_category(category_id):
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    category = Category.query.get_or_404(category_id)
    
    # Check if category is being used by any courses
    from models import Course
    courses_using_category = Course.query.filter_by(category=category.name).count()
    
    if courses_using_category > 0:
        flash(f'Cannot delete category. It is being used by {courses_using_category} course(s).', 'error')
        return redirect(url_for('admin.admin_categories'))
    
    # Delete the category
    db.session.delete(category)
    db.session.commit()
    
    flash('Category deleted successfully!', 'success')
    return redirect(url_for('admin.admin_categories'))

@admin_bp.route('/articles')
@login_required
def admin_articles():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = Article.query
    if search:
        query = query.filter(Article.title.contains(search) | Article.content.contains(search))
    
    articles = query.order_by(Article.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('admin/articles.html', articles=articles, search=search)

@admin_bp.route('/articles/new', methods=['GET', 'POST'])
@login_required
def admin_new_article():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    if request.method == 'POST':
        # Get form data
        title = request.form.get('title')
        content = request.form.get('content')
        excerpt = request.form.get('excerpt')
        author = request.form.get('author')
        category = request.form.get('category')
        tags = request.form.get('tags')
        title_ar = request.form.get('title_ar')
        content_ar = request.form.get('content_ar')
        excerpt_ar = request.form.get('excerpt_ar')
        category_ar = request.form.get('category_ar')
        author_ar = request.form.get('author_ar')
        status = request.form.get('status', 'draft')
        featured = 'featured' in request.form
        reading_time = request.form.get('reading_time')
        image_url = request.form.get('image_url')
        
        # Validate required fields
        if not title or not content:
            flash('Title and content are required', 'error')
            return render_template('article_form.html', article=None)
        
        # Handle file upload
        article_image = request.files.get('article_image')
        if article_image and article_image.filename != '':
            from flask import current_app
            uploaded_image_url = save_uploaded_file(article_image, 'articles', current_app)
            if uploaded_image_url:
                image_url = uploaded_image_url
        
        # Create new article
        article = Article(
            title=title,
            content=content,
            excerpt=excerpt,
            author=author,
            category=category,
            tags=tags,
            title_ar=title_ar,
            content_ar=content_ar,
            excerpt_ar=excerpt_ar,
            category_ar=category_ar,
            author_ar=author_ar,
            status=status,
            featured=featured,
            image_url=image_url,
            reading_time=int(reading_time) if reading_time else None,
            created_at=datetime.utcnow()
        )
        
        db.session.add(article)
        db.session.commit()
        
        flash('Article created successfully!', 'success')
        return redirect(url_for('admin.admin_articles'))
    
    return render_template('article_form.html', article=None)

@admin_bp.route('/articles/<int:article_id>/edit', methods=['GET', 'POST'])
@login_required
def admin_edit_article(article_id):
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    article = Article.query.get_or_404(article_id)
    
    if request.method == 'POST':
        # Get form data
        title = request.form.get('title')
        content = request.form.get('content')
        excerpt = request.form.get('excerpt')
        author = request.form.get('author')
        category = request.form.get('category')
        tags = request.form.get('tags')
        title_ar = request.form.get('title_ar')
        content_ar = request.form.get('content_ar')
        excerpt_ar = request.form.get('excerpt_ar')
        category_ar = request.form.get('category_ar')
        author_ar = request.form.get('author_ar')
        status = request.form.get('status', 'draft')
        featured = 'featured' in request.form
        reading_time = request.form.get('reading_time')
        image_url = request.form.get('image_url')
        
        # Validate required fields
        if not title or not content:
            flash('Title and content are required', 'error')
            return render_template('article_form.html', article=article)
        
        # Handle file upload
        article_image = request.files.get('article_image')
        if article_image and article_image.filename != '':
            from flask import current_app
            uploaded_image_url = save_uploaded_file(article_image, 'articles', current_app)
            if uploaded_image_url:
                image_url = uploaded_image_url
        
        # Update article
        article.title = title
        article.content = content
        article.excerpt = excerpt
        article.author = author
        article.category = category
        article.tags = tags
        article.title_ar = title_ar
        article.content_ar = content_ar
        article.excerpt_ar = excerpt_ar
        article.category_ar = category_ar
        article.author_ar = author_ar
        article.status = status
        article.featured = featured
        article.reading_time = int(reading_time) if reading_time else None
        if image_url:
            article.image_url = image_url
        article.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        flash('Article updated successfully!', 'success')
        return redirect(url_for('admin.admin_articles'))
    
    return render_template('article_form.html', article=article)

@admin_bp.route('/articles/<int:article_id>/delete', methods=['POST'])
@login_required
def admin_delete_article(article_id):
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    article = Article.query.get_or_404(article_id)
    
    # Delete the article
    db.session.delete(article)
    db.session.commit()
    
    flash('Article deleted successfully!', 'success')
    return redirect(url_for('admin.admin_articles'))

@admin_bp.route('/insights')
@login_required
def admin_insights():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = Insight.query
    if search:
        query = query.filter(Insight.title_en.contains(search) | Insight.title_ar.contains(search) |
                              Insight.content_en.contains(search) | Insight.content_ar.contains(search))
    
    # Debug: Check total insights count
    total_insights = Insight.query.count()
    print(f"Debug: Total insights in database: {total_insights}")
    
    # Debug: Check query parameters
    print(f"Debug: Query parameters - page: {page}, search: '{search}'")
    
    insights = query.order_by(Insight.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    # Debug: Check paginated insights count
    print(f"Debug: Paginated insights count: {len(insights.items)}")
    
    # Debug: Check if insights.items has any data
    if insights.items:
        first_insight = insights.items[0]
        print(f"Debug: First insight ID: {first_insight.id}, Title: {first_insight.title_en}")
    else:
        print("Debug: No items in insights.items")
    
    return render_template('admin/insights.html', insights=insights, search=search)

@admin_bp.route('/insights/new', methods=['GET', 'POST'])
@login_required
def admin_new_insight():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    if request.method == 'POST':
        print("Debug: Processing POST request for new insight")
        
        # Get form data
        title_en = request.form.get('title_en')
        title_ar = request.form.get('title_ar')
        content_en = request.form.get('content_en')
        content_ar = request.form.get('content_ar')
        excerpt_en = request.form.get('excerpt_en')
        excerpt_ar = request.form.get('excerpt_ar')
        author = request.form.get('author')
        category = request.form.get('category')
        tags = request.form.get('tags')
        status = request.form.get('status', 'draft')
        featured = 'featured' in request.form
        reading_time = request.form.get('reading_time')
        
        print(f"Debug: Form data - title_en: {title_en}, title_ar: [ARABIC TEXT], author: {author}, category: {category}")
        
        # Validate required fields
        if not title_en or not title_ar or not content_en or not content_ar or not author or not category:
            print("Debug: Validation failed - missing required fields")
            flash('All required fields must be filled', 'error')
            return render_template('admin/insight_form.html', insight=None)
        
        # Handle file upload for insight image
        image_url = None
        insight_image = request.files.get('image')
        if insight_image and insight_image.filename != '':
            from flask import current_app
            uploaded_image_url = save_uploaded_file(insight_image, 'insights', current_app)
            if uploaded_image_url:
                image_url = uploaded_image_url
        
        # Create new insight
        insight = Insight(
            title_en=title_en,
            title_ar=title_ar,
            content_en=content_en,
            content_ar=content_ar,
            excerpt_en=excerpt_en,
            excerpt_ar=excerpt_ar,
            author=author,
            category=category,
            tags=tags,
            status=status,
            featured=featured,
            image_url=image_url,
            reading_time=int(reading_time) if reading_time else None,
            created_at=datetime.utcnow()
        )
        
        # Set published_at if status is published
        if status == 'published':
            insight.published_at = datetime.utcnow()
        
        db.session.add(insight)
        db.session.commit()
        
        # Debug: Check if insight was saved
        saved_insight = Insight.query.filter_by(title_en=title_en).first()
        if saved_insight:
            print(f"Debug: Insight saved with ID: {saved_insight.id}")
        else:
            print("Debug: Insight was not saved to database")
        
        flash('Insight created successfully!', 'success')
        return redirect(url_for('admin.admin_insights'))
    
    return render_template('admin/insight_form.html', insight=None)

@admin_bp.route('/insights/<int:insight_id>/edit', methods=['GET', 'POST'])
@login_required
def admin_edit_insight(insight_id):
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    insight = Insight.query.get_or_404(insight_id)
    
    if request.method == 'POST':
        # Get form data
        title_en = request.form.get('title_en')
        title_ar = request.form.get('title_ar')
        content_en = request.form.get('content_en')
        content_ar = request.form.get('content_ar')
        excerpt_en = request.form.get('excerpt_en')
        excerpt_ar = request.form.get('excerpt_ar')
        author = request.form.get('author')
        category = request.form.get('category')
        tags = request.form.get('tags')
        status = request.form.get('status', 'draft')
        featured = 'featured' in request.form
        reading_time = request.form.get('reading_time')
        
        # Validate required fields
        if not title_en or not title_ar or not content_en or not content_ar or not author or not category:
            flash('All required fields must be filled', 'error')
            return render_template('admin/insight_form.html', insight=insight)
        
        # Handle file upload for insight image
        image_url = insight.image_url  # Keep existing image by default
        insight_image = request.files.get('image')
        if insight_image and insight_image.filename != '':
            from flask import current_app
            uploaded_image_url = save_uploaded_file(insight_image, 'insights', current_app)
            if uploaded_image_url:
                image_url = uploaded_image_url
        
        # Update insight
        insight.title_en = title_en
        insight.title_ar = title_ar
        insight.content_en = content_en
        insight.content_ar = content_ar
        insight.excerpt_en = excerpt_en
        insight.excerpt_ar = excerpt_ar
        insight.author = author
        insight.category = category
        insight.tags = tags
        insight.status = status
        insight.featured = featured
        insight.image_url = image_url
        insight.reading_time = int(reading_time) if reading_time else None
        insight.updated_at = datetime.utcnow()
        
        # Set published_at if status changed to published
        if status == 'published' and insight.published_at is None:
            insight.published_at = datetime.utcnow()
        # Clear published_at if status changed to draft
        elif status == 'draft' and insight.published_at is not None:
            insight.published_at = None
        
        db.session.commit()
        
        flash('Insight updated successfully!', 'success')
        return redirect(url_for('admin.admin_insights'))
    
    return render_template('admin/insight_form.html', insight=insight)

@admin_bp.route('/insights/<int:insight_id>/delete', methods=['POST'])
@login_required
def admin_delete_insight(insight_id):
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    insight = Insight.query.get_or_404(insight_id)
    
    # Delete the insight
    db.session.delete(insight)
    db.session.commit()
    
    flash('Insight deleted successfully!', 'success')
    return redirect(url_for('admin.admin_insights'))

@admin_bp.route('/users')
@login_required
def admin_users():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    role_filter = request.args.get('role', '')
    
    query = User.query
    if search:
        query = query.filter(User.username.contains(search) | User.email.contains(search))
    
    if role_filter:
        query = query.filter(User.role == role_filter)
    
    users = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('users.html', users=users, search=search, role_filter=role_filter)

@admin_bp.route('/instructors')
@login_required
def admin_instructors():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = Instructor.query
    if search:
        query = query.filter(Instructor.name.contains(search) | Instructor.bio.contains(search))
    
    instructors = query.order_by(Instructor.name.asc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('instructors.html', instructors=instructors, search=search)

@admin_bp.route('/instructors/new', methods=['GET', 'POST'])
@login_required
def admin_new_instructor():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    if request.method == 'POST':
        # Get form data
        name = request.form.get('name')
        email = request.form.get('email')
        bio = request.form.get('bio')
        expertise = request.form.get('expertise')
        image_url = request.form.get('image_url')
        
        # Validate required fields
        if not name or not email:
            flash('Name and email are required', 'error')
            return render_template('instructor_form.html', instructor=None)
        
        # Check if email already exists
        existing_instructor = Instructor.query.filter_by(email=email).first()
        if existing_instructor:
            flash('Instructor with this email already exists', 'error')
            return render_template('instructor_form.html', instructor=None)
        
        # Handle file upload for instructor image
        instructor_image = request.files.get('instructor_image')
        if instructor_image and instructor_image.filename != '':
            from flask import current_app
            uploaded_image_url = save_uploaded_file(instructor_image, 'instructors', current_app)
            if uploaded_image_url:
                image_url = uploaded_image_url
        
        # Create new instructor
        instructor = Instructor(
            name=name,
            email=email,
            bio=bio,
            expertise=expertise,
            image_url=image_url,
            created_at=datetime.utcnow()
        )
        
        db.session.add(instructor)
        db.session.commit()
        
        flash('Instructor created successfully!', 'success')
        return redirect(url_for('admin.admin_instructors'))
    
    return render_template('instructor_form.html', instructor=None)

@admin_bp.route('/instructors/<int:instructor_id>/edit', methods=['GET', 'POST'])
@login_required
def admin_edit_instructor(instructor_id):
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    instructor = Instructor.query.get_or_404(instructor_id)
    
    if request.method == 'POST':
        # Get form data
        name = request.form.get('name')
        email = request.form.get('email')
        bio = request.form.get('bio')
        expertise = request.form.get('expertise')
        image_url = request.form.get('image_url')
        
        # Validate required fields
        if not name or not email:
            flash('Name and email are required', 'error')
            return render_template('instructor_form.html', instructor=instructor)
        
        # Check if email already exists (excluding current instructor)
        existing_instructor = Instructor.query.filter(Instructor.email == email, Instructor.id != instructor_id).first()
        if existing_instructor:
            flash('Instructor with this email already exists', 'error')
            return render_template('instructor_form.html', instructor=instructor)
        
        # Handle file upload for instructor image
        instructor_image = request.files.get('instructor_image')
        if instructor_image and instructor_image.filename != '':
            from flask import current_app
            uploaded_image_url = save_uploaded_file(instructor_image, 'instructors', current_app)
            if uploaded_image_url:
                image_url = uploaded_image_url
        
        # Update instructor
        instructor.name = name
        instructor.email = email
        instructor.bio = bio
        instructor.expertise = expertise
        if image_url:
            instructor.image_url = image_url
        
        db.session.commit()
        
        flash('Instructor updated successfully!', 'success')
        return redirect(url_for('admin.admin_instructors'))
    
    return render_template('instructor_form.html', instructor=instructor)

@admin_bp.route('/instructors/<int:instructor_id>/delete', methods=['POST'])
@login_required
def admin_delete_instructor(instructor_id):
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    instructor = Instructor.query.get_or_404(instructor_id)
    
    # Check if instructor is associated with any courses
    courses_count = Course.query.filter_by(instructor_id=instructor_id).count()
    
    if courses_count > 0:
        flash(f'Cannot delete instructor. {courses_count} course(s) are associated with this instructor.', 'error')
        return redirect(url_for('admin.admin_instructors'))
    
    # Delete the instructor
    db.session.delete(instructor)
    db.session.commit()
    
    flash('Instructor deleted successfully!', 'success')
    return redirect(url_for('admin.admin_instructors'))

@admin_bp.route('/payments')
@login_required
def admin_payments():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    
    query = Payment.query
    if search:
        query = query.filter(Payment.transaction_id.contains(search))
    
    if status_filter:
        query = query.filter(Payment.status == status_filter)
    
    payments = query.order_by(Payment.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('payments.html', payments=payments, search=search, status_filter=status_filter)

@admin_bp.route('/analytics')
@login_required
def admin_analytics():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    # Get basic analytics data
    total_users = User.query.count()
    total_courses = Course.query.count()
    total_instructors = Instructor.query.count()
    total_enrollments = Enrollment.query.count()
    total_revenue = db.session.query(db.func.sum(Payment.amount)).filter(Payment.status == 'completed').scalar() or 0
    
    # Get recent activity
    recent_enrollments = Enrollment.query.order_by(Enrollment.enrolled_at.desc()).limit(5).all()
    recent_payments = Payment.query.order_by(Payment.created_at.desc()).limit(5).all()
    
    return render_template('analytics.html',
                         total_users=total_users,
                         total_courses=total_courses,
                         total_instructors=total_instructors,
                         total_enrollments=total_enrollments,
                         total_revenue=total_revenue,
                         recent_enrollments=recent_enrollments,
                         recent_payments=recent_payments)

@admin_bp.route('/reports')
@login_required
def admin_reports():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    
    query = Report.query
    if search:
        query = query.filter(Report.title.contains(search) | Report.description.contains(search))
    
    if status_filter:
        query = query.filter(Report.status == status_filter)
    
    reports = query.order_by(Report.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('admin/reports.html', reports=reports, search=search, status_filter=status_filter)

@admin_bp.route('/reports/new', methods=['GET', 'POST'])
@login_required
def admin_new_report():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    if request.method == 'POST':
        # Get form data
        title = request.form.get('title')
        description = request.form.get('description')
        content = request.form.get('content')
        title_ar = request.form.get('title_ar')
        description_ar = request.form.get('description_ar')
        content_ar = request.form.get('content_ar')
        author = request.form.get('author')
        author_ar = request.form.get('author_ar')
        category = request.form.get('category')
        category_ar = request.form.get('category_ar')
        tags = request.form.get('tags')
        tags_ar = request.form.get('tags_ar')
        status = request.form.get('status', 'draft')
        featured = 'featured' in request.form
        reading_time = request.form.get('reading_time')
        
        # Validate required fields
        if not title or not description:
            flash('Title and description are required', 'error')
            return render_template('report_form.html', report=None)
        
        # Handle file upload for report image
        image_url = None
        report_image = request.files.get('image')
        if report_image and report_image.filename != '':
            from flask import current_app
            uploaded_image_url = save_uploaded_file(report_image, 'reports', current_app)
            if uploaded_image_url:
                image_url = uploaded_image_url
        
        # Handle file upload for report document
        file_url = None
        file_size = None
        file_type = None
        report_file = request.files.get('report_file')
        if report_file and report_file.filename != '':
            from flask import current_app
            uploaded_file_url = save_uploaded_document(report_file, 'reports', current_app)
            if uploaded_file_url:
                file_url = uploaded_file_url
                # Get file size and type
                file_type = report_file.filename.rsplit('.', 1)[1].lower() if '.' in report_file.filename else None
                file_size = f"{report_file.content_length / 1024:.1f} KB" if report_file.content_length else None
        
        # Create new report
        report = Report(
            title=title,
            description=description,
            content=content,
            title_ar=title_ar,
            description_ar=description_ar,
            content_ar=content_ar,
            author=author,
            author_ar=author_ar,
            category=category,
            category_ar=category_ar,
            tags=tags,
            tags_ar=tags_ar,
            status=status,
            featured=featured,
            image_url=image_url,
            file_url=file_url,
            file_size=file_size,
            file_type=file_type,
            reading_time=int(reading_time) if reading_time else None,
            created_at=datetime.utcnow()
        )
        
        # Set published_at if status is published
        if status == 'published':
            report.published_at = datetime.utcnow()
        
        db.session.add(report)
        db.session.commit()
        
        flash('Report created successfully!', 'success')
        return redirect(url_for('admin.admin_reports'))
    
    return render_template('admin/report_form.html', report=None)

@admin_bp.route('/reports/<int:report_id>/edit', methods=['GET', 'POST'])
@login_required
def admin_edit_report(report_id):
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    report = Report.query.get_or_404(report_id)
    
    if request.method == 'POST':
        # Get form data
        title = request.form.get('title')
        description = request.form.get('description')
        content = request.form.get('content')
        title_ar = request.form.get('title_ar')
        description_ar = request.form.get('description_ar')
        content_ar = request.form.get('content_ar')
        author = request.form.get('author')
        author_ar = request.form.get('author_ar')
        category = request.form.get('category')
        category_ar = request.form.get('category_ar')
        tags = request.form.get('tags')
        tags_ar = request.form.get('tags_ar')
        status = request.form.get('status', 'draft')
        featured = 'featured' in request.form
        reading_time = request.form.get('reading_time')
        
        # Validate required fields
        if not title or not description:
            flash('Title and description are required', 'error')
            return render_template('report_form.html', report=report)
        
        # Handle file upload for report image
        image_url = report.image_url  # Keep existing image by default
        report_image = request.files.get('image')
        if report_image and report_image.filename != '':
            from flask import current_app
            uploaded_image_url = save_uploaded_file(report_image, 'reports', current_app)
            if uploaded_image_url:
                image_url = uploaded_image_url
        
        # Handle file upload for report document
        file_url = report.file_url  # Keep existing file by default
        file_size = report.file_size
        file_type = report.file_type
        report_file = request.files.get('report_file')
        if report_file and report_file.filename != '':
            from flask import current_app
            uploaded_file_url = save_uploaded_document(report_file, 'reports', current_app)
            if uploaded_file_url:
                file_url = uploaded_file_url
                # Get file size and type
                file_type = report_file.filename.rsplit('.', 1)[1].lower() if '.' in report_file.filename else None
                file_size = f"{report_file.content_length / 1024:.1f} KB" if report_file.content_length else None
        
        # Update report
        report.title = title
        report.description = description
        report.content = content
        report.title_ar = title_ar
        report.description_ar = description_ar
        report.content_ar = content_ar
        report.author = author
        report.author_ar = author_ar
        report.category = category
        report.category_ar = category_ar
        report.tags = tags
        report.tags_ar = tags_ar
        report.status = status
        report.featured = featured
        report.image_url = image_url
        report.file_url = file_url
        report.file_size = file_size
        report.file_type = file_type
        report.reading_time = int(reading_time) if reading_time else None
        report.updated_at = datetime.utcnow()
        
        # Set published_at if status changed to published
        if status == 'published' and report.published_at is None:
            report.published_at = datetime.utcnow()
        # Clear published_at if status changed to draft
        elif status == 'draft' and report.published_at is not None:
            report.published_at = None
        
        db.session.commit()
        
        flash('Report updated successfully!', 'success')
        return redirect(url_for('admin.admin_reports'))
    
    return render_template('admin/report_form.html', report=report)

@admin_bp.route('/reports/<int:report_id>/delete', methods=['POST'])
@login_required
def admin_delete_report(report_id):
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    report = Report.query.get_or_404(report_id)
    
    # Delete the report
    db.session.delete(report)
    db.session.commit()
    
    flash('Report deleted successfully!', 'success')
    return redirect(url_for('admin.admin_reports'))

# Webinars CRUD Routes
@admin_bp.route('/webinars')
@login_required
def admin_webinars():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    category_filter = request.args.get('category', '')
    
    query = Webinar.query
    
    if search:
        query = query.filter(Webinar.title.contains(search) |
                           Webinar.description.contains(search) |
                           Webinar.instructor_name.contains(search))
    
    if status_filter:
        query = query.filter(Webinar.status == status_filter)
    
    if category_filter:
        query = query.filter(Webinar.category.contains(category_filter))
    
    webinars = query.order_by(Webinar.scheduled_date.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('webinars.html',
                         webinars=webinars,
                         search=search,
                         status_filter=status_filter)

@admin_bp.route('/webinars/new', methods=['GET', 'POST'])
@login_required
def admin_new_webinar():
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    if request.method == 'POST':
        # Get form data
        title = request.form.get('title')
        description = request.form.get('description')
        title_ar = request.form.get('title_ar')
        description_ar = request.form.get('description_ar')
        instructor_name = request.form.get('instructor_name')
        instructor_email = request.form.get('instructor_email')
        duration = request.form.get('duration')
        scheduled_date_str = request.form.get('scheduled_date')
        status = request.form.get('status', 'upcoming')
        max_participants = request.form.get('max_participants')
        category = request.form.get('category')
        level = request.form.get('level', 'all')
        tags = request.form.get('tags')
        registration_link = request.form.get('registration_link')
        image_url = request.form.get('image_url')
        
        # Validate required fields
        if not title or not description or not instructor_name or not duration or not scheduled_date_str:
            flash('Title, description, instructor name, duration, and scheduled date are required', 'error')
            return render_template('webinar_form.html', webinar=None)
        
        # Parse scheduled date
        try:
            scheduled_date = datetime.strptime(scheduled_date_str, '%Y-%m-%dT%H:%M')
        except ValueError:
            flash('Invalid date format for scheduled date', 'error')
            return render_template('webinar_form.html', webinar=None)
        
        # Handle file upload for webinar image
        webinar_image = request.files.get('webinar_image')
        if webinar_image and webinar_image.filename != '':
            from flask import current_app
            uploaded_image_url = save_uploaded_file(webinar_image, 'webinars', current_app)
            if uploaded_image_url:
                image_url = uploaded_image_url
        
        # Create new webinar
        webinar = Webinar(
            title=title,
            description=description,
            title_ar=title_ar,
            description_ar=description_ar,
            instructor_name=instructor_name,
            instructor_email=instructor_email,
            duration=duration,
            scheduled_date=scheduled_date,
            status=status,
            max_participants=int(max_participants) if max_participants else None,
            category=category,
            level=level,
            tags=tags,
            registration_link=registration_link,
            image_url=image_url,
            created_at=datetime.utcnow()
        )
        
        db.session.add(webinar)
        db.session.commit()
        
        flash('Webinar created successfully!', 'success')
        return redirect(url_for('admin.admin_webinars'))
    
    return render_template('webinar_form.html', webinar=None)

@admin_bp.route('/webinars/<int:webinar_id>/edit', methods=['GET', 'POST'])
@login_required
def admin_edit_webinar(webinar_id):
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    webinar = Webinar.query.get_or_404(webinar_id)
    
    if request.method == 'POST':
        # Get form data
        title = request.form.get('title')
        description = request.form.get('description')
        title_ar = request.form.get('title_ar')
        description_ar = request.form.get('description_ar')
        instructor_name = request.form.get('instructor_name')
        instructor_email = request.form.get('instructor_email')
        duration = request.form.get('duration')
        scheduled_date_str = request.form.get('scheduled_date')
        status = request.form.get('status', 'upcoming')
        max_participants = request.form.get('max_participants')
        current_participants = request.form.get('current_participants')
        category = request.form.get('category')
        level = request.form.get('level', 'all')
        tags = request.form.get('tags')
        registration_link = request.form.get('registration_link')
        image_url = request.form.get('image_url')
        
        # Validate required fields
        if not title or not description or not instructor_name or not duration or not scheduled_date_str:
            flash('Title, description, instructor name, duration, and scheduled date are required', 'error')
            return render_template('webinar_form.html', webinar=webinar)
        
        # Parse scheduled date
        try:
            scheduled_date = datetime.strptime(scheduled_date_str, '%Y-%m-%dT%H:%M')
        except ValueError:
            flash('Invalid date format for scheduled date', 'error')
            return render_template('webinar_form.html', webinar=webinar)
        
        # Handle file upload for webinar image
        webinar_image = request.files.get('webinar_image')
        if webinar_image and webinar_image.filename != '':
            from flask import current_app
            uploaded_image_url = save_uploaded_file(webinar_image, 'webinars', current_app)
            if uploaded_image_url:
                image_url = uploaded_image_url
        
        # Update webinar
        webinar.title = title
        webinar.description = description
        webinar.title_ar = title_ar
        webinar.description_ar = description_ar
        webinar.instructor_name = instructor_name
        webinar.instructor_email = instructor_email
        webinar.duration = duration
        webinar.scheduled_date = scheduled_date
        webinar.status = status
        webinar.max_participants = int(max_participants) if max_participants else None
        webinar.current_participants = int(current_participants) if current_participants else 0
        webinar.category = category
        webinar.level = level
        webinar.tags = tags
        webinar.registration_link = registration_link
        if image_url:
            webinar.image_url = image_url
        webinar.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        flash('Webinar updated successfully!', 'success')
        return redirect(url_for('admin.admin_webinars'))
    
    return render_template('webinar_form.html', webinar=webinar)

@admin_bp.route('/webinars/<int:webinar_id>/delete', methods=['POST'])
@login_required
def admin_delete_webinar(webinar_id):
    if not current_user.is_admin:
        return redirect(url_for('admin.admin_login'))
    
    webinar = Webinar.query.get_or_404(webinar_id)
    
    # Delete the webinar
    db.session.delete(webinar)
    db.session.commit()
    
    flash('Webinar deleted successfully!', 'success')
    return redirect(url_for('admin.admin_webinars'))