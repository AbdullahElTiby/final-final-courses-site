from flask import Flask, render_template, redirect, url_for, request, flash, jsonify, session
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import random
import os
import uuid
from database import init_database
from models import Report, User, Course, Enrollment, Webinar, Article, Instructor, Category, Payment, Insight, CourseCity, CourseDate, Chapter, Lesson, Review

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max file size
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'pdf', 'doc', 'docx', 'txt'}
ALLOWED_DOCUMENT_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt'}

# Initialize the shared database
db = init_database(app)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def allowed_document_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_DOCUMENT_EXTENSIONS

def save_uploaded_file(file, folder='courses'):
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        upload_folder = os.path.join(app.config['UPLOAD_FOLDER'], folder)
        os.makedirs(upload_folder, exist_ok=True)
        file_path = os.path.join(upload_folder, unique_filename)
        file.save(file_path)
        return f"/static/uploads/{folder}/{unique_filename}"
    return None

def save_uploaded_document(file, folder='syllabi'):
    if file and allowed_document_file(file.filename):
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        upload_folder = os.path.join(app.config['UPLOAD_FOLDER'], folder)
        os.makedirs(upload_folder, exist_ok=True)
        file_path = os.path.join(upload_folder, unique_filename)
        file.save(file_path)
        return f"/static/uploads/{folder}/{unique_filename}"
    return None

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'admin_login'

# Models are imported from models.py

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# Routes
@app.route('/admin')
def admin_index():
    if current_user.is_authenticated and current_user.is_admin:
        return redirect(url_for('admin_dashboard'))
    return redirect(url_for('admin_login'))

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.is_admin and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid credentials or insufficient permissions', 'error')
    
    return render_template('admin/login.html')

@app.route('/admin/logout')
@login_required
def admin_logout():
    logout_user()
    return redirect(url_for('admin_login'))

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('Access denied', 'error')
        return redirect(url_for('admin_login'))
    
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
    
    return render_template('admin/dashboard.html', 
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

@app.route('/admin/courses')
@login_required
def admin_courses():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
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
    
    # Calculate level counts for the filter sidebar
    level_counts = {}
    for level in ['Beginner', 'Intermediate', 'Advanced']:
        level_counts[level] = Course.query.filter_by(level=level).count()
    
    return render_template('admin/courses.html',
                         courses=courses,
                         search=search,
                         status_filter=status_filter,
                         category_counts=category_counts,
                         level_counts=level_counts)

@app.route('/admin/courses/new', methods=['GET', 'POST'])
@login_required
def admin_new_course():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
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
            image_url = save_uploaded_file(course_image, 'courses')
            if not image_url:
                flash('Invalid file format. Please upload a valid image file.', 'error')
                instructors = Instructor.query.all()
                categories = Category.query.filter_by(is_active=True).order_by(Category.sort_order.asc(), Category.name.asc()).all()
                return render_template('admin/course_form.html', course=None, instructors=instructors, categories=categories)
        
        # Handle syllabus upload
        syllabus_url = None
        course_syllabus = request.files.get('course_syllabus')
        if course_syllabus and course_syllabus.filename != '':
            syllabus_url = save_uploaded_document(course_syllabus, 'syllabi')
            if not syllabus_url:
                flash('Invalid syllabus format. Please upload a valid document file (PDF, DOC, DOCX, TXT).', 'error')
                instructors = Instructor.query.all()
                categories = Category.query.filter_by(is_active=True).order_by(Category.sort_order.asc(), Category.name.asc()).all()
                return render_template('admin/course_form.html', course=None, instructors=instructors, categories=categories)
        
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
        
        db.session.add(course)
        db.session.commit()
        
        # Handle cities
        city_names = request.form.getlist('city_name[]')
        city_names_ar = request.form.getlist('city_name_ar[]')
        countries = request.form.getlist('country[]')
        countries_ar = request.form.getlist('country_ar[]')
        city_active_flags = request.form.getlist('city_active[]')
        
        for i, city_name in enumerate(city_names):
            if city_name.strip():  # Only add if city name is provided
                city = CourseCity(
                    course_id=course.id,
                    city_name=city_name,
                    city_name_ar=city_names_ar[i] if i < len(city_names_ar) else '',
                    country=countries[i] if i < len(countries) else '',
                    country_ar=countries_ar[i] if i < len(countries_ar) else '',
                    is_active=(str(i) in city_active_flags)
                )
                db.session.add(city)
        
        # Handle dates
            start_dates = request.form.getlist('start_date[]')
            end_dates = request.form.getlist('end_date[]')
            timezones = request.form.getlist('timezone[]')
            locations = request.form.getlist('location[]')
            locations_ar = request.form.getlist('location_ar[]')
            max_participants = request.form.getlist('max_participants[]')
            meeting_links = request.form.getlist('meeting_link[]')
            date_statuses = request.form.getlist('date_status[]')
            is_online_flags = request.form.getlist('is_online[]')
            
            for i, start_date in enumerate(start_dates):
                if start_date.strip():  # Only add if start date is provided
                    start_dt = datetime.strptime(start_date, '%Y-%m-%dT%H:%M') if start_date else None
                    end_dt = datetime.strptime(end_dates[i], '%Y-%m-%dT%H:%M') if i < len(end_dates) and end_dates[i] else None
                
                date = CourseDate(
                    course_id=course.id,
                    start_date=start_dt,
                    end_date=end_dt,
                    timezone=timezones[i] if i < len(timezones) else '',
                    location=locations[i] if i < len(locations) else '',
                    location_ar=locations_ar[i] if i < len(locations_ar) else '',
                    max_participants=int(max_participants[i]) if i < len(max_participants) and max_participants[i] else None,
                    meeting_link=meeting_links[i] if i < len(meeting_links) else '',
                    status=date_statuses[i] if i < len(date_statuses) else 'upcoming',
                    is_online=(str(i) in is_online_flags)
                )
                db.session.add(date)
            
            # Handle chapters and lessons
            chapter_titles = request.form.getlist('chapter_title[]')
            chapter_titles_ar = request.form.getlist('chapter_title_ar[]')
            chapter_descriptions = request.form.getlist('chapter_description[]')
            chapter_descriptions_ar = request.form.getlist('chapter_description_ar[]')
            lesson_titles = request.form.getlist('lesson_title[]')
            lesson_titles_ar = request.form.getlist('lesson_title_ar[]')
            
            # Group lessons by chapter
            chapter_lessons = {}
            lesson_index = 0
            
            for i, chapter_title in enumerate(chapter_titles):
                if chapter_title.strip():  # Only add if chapter title is provided
                    chapter = Chapter(
                        course_id=course.id,
                        title=chapter_title,
                        title_ar=chapter_titles_ar[i] if i < len(chapter_titles_ar) else '',
                        description=chapter_descriptions[i] if i < len(chapter_descriptions) else '',
                        description_ar=chapter_descriptions_ar[i] if i < len(chapter_descriptions_ar) else '',
                        sort_order=i
                    )
                    db.session.add(chapter)
                    db.session.flush()  # Get the chapter ID
                    
                    # Add lessons for this chapter
                    chapter_lessons[chapter.id] = []
                    
                    # Find lessons that belong to this chapter
                    # This is a simplified approach - in a real implementation, you'd want better tracking
                    # For now, we'll distribute lessons evenly across chapters
                    lessons_per_chapter = max(1, len(lesson_titles) // len(chapter_titles)) if lesson_titles else 1
                    
                    for j in range(lessons_per_chapter):
                        if lesson_index < len(lesson_titles) and lesson_titles[lesson_index].strip():
                            lesson = Lesson(
                                chapter_id=chapter.id,
                                title=lesson_titles[lesson_index],
                                title_ar=lesson_titles_ar[lesson_index] if lesson_index < len(lesson_titles_ar) else '',
                                sort_order=j
                            )
                            db.session.add(lesson)
                            chapter_lessons[chapter.id].append(lesson)
                        lesson_index += 1
        
        db.session.commit()
        
        flash('Course created successfully', 'success')
        return redirect(url_for('admin_courses'))
    
    instructors = Instructor.query.all()
    categories = Category.query.filter_by(is_active=True).order_by(Category.sort_order.asc(), Category.name.asc()).all()
    return render_template('admin/course_form.html', course=None, instructors=instructors, categories=categories)

@app.route('/admin/courses/<int:course_id>/edit', methods=['GET', 'POST'])
@login_required
def admin_edit_course(course_id):
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    course = Course.query.get_or_404(course_id)
    print(f"DEBUG: Loaded course {course_id}: {course.title}")
    
    if request.method == 'POST':
        # Debug: Print form data
        print(f"DEBUG: Form data received:")
        print(f"  title: {request.form.get('title')}")
        print(f"  description: {request.form.get('description')}")
        print(f"  title_ar: {request.form.get('title_ar')}")
        print(f"  description_ar: {request.form.get('description_ar')}")
        print(f"  price: {request.form.get('price')}")
        print(f"  category: {request.form.get('category')}")
        print(f"  category_ar: {request.form.get('category_ar')}")
        print(f"  instructor_id: {request.form.get('instructor_id')}")
        print(f"  status: {request.form.get('status')}")
        
        try:
            course.title = request.form.get('title')
            course.description = request.form.get('description')
            course.title_ar = request.form.get('title_ar')
            course.description_ar = request.form.get('description_ar')
            course.price = float(request.form.get('price'))
            course.category = request.form.get('category')
            course.category_ar = request.form.get('category_ar')
            course.what_youll_learn = request.form.get('what_youll_learn')
            course.what_youll_learn_ar = request.form.get('what_youll_learn_ar')
            course.instructor_id = request.form.get('instructor_id') if request.form.get('instructor_id') else None
            course.status = request.form.get('status')
            
            # Handle file upload
            course_image = request.files.get('course_image')
            if course_image and course_image.filename != '':
                uploaded_image_url = save_uploaded_file(course_image, 'courses')
                if uploaded_image_url:
                    course.image_url = uploaded_image_url
                else:
                    flash('Invalid file format. Please upload a valid image file.', 'error')
                    instructors = Instructor.query.all()
                    categories = Category.query.filter_by(is_active=True).order_by(Category.sort_order.asc(), Category.name.asc()).all()
                    return render_template('admin/course_form.html', course=course, instructors=instructors, categories=categories)
            
            # Handle syllabus upload
            course_syllabus = request.files.get('course_syllabus')
            if course_syllabus and course_syllabus.filename != '':
                uploaded_syllabus_url = save_uploaded_document(course_syllabus, 'syllabi')
                if uploaded_syllabus_url:
                    course.syllabus_url = uploaded_syllabus_url
                else:
                    flash('Invalid syllabus format. Please upload a valid document file (PDF, DOC, DOCX, TXT).', 'error')
                    instructors = Instructor.query.all()
                    categories = Category.query.filter_by(is_active=True).order_by(Category.sort_order.asc(), Category.name.asc()).all()
                    return render_template('admin/course_form.html', course=course, instructors=instructors, categories=categories)
            
            course.updated_at = datetime.utcnow()
            
            # Remove existing cities and dates to replace with new ones
            CourseCity.query.filter_by(course_id=course.id).delete()
            CourseDate.query.filter_by(course_id=course.id).delete()
            
            # Handle cities
            city_names = request.form.getlist('city_name[]')
            city_names_ar = request.form.getlist('city_name_ar[]')
            countries = request.form.getlist('country[]')
            countries_ar = request.form.getlist('country_ar[]')
            city_active_flags = request.form.getlist('city_active[]')
            
            for i, city_name in enumerate(city_names):
                if city_name.strip():  # Only add if city name is provided
                    city = CourseCity(
                        course_id=course.id,
                        city_name=city_name,
                        city_name_ar=city_names_ar[i] if i < len(city_names_ar) else '',
                        country=countries[i] if i < len(countries) else '',
                        country_ar=countries_ar[i] if i < len(countries_ar) else '',
                        is_active=(str(i) in city_active_flags)
                    )
                    db.session.add(city)
            
            # Handle dates
            start_dates = request.form.getlist('start_date[]')
            end_dates = request.form.getlist('end_date[]')
            timezones = request.form.getlist('timezone[]')
            locations = request.form.getlist('location[]')
            locations_ar = request.form.getlist('location_ar[]')
            max_participants = request.form.getlist('max_participants[]')
            meeting_links = request.form.getlist('meeting_link[]')
            date_statuses = request.form.getlist('date_status[]')
            is_online_flags = request.form.getlist('is_online[]')
            
            for i, start_date in enumerate(start_dates):
                if start_date.strip():  # Only add if start date is provided
                    start_dt = datetime.strptime(start_date, '%Y-%m-%dT%H:%M') if start_date else None
                    end_dt = datetime.strptime(end_dates[i], '%Y-%m-%dT%H:%M') if i < len(end_dates) and end_dates[i] else None
                    
                    date = CourseDate(
                        course_id=course.id,
                        start_date=start_dt,
                        end_date=end_dt,
                        timezone=timezones[i] if i < len(timezones) else '',
                        location=locations[i] if i < len(locations) else '',
                        location_ar=locations_ar[i] if i < len(locations_ar) else '',
                        max_participants=int(max_participants[i]) if i < len(max_participants) and max_participants[i] else None,
                        meeting_link=meeting_links[i] if i < len(meeting_links) else '',
                        status=date_statuses[i] if i < len(date_statuses) else 'upcoming',
                        is_online=(str(i) in is_online_flags)
                    )
                    db.session.add(date)
            
            # Handle chapters and lessons
            # Remove existing chapters and lessons to replace with new ones
            Chapter.query.filter_by(course_id=course.id).delete()
            
            chapter_titles = request.form.getlist('chapter_title[]')
            chapter_titles_ar = request.form.getlist('chapter_title_ar[]')
            chapter_descriptions = request.form.getlist('chapter_description[]')
            chapter_descriptions_ar = request.form.getlist('chapter_description_ar[]')
            lesson_titles = request.form.getlist('lesson_title[]')
            lesson_titles_ar = request.form.getlist('lesson_title_ar[]')
            
            # Group lessons by chapter
            lesson_index = 0
            
            for i, chapter_title in enumerate(chapter_titles):
                if chapter_title.strip():  # Only add if chapter title is provided
                    chapter = Chapter(
                        course_id=course.id,
                        title=chapter_title,
                        title_ar=chapter_titles_ar[i] if i < len(chapter_titles_ar) else '',
                        description=chapter_descriptions[i] if i < len(chapter_descriptions) else '',
                        description_ar=chapter_descriptions_ar[i] if i < len(chapter_descriptions_ar) else '',
                        sort_order=i
                    )
                    db.session.add(chapter)
                    db.session.flush()  # Get the chapter ID
                    
                    # Add lessons for this chapter
                    # For now, we'll distribute lessons evenly across chapters
                    remaining_chapters = len(chapter_titles) - i
                    remaining_lessons = len(lesson_titles) - lesson_index
                    lessons_per_chapter = max(1, remaining_lessons // remaining_chapters) if remaining_lessons > 0 else 0
                    
                    for j in range(lessons_per_chapter):
                        if lesson_index < len(lesson_titles) and lesson_titles[lesson_index].strip():
                            lesson = Lesson(
                                chapter_id=chapter.id,
                                title=lesson_titles[lesson_index],
                                title_ar=lesson_titles_ar[lesson_index] if lesson_index < len(lesson_titles_ar) else '',
                                sort_order=j
                            )
                            db.session.add(lesson)
                        lesson_index += 1
            
            db.session.commit()
            print("DEBUG: Course updated successfully in database")
            
            flash('Course updated successfully', 'success')
            return redirect(url_for('admin_courses'))
            
        except Exception as e:
            print(f"DEBUG: Error updating course: {e}")
            import traceback
            traceback.print_exc()
            flash(f'Error updating course: {str(e)}', 'error')
            instructors = Instructor.query.all()
            categories = Category.query.filter_by(is_active=True).order_by(Category.sort_order.asc(), Category.name.asc()).all()
            return render_template('admin/course_form.html', course=course, instructors=instructors, categories=categories)
    
    instructors = Instructor.query.all()
    categories = Category.query.filter_by(is_active=True).order_by(Category.sort_order.asc(), Category.name.asc()).all()
    return render_template('admin/course_form.html', course=course, instructors=instructors, categories=categories)

@app.route('/admin/courses/<int:course_id>/delete', methods=['POST'])
@login_required
def admin_delete_course(course_id):
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    course = Course.query.get_or_404(course_id)
    db.session.delete(course)
    db.session.commit()
    
    flash('Course deleted successfully', 'success')
    return redirect(url_for('admin_courses'))

@app.route('/admin/users')
@login_required
def admin_users():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = User.query
    
    if search:
        query = query.filter(
            db.or_(
                User.username.contains(search),
                User.email.contains(search)
            )
        )
    
    users = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('admin/users.html', users=users, search=search)

@app.route('/admin/instructors')
@login_required
def admin_instructors():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    expertise_filter = request.args.get('expertise', '')
    
    query = Instructor.query
    
    if search:
        query = query.filter(
            db.or_(
                Instructor.name.contains(search),
                Instructor.email.contains(search),
                Instructor.expertise.contains(search)
            )
        )
    
    if expertise_filter:
        query = query.filter(Instructor.expertise == expertise_filter)
    
    instructors = query.order_by(Instructor.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('admin/instructors.html', instructors=instructors, search=search, expertise_filter=expertise_filter)

@app.route('/admin/instructors/new', methods=['GET', 'POST'])
@login_required
def admin_new_instructor():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    if request.method == 'POST':
        instructor = Instructor(
            name=request.form.get('name'),
            email=request.form.get('email'),
            bio=request.form.get('bio'),
            expertise=request.form.get('expertise'),
            image_url=request.form.get('image_url')
        )
        
        db.session.add(instructor)
        db.session.commit()
        
        flash('Instructor created successfully', 'success')
        return redirect(url_for('admin_instructors'))
    
    return render_template('admin/instructor_form.html', instructor=None)

@app.route('/admin/instructors/<int:instructor_id>/edit', methods=['GET', 'POST'])
@login_required
def admin_edit_instructor(instructor_id):
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    instructor = Instructor.query.get_or_404(instructor_id)
    
    if request.method == 'POST':
        instructor.name = request.form.get('name')
        instructor.email = request.form.get('email')
        instructor.bio = request.form.get('bio')
        instructor.expertise = request.form.get('expertise')
        instructor.image_url = request.form.get('image_url')
        
        db.session.commit()
        
        flash('Instructor updated successfully', 'success')
        return redirect(url_for('admin_instructors'))
    
    return render_template('admin/instructor_form.html', instructor=instructor)

@app.route('/admin/payments')
@login_required
def admin_payments():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    
    query = Payment.query
    
    if status_filter:
        query = query.filter(Payment.status == status_filter)
    
    payments = query.order_by(Payment.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    # Calculate payment stats
    total_revenue = db.session.query(db.func.sum(Payment.amount)).filter(Payment.status == 'completed').scalar() or 0
    completed_payments = Payment.query.filter_by(status='completed').count()
    pending_payments = Payment.query.filter_by(status='pending').count()
    failed_payments = Payment.query.filter_by(status='failed').count()
    
    return render_template('admin/payments.html', 
                         payments=payments, 
                         status_filter=status_filter,
                         total_revenue=total_revenue,
                         completed_payments=completed_payments,
                         pending_payments=pending_payments,
                         failed_payments=failed_payments)

@app.route('/admin/categories')
@login_required
def admin_categories():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    
    query = Category.query
    
    if search:
        query = query.filter(
            db.or_(
                Category.name.contains(search),
                Category.description.contains(search)
            )
        )
    
    categories = query.order_by(Category.sort_order.asc(), Category.name.asc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('admin/categories.html', categories=categories, search=search)

@app.route('/admin/categories/new', methods=['GET', 'POST'])
@login_required
def admin_new_category():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    if request.method == 'POST':
        category = Category(
            name=request.form.get('name'),
            description=request.form.get('description'),
            color=request.form.get('color', '#3B82F6'),
            icon=request.form.get('icon', 'fas fa-folder'),
            is_active='is_active' in request.form,
            sort_order=int(request.form.get('sort_order', 0))
        )
        
        db.session.add(category)
        db.session.commit()
        
        flash('Category created successfully', 'success')
        return redirect(url_for('admin_categories'))
    
    return render_template('admin/category_form.html', category=None)

@app.route('/admin/categories/<int:category_id>/edit', methods=['GET', 'POST'])
@login_required
def admin_edit_category(category_id):
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    category = Category.query.get_or_404(category_id)
    
    if request.method == 'POST':
        category.name = request.form.get('name')
        category.description = request.form.get('description')
        category.color = request.form.get('color')
        category.icon = request.form.get('icon')
        category.is_active = 'is_active' in request.form
        category.sort_order = int(request.form.get('sort_order', 0))
        category.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        flash('Category updated successfully', 'success')
        return redirect(url_for('admin_categories'))
    
    return render_template('admin/category_form.html', category=category)

@app.route('/admin/categories/<int:category_id>/delete', methods=['POST'])
@login_required
def admin_delete_category(category_id):
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    category = Category.query.get_or_404(category_id)
    
    # Check if category is being used by any courses
    courses_count = Course.query.filter_by(category=category.name).count()
    if courses_count > 0:
        flash(f'Cannot delete category. It is being used by {courses_count} course(s).', 'error')
        return redirect(url_for('admin_categories'))
    
    db.session.delete(category)
    db.session.commit()
    
    flash('Category deleted successfully', 'success')
    return redirect(url_for('admin_categories'))

@app.route('/admin/webinars')
@login_required
def admin_webinars():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    
    query = Webinar.query
    
    if search:
        query = query.filter(
            db.or_(
                Webinar.title.contains(search),
                Webinar.instructor_name.contains(search),
                Webinar.category.contains(search)
            )
        )
    
    if status_filter:
        query = query.filter(Webinar.status == status_filter)
    
    webinars = query.order_by(Webinar.scheduled_date.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('admin/webinars.html', webinars=webinars, search=search, status_filter=status_filter)

@app.route('/admin/webinars/new', methods=['GET', 'POST'])
@login_required
def admin_new_webinar():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    if request.method == 'POST':
        # Parse scheduled date
        scheduled_date_str = request.form.get('scheduled_date')
        scheduled_date = datetime.strptime(scheduled_date_str, '%Y-%m-%dT%H:%M') if scheduled_date_str else None
        
        webinar = Webinar(
            title=request.form.get('title'),
            description=request.form.get('description'),
            title_ar=request.form.get('title_ar'),
            description_ar=request.form.get('description_ar'),
            instructor_name=request.form.get('instructor_name'),
            instructor_email=request.form.get('instructor_email'),
            duration=request.form.get('duration'),
            scheduled_date=scheduled_date,
            registration_link=request.form.get('registration_link'),
            image_url=request.form.get('image_url'),
            status=request.form.get('status', 'upcoming'),
            max_participants=int(request.form.get('max_participants')) if request.form.get('max_participants') else None,
            category=request.form.get('category'),
            level=request.form.get('level', 'beginner'),
            tags=request.form.get('tags')
        )
        
        db.session.add(webinar)
        db.session.commit()
        
        flash('Webinar created successfully', 'success')
        return redirect(url_for('admin_webinars'))
    
    return render_template('admin/webinar_form.html', webinar=None)

@app.route('/admin/webinars/<int:webinar_id>/edit', methods=['GET', 'POST'])
@login_required
def admin_edit_webinar(webinar_id):
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    webinar = Webinar.query.get_or_404(webinar_id)
    
    if request.method == 'POST':
        # Parse scheduled date
        scheduled_date_str = request.form.get('scheduled_date')
        scheduled_date = datetime.strptime(scheduled_date_str, '%Y-%m-%dT%H:%M') if scheduled_date_str else webinar.scheduled_date
        
        webinar.title = request.form.get('title')
        webinar.description = request.form.get('description')
        webinar.title_ar = request.form.get('title_ar')
        webinar.description_ar = request.form.get('description_ar')
        webinar.instructor_name = request.form.get('instructor_name')
        webinar.instructor_email = request.form.get('instructor_email')
        webinar.duration = request.form.get('duration')
        webinar.scheduled_date = scheduled_date
        webinar.registration_link = request.form.get('registration_link')
        webinar.image_url = request.form.get('image_url')
        webinar.status = request.form.get('status')
        webinar.max_participants = int(request.form.get('max_participants')) if request.form.get('max_participants') else None
        webinar.category = request.form.get('category')
        webinar.level = request.form.get('level')
        webinar.tags = request.form.get('tags')
        webinar.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        flash('Webinar updated successfully', 'success')
        return redirect(url_for('admin_webinars'))
    
    return render_template('admin/webinar_form.html', webinar=webinar)

@app.route('/admin/webinars/<int:webinar_id>/delete', methods=['POST'])
@login_required
def admin_delete_webinar(webinar_id):
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    webinar = Webinar.query.get_or_404(webinar_id)
    db.session.delete(webinar)
    db.session.commit()
    
    flash('Webinar deleted successfully', 'success')
    return redirect(url_for('admin_webinars'))

@app.route('/admin/analytics')
@login_required
def admin_analytics():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    # Get basic counts
    total_courses = Course.query.count()
    total_instructors = Instructor.query.count()
    total_users = User.query.count()
    total_revenue = db.session.query(db.func.sum(Payment.amount)).filter(Payment.status == 'completed').scalar() or 0
    
    # Get data for charts
    # Daily registrations for last 30 days
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    daily_registrations = db.session.query(
        db.func.date(User.created_at).label('date'),
        db.func.count(User.id).label('count')
    ).filter(User.created_at >= thirty_days_ago).group_by(db.func.date(User.created_at)).all()
    
    # Revenue by month for last 6 months
    six_months_ago = datetime.utcnow() - timedelta(days=180)
    monthly_revenue = db.session.query(
        db.func.strftime('%Y-%m', Payment.created_at).label('month'),
        db.func.sum(Payment.amount).label('revenue')
    ).filter(Payment.created_at >= six_months_ago, Payment.status == 'completed').group_by(db.func.strftime('%Y-%m', Payment.created_at)).all()
    
    # Course enrollments
    course_enrollments = db.session.query(
        Course.title,
        db.func.count(Enrollment.id).label('enrollments')
    ).join(Enrollment).group_by(Course.id).order_by(db.desc('enrollments')).limit(10).all()
    
    # Course categories for chart
    category_data = db.session.query(
        Course.category,
        db.func.count(Course.id).label('count')
    ).group_by(Course.category).all()
    
    # Create popular courses data
    popular_courses = []
    for course in course_enrollments:
        course_revenue = db.session.query(db.func.sum(Payment.amount)).filter(
            Payment.course_id == Course.id,
            Payment.status == 'completed'
        ).filter(Course.title == course.title).scalar() or 0
        
        popular_courses.append({
            'title': course.title,
            'students': course.enrollments,
            'revenue': float(course_revenue)
        })
    
    # Create recent activities data
    recent_activities = []
    for enrollment in Enrollment.query.order_by(Enrollment.enrolled_at.desc()).limit(5).all():
        recent_activities.append({
            'icon': 'user-plus',
            'title': f'New enrollment',
            'description': f'{enrollment.user.first_name} {enrollment.user.last_name} enrolled in {enrollment.course.title}',
            'time': enrollment.enrolled_at.strftime('%b %d, %Y')
        })
    
    # Prepare chart data
    monthly_revenue_labels = [item.month for item in monthly_revenue] if monthly_revenue else ['No data']
    monthly_revenue_data = [float(item.revenue) for item in monthly_revenue] if monthly_revenue else [0]
    category_labels = [item.category for item in category_data] if category_data else ['No data']
    category_counts = [item.count for item in category_data] if category_data else [0]
    
    return render_template('admin/analytics.html',
                         total_courses=total_courses,
                         total_instructors=total_instructors,
                         total_users=total_users,
                         total_revenue=total_revenue,
                         daily_registrations=daily_registrations,
                         monthly_revenue=monthly_revenue,
                         course_enrollments=course_enrollments,
                         monthly_revenue_labels=monthly_revenue_labels,
                         monthly_revenue_data=monthly_revenue_data,
                         category_labels=category_labels,
                         category_data=category_counts,
                         popular_courses=popular_courses,
                         recent_activities=recent_activities)

@app.route('/admin/reports')
@login_required
def admin_reports():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    
    query = Report.query
    
    if search:
        query = query.filter(
            db.or_(
                Report.title.contains(search),
                Report.author.contains(search),
                Report.category.contains(search)
            )
        )
    
    if status_filter:
        query = query.filter(Report.status == status_filter)
    
    reports = query.order_by(Report.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('admin/reports.html', reports=reports, search=search, status_filter=status_filter)

@app.route('/admin/reports/new', methods=['GET', 'POST'])
@login_required
def admin_new_report():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    if request.method == 'POST':
        report = Report(
            title=request.form.get('title'),
            description=request.form.get('description'),
            content=request.form.get('content'),
            title_ar=request.form.get('title_ar'),
            description_ar=request.form.get('description_ar'),
            content_ar=request.form.get('content_ar'),
            file_url=request.form.get('file_url'),
            file_size=request.form.get('file_size'),
            file_type=request.form.get('file_type'),
            category=request.form.get('category'),
            category_ar=request.form.get('category_ar'),
            author=request.form.get('author'),
            author_ar=request.form.get('author_ar'),
            tags=request.form.get('tags'),
            tags_ar=request.form.get('tags_ar'),
            image_url=request.form.get('image_url'),
            status=request.form.get('status', 'published'),
            featured='featured' in request.form,
            reading_time=int(request.form.get('reading_time')) if request.form.get('reading_time') else None
        )
        
        db.session.add(report)
        db.session.commit()
        
        flash('Report created successfully', 'success')
        return redirect(url_for('admin_reports'))
    
    return render_template('admin/report_form.html', report=None)

@app.route('/admin/reports/<int:report_id>/edit', methods=['GET', 'POST'])
@login_required
def admin_edit_report(report_id):
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    report = Report.query.get_or_404(report_id)
    
    if request.method == 'POST':
        report.title = request.form.get('title')
        report.description = request.form.get('description')
        report.content = request.form.get('content')
        report.title_ar = request.form.get('title_ar')
        report.description_ar = request.form.get('description_ar')
        report.content_ar = request.form.get('content_ar')
        report.file_url = request.form.get('file_url')
        report.file_size = request.form.get('file_size')
        report.file_type = request.form.get('file_type')
        report.category = request.form.get('category')
        report.category_ar = request.form.get('category_ar')
        report.author = request.form.get('author')
        report.author_ar = request.form.get('author_ar')
        report.tags = request.form.get('tags')
        report.tags_ar = request.form.get('tags_ar')
        report.image_url = request.form.get('image_url')
        report.status = request.form.get('status')
        report.featured = 'featured' in request.form
        report.reading_time = int(request.form.get('reading_time')) if request.form.get('reading_time') else None
        report.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        flash('Report updated successfully', 'success')
        return redirect(url_for('admin_reports'))
    
    return render_template('admin/report_form.html', report=report)

@app.route('/admin/reports/<int:report_id>/delete', methods=['POST'])
@login_required
def admin_delete_report(report_id):
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    report = Report.query.get_or_404(report_id)
    db.session.delete(report)
    db.session.commit()
    
    flash('Report deleted successfully', 'success')
    return redirect(url_for('admin_reports'))

# Insights Management
@app.route('/admin/insights')
@login_required
def admin_insights():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    category_filter = request.args.get('category', '')
    status_filter = request.args.get('status', '')
    
    query = Insight.query
    
    if search:
        query = query.filter(
            Insight.title_en.contains(search) | 
            Insight.title_ar.contains(search) |
            Insight.content_en.contains(search) | 
            Insight.content_ar.contains(search)
        )
    
    if category_filter:
        query = query.filter(Insight.category == category_filter)
    
    if status_filter:
        query = query.filter(Insight.status == status_filter)
    
    insights = query.order_by(Insight.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('admin/insights.html', insights=insights, search=search, category_filter=category_filter, status_filter=status_filter)

@app.route('/admin/insights/new', methods=['GET', 'POST'])
@login_required
def admin_new_insight():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    if request.method == 'POST':
        title_en = request.form.get('title_en')
        content_en = request.form.get('content_en')
        excerpt_en = request.form.get('excerpt_en')
        author = request.form.get('author')
        category = request.form.get('category')
        tags = request.form.get('tags')
        title_ar = request.form.get('title_ar')
        content_ar = request.form.get('content_ar')
        excerpt_ar = request.form.get('excerpt_ar')
        status = request.form.get('status', 'draft')
        featured = 'featured' in request.form
        reading_time = request.form.get('reading_time', type=int) or 5
        
        image_url = None
        if 'image' in request.files:
            image_file = request.files['image']
            image_url = save_uploaded_file(image_file, 'insights')
        
        insight = Insight(
            title_en=title_en,
            content_en=content_en,
            excerpt_en=excerpt_en,
            author=author,
            category=category,
            tags=tags,
            image_url=image_url,
            title_ar=title_ar,
            content_ar=content_ar,
            excerpt_ar=excerpt_ar,
            status=status,
            featured=featured,
            reading_time=reading_time
        )
        
        db.session.add(insight)
        db.session.commit()
        
        flash('Insight created successfully', 'success')
        return redirect(url_for('admin_insights'))
    
    return render_template('admin/insight_form.html', insight=None)

@app.route('/admin/insights/<int:insight_id>/edit', methods=['GET', 'POST'])
@login_required
def admin_edit_insight(insight_id):
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    insight = Insight.query.get_or_404(insight_id)
    
    if request.method == 'POST':
        insight.title_en = request.form.get('title_en')
        insight.content_en = request.form.get('content_en')
        insight.excerpt_en = request.form.get('excerpt_en')
        insight.author = request.form.get('author')
        insight.category = request.form.get('category')
        insight.tags = request.form.get('tags')
        insight.title_ar = request.form.get('title_ar')
        insight.content_ar = request.form.get('content_ar')
        insight.excerpt_ar = request.form.get('excerpt_ar')
        insight.status = request.form.get('status', 'draft')
        insight.featured = 'featured' in request.form
        insight.reading_time = request.form.get('reading_time', type=int) or 5
        insight.updated_at = datetime.utcnow()
        
        if 'image' in request.files:
            image_file = request.files['image']
            if image_file.filename:
                insight.image_url = save_uploaded_file(image_file, 'insights')
        
        db.session.commit()
        
        flash('Insight updated successfully', 'success')
        return redirect(url_for('admin_insights'))
    
    return render_template('admin/insight_form.html', insight=insight)

@app.route('/admin/insights/<int:insight_id>/delete', methods=['POST'])
@login_required
def admin_delete_insight(insight_id):
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    insight = Insight.query.get_or_404(insight_id)
    db.session.delete(insight)
    db.session.commit()
    
    flash('Insight deleted successfully', 'success')
    return redirect(url_for('admin_insights'))

# Articles Management
@app.route('/admin/articles')
@login_required
def admin_articles():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    
    query = Article.query
    
    if search:
        query = query.filter(
            db.or_(
                Article.title.contains(search),
                Article.author.contains(search),
                Article.category.contains(search)
            )
        )
    
    if status_filter:
        query = query.filter(Article.status == status_filter)
    
    articles = query.order_by(Article.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('admin/articles.html', articles=articles, search=search, status_filter=status_filter)

@app.route('/admin/articles/new', methods=['GET', 'POST'])
@login_required
def admin_new_article():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    if request.method == 'POST':
        article = Article(
            title=request.form.get('title'),
            content=request.form.get('content'),
            title_ar=request.form.get('title_ar'),
            content_ar=request.form.get('content_ar'),
            excerpt=request.form.get('excerpt'),
            excerpt_ar=request.form.get('excerpt_ar'),
            author=request.form.get('author'),
            author_ar=request.form.get('author_ar'),
            category=request.form.get('category'),
            category_ar=request.form.get('category_ar'),
            tags=request.form.get('tags'),
            tags_ar=request.form.get('tags_ar'),
            image_url=request.form.get('image_url'),
            status=request.form.get('status', 'published'),
            featured='featured' in request.form,
            reading_time=int(request.form.get('reading_time')) if request.form.get('reading_time') else None
        )
        
        db.session.add(article)
        db.session.commit()
        
        flash('Article created successfully', 'success')
        return redirect(url_for('admin_articles'))
    
    return render_template('admin/article_form.html', article=None)

@app.route('/admin/articles/<int:article_id>/edit', methods=['GET', 'POST'])
@login_required
def admin_edit_article(article_id):
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    article = Article.query.get_or_404(article_id)
    
    if request.method == 'POST':
        article.title = request.form.get('title')
        article.content = request.form.get('content')
        article.title_ar = request.form.get('title_ar')
        article.content_ar = request.form.get('content_ar')
        article.excerpt = request.form.get('excerpt')
        article.excerpt_ar = request.form.get('excerpt_ar')
        article.author = request.form.get('author')
        article.author_ar = request.form.get('author_ar')
        article.category = request.form.get('category')
        article.category_ar = request.form.get('category_ar')
        article.tags = request.form.get('tags')
        article.tags_ar = request.form.get('tags_ar')
        article.image_url = request.form.get('image_url')
        article.status = request.form.get('status')
        article.featured = 'featured' in request.form
        article.reading_time = int(request.form.get('reading_time')) if request.form.get('reading_time') else None
        article.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        flash('Article updated successfully', 'success')
        return redirect(url_for('admin_articles'))
    
    return render_template('admin/article_form.html', article=article)

@app.route('/admin/articles/<int:article_id>/delete', methods=['POST'])
@login_required
def admin_delete_article(article_id):
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    article = Article.query.get_or_404(article_id)
    db.session.delete(article)
    db.session.commit()
    
    flash('Article deleted successfully', 'success')
    return redirect(url_for('admin_articles'))

# Reviews Management
@app.route('/admin/reviews')
@login_required
def admin_reviews():
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    status_filter = request.args.get('status', '')
    rating_filter = request.args.get('rating', '')
    
    query = Review.query
    
    # Join with User and Course for search
    query = query.join(User).join(Course)
    
    if search:
        query = query.filter(
            db.or_(
                User.first_name.contains(search),
                User.last_name.contains(search),
                Course.title.contains(search),
                Review.comment.contains(search)
            )
        )
    
    if status_filter:
        if status_filter == 'approved':
            query = query.filter(Review.is_approved == True)
        elif status_filter == 'pending':
            query = query.filter(Review.is_approved == False)
    
    if rating_filter:
        query = query.filter(Review.rating == int(rating_filter))
    
    reviews = query.order_by(Review.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    # Calculate review stats
    total_reviews = Review.query.count()
    approved_reviews = Review.query.filter_by(is_approved=True).count()
    pending_reviews = Review.query.filter_by(is_approved=False).count()
    average_rating = db.session.query(db.func.avg(Review.rating)).scalar() or 0
    
    return render_template('admin/reviews.html', 
                         reviews=reviews, 
                         search=search,
                         status_filter=status_filter,
                         rating_filter=rating_filter,
                         total_reviews=total_reviews,
                         approved_reviews=approved_reviews,
                         pending_reviews=pending_reviews,
                         average_rating=round(average_rating, 1))

@app.route('/admin/reviews/<int:review_id>/approve', methods=['POST'])
@login_required
def admin_approve_review(review_id):
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    review = Review.query.get_or_404(review_id)
    review.approve()
    
    # Update course rating
    review.course.update_rating()
    
    flash('Review approved successfully', 'success')
    return redirect(url_for('admin_reviews'))

@app.route('/admin/reviews/<int:review_id>/unapprove', methods=['POST'])
@login_required
def admin_unapprove_review(review_id):
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    review = Review.query.get_or_404(review_id)
    review.unapprove()
    
    # Update course rating
    review.course.update_rating()
    
    flash('Review unapproved successfully', 'success')
    return redirect(url_for('admin_reviews'))

@app.route('/admin/reviews/<int:review_id>/delete', methods=['POST'])
@login_required
def admin_delete_review(review_id):
    if not current_user.is_admin:
        return redirect(url_for('admin_login'))
    
    review = Review.query.get_or_404(review_id)
    course_id = review.course_id
    
    db.session.delete(review)
    db.session.commit()
    
    # Update course rating
    course = db.session.get(Course, course_id)
    if course:
        course.update_rating()
    
    flash('Review deleted successfully', 'success')
    return redirect(url_for('admin_reviews'))

# Initialize database and create admin user
def init_db():
    with app.app_context():
        # Create all tables
        print("Creating database tables...")
        db.create_all()
        
        # Create admin user if not exists
        try:
            if not User.query.filter_by(username='admin').first():
                admin_user = User(
                    username='admin',
                    email='admin@vibecoding.com',
                    password_hash=generate_password_hash('admin123'),
                    first_name='Admin',
                    last_name='User',
                    is_admin=True,
                    is_active=True
                )
                db.session.add(admin_user)
                db.session.commit()
                print("Admin user created: username=admin, password=admin123")
        except Exception as e:
            print(f"Error creating admin user: {e}")
        
# Create sample instructors if none exist
        try:
            if Instructor.query.count() == 0:
                instructors = [
                    Instructor(
                        name='John Smith',
                        email='john@techacademy.com',
                        bio='Full stack developer with 10+ years of experience',
                        expertise='Web Development, React, Node.js',
                        image_url='https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=150&h=150&fit=crop&crop=face'
                    ),
                    Instructor(
                        name='Sarah Johnson',
                        email='sarah@aiedu.com',
                        bio='AI researcher and machine learning expert',
                        expertise='Python, Machine Learning, Deep Learning',
                        image_url='https://images.unsplash.com/photo-1494790108755-2616b612b786?w=150&h=150&fit=crop&crop=face'
                    ),
                    Instructor(
                        name='Mike Chen',
                        email='mike@mobiledev.com',
                        bio='Mobile app developer and UI/UX designer',
                        expertise='Flutter, React Native, Mobile Design',
                        image_url='https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&h=150&fit=crop&crop=face'
                    )
                ]
                
                for instructor in instructors:
                    db.session.add(instructor)
                
                db.session.commit()
                print("Sample instructors created")
        except Exception as e:
            print(f"Error creating instructors: {e}")
        
        # Create default categories if none exist
        try:
            if Category.query.count() == 0:
                default_categories = [
                    Category(
                        name='Web Development',
                        description='Learn modern web development technologies',
                        color='#3B82F6',
                        icon='fas fa-code',
                        sort_order=1
                    ),
                    Category(
                        name='Data Science',
                        description='Explore data analysis and machine learning',
                        color='#10B981',
                        icon='fas fa-chart-bar',
                        sort_order=2
                    ),
                    Category(
                        name='Mobile Development',
                        description='Build mobile applications for iOS and Android',
                        color='#F59E0B',
                        icon='fas fa-mobile-alt',
                        sort_order=3
                    ),
                    Category(
                        name='Design',
                        description='UI/UX design and creative skills',
                        color='#EF4444',
                        icon='fas fa-palette',
                        sort_order=4
                    ),
                    Category(
                        name='Business',
                        description='Business and entrepreneurship skills',
                        color='#8B5CF6',
                        icon='fas fa-briefcase',
                        sort_order=5
                    )
                ]
                
                for category in default_categories:
                    db.session.add(category)
                
                db.session.commit()
                print("Default categories created")
        except Exception as e:
            print(f"Error creating categories: {e}")
        
        print("Database initialization completed!")

@app.route('/course/<int:id>')
def course_detail(id):
    # Get language from session or cookie
    language = session.get('language', 'en')
    
    # Get course
    course = Course.query.get_or_404(id)
    
    # Get related courses
    related_courses = Course.query.filter(
        Course.category_id == course.category_id,
        Course.id != course.id
    ).limit(3).all()
    
    # Get course reviews
    reviews = Review.query.filter_by(course_id=id, status='approved').order_by(Review.created_at.desc()).limit(10).all()
    
    # Check if user is enrolled
    is_enrolled = False
    if current_user.is_authenticated:
        enrollment = Enrollment.query.filter_by(user_id=current_user.id, course_id=id).first()
        is_enrolled = enrollment is not None
    
    # Get user's review if exists
    user_review = None
    if current_user.is_authenticated:
        user_review = Review.query.filter_by(course_id=id, user_id=current_user.id).first()
    
    return render_template('course_detail.html',
                         course=course,
                         related_courses=related_courses,
                         reviews=reviews,
                         is_enrolled=is_enrolled,
                         user_review=user_review,
                         language=language)

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5001)