from datetime import datetime
from database import db
from flask_login import UserMixin

class Course(db.Model):
    __tablename__ = 'course'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, default=0.0)
    category = db.Column(db.String(100))
    image_url = db.Column(db.String(500))
    title_ar = db.Column(db.String(200))
    description_ar = db.Column(db.Text)
    category_ar = db.Column(db.String(100))
    what_youll_learn = db.Column(db.Text)  # Learning objectives in English
    what_youll_learn_ar = db.Column(db.Text)  # Learning objectives in Arabic
    students_count = db.Column(db.Integer, default=0)
    rating = db.Column(db.Float, default=0.0)
    instructor_id = db.Column(db.Integer)
    status = db.Column(db.String(20), default='published')
    schedule = db.Column(db.String(200))  # Course schedule information
    syllabus_url = db.Column(db.String(500))  # Path to course syllabus file
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_localized_title(self, lang='en'):
        """Get title in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.title_ar:
            return self.title_ar
        return self.title or ''
    
    def get_localized_description(self, lang='en'):
        """Get description in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.description_ar:
            return self.description_ar
        return self.description or ''
    
    def get_localized_category(self, lang='en'):
        """Get category in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.category_ar:
            return self.category_ar
        return self.category or ''
    
    def get_localized_what_youll_learn(self, lang='en'):
        """Get what you'll learn in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.what_youll_learn_ar:
            return self.what_youll_learn_ar
        return self.what_youll_learn or ''
    
    def get_learning_objectives_list(self, lang='en'):
        """Get learning objectives as a list"""
        content = self.get_localized_what_youll_learn(lang)
        if not content:
            return []
        
        # Split by new lines and clean up
        objectives = []
        for line in content.split('\n'):
            line = line.strip()
            if line:
                # Remove bullet points if present
                if line.startswith('-') or line.startswith('•'):
                    line = line[1:].strip()
                if line:
                    objectives.append(line)
        
        return objectives
    
    # Review-related methods
    def get_average_rating(self):
        """Get average rating for this course"""
        # Import here to avoid circular imports
        return Review.get_average_rating(self.id)
    
    def get_review_count(self):
        """Get total number of approved reviews for this course"""
        return Review.get_review_count(self.id)
    
    def get_rating_distribution(self):
        """Get rating distribution for this course"""
        return Review.get_rating_distribution(self.id)
    
    def get_reviews(self, page=1, per_page=10, approved_only=True):
        """Get paginated reviews for this course"""
        query = Review.query.filter_by(course_id=self.id)
        if approved_only:
            query = query.filter_by(is_approved=True)
        return query.order_by(Review.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
    
    def get_user_review(self, user_id):
        """Get review by a specific user for this course"""
        return Review.query.filter_by(course_id=self.id, user_id=user_id).first()
    
    def can_user_review(self, user):
        """Check if user can review this course (must be enrolled)"""
        if not user or not hasattr(user, 'is_authenticated') or not user.is_authenticated:
            return False
        
        # Check if user is enrolled in the course
        enrollment = Enrollment.query.filter_by(course_id=self.id, user_id=user.id).first()
        if not enrollment:
            return False
        
        # Check if user hasn't already reviewed
        existing_review = self.get_user_review(user.id)
        return existing_review is None
    
    def update_rating(self):
        """Update the course's rating field based on reviews"""
        avg_rating = self.get_average_rating()
        self.rating = avg_rating
        db.session.commit()
    
    def __repr__(self):
        return f'<Course {self.title}>'

class User(UserMixin, db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    bio = db.Column(db.Text)
    profile_image = db.Column(db.String(250))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    is_admin = db.Column(db.Boolean, default=False)
    
    def set_password(self, password):
        from werkzeug.security import generate_password_hash
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        from werkzeug.security import check_password_hash
        return check_password_hash(self.password_hash, password)

class Instructor(db.Model):
    __tablename__ = 'instructor'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    bio = db.Column(db.Text)
    expertise = db.Column(db.String(250))
    image_url = db.Column(db.String(250))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Category(db.Model):
    __tablename__ = 'category'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.Text)
    color = db.Column(db.String(7), default='#3B82F6')  # Hex color code
    icon = db.Column(db.String(50), default='fas fa-folder')  # Font Awesome icon
    is_active = db.Column(db.Boolean, default=True)
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='completed')  # pending, completed, failed
    payment_method = db.Column(db.String(50))
    transaction_id = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref='payments')
    course = db.relationship('Course', backref='payments')

class Enrollment(db.Model):
    __tablename__ = 'enrollment'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    enrolled_at = db.Column(db.DateTime, default=datetime.utcnow)
    progress = db.Column(db.Integer, default=0)
    completed = db.Column(db.Boolean, default=False)
    hours_spent = db.Column(db.Float, default=0.0)
    
    user = db.relationship('User', backref='enrollments')
    course = db.relationship('Course', backref='enrollments')

class Rating(db.Model):
    __tablename__ = 'rating'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1-5 stars
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = db.relationship('User', backref='ratings')
    course = db.relationship('Course', backref='ratings')
    
    # Ensure a user can only rate a course once
    __table_args__ = (db.UniqueConstraint('user_id', 'course_id', name='unique_user_course_rating'),)

class Article(db.Model):
    __tablename__ = 'article'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    excerpt = db.Column(db.Text)
    author = db.Column(db.String(100))
    category = db.Column(db.String(100))
    tags = db.Column(db.String(500))
    image_url = db.Column(db.String(500))
    title_ar = db.Column(db.String(200))
    content_ar = db.Column(db.Text)
    excerpt_ar = db.Column(db.Text)
    category_ar = db.Column(db.String(100))
    tags_ar = db.Column(db.String(500))
    author_ar = db.Column(db.String(100))
    status = db.Column(db.String(20), default='published')  # published, draft, archived
    featured = db.Column(db.Boolean, default=False)
    view_count = db.Column(db.Integer, default=0)
    reading_time = db.Column(db.Integer)  # in minutes
    published_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_localized_title(self, lang='en'):
        """Get title in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.title_ar:
            return self.title_ar
        return self.title or ''
    
    def get_localized_content(self, lang='en'):
        """Get content in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.content_ar:
            return self.content_ar
        return self.content or ''
    
    def get_localized_excerpt(self, lang='en'):
        """Get excerpt in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.excerpt_ar:
            return self.excerpt_ar
        return self.excerpt or ''
    
    def get_localized_category(self, lang='en'):
        """Get category in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.category_ar:
            return self.category_ar
        return self.category or ''
    
    def get_localized_author(self, lang='en'):
        """Get author in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.author_ar:
            return self.author_ar
        return self.author or ''
    
    def get_localized_tags(self, lang='en'):
        """Get tags in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.tags_ar:
            return self.tags_ar
        return self.tags or ''
    
    def get_tag_list(self, lang='en'):
        """Get tags as a list"""
        tags_str = self.get_localized_tags(lang)
        if tags_str:
            return [tag.strip() for tag in tags_str.split(',') if tag.strip()]
        return []
    
    def __repr__(self):
        return f'<Article {self.title}>'

class Report(db.Model):
    __tablename__ = 'report'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    content = db.Column(db.Text)
    file_url = db.Column(db.String(500))  # URL to downloadable file
    file_size = db.Column(db.String(50))  # File size in human readable format
    file_type = db.Column(db.String(20))  # PDF, DOC, etc.
    category = db.Column(db.String(100))
    tags = db.Column(db.String(500))
    image_url = db.Column(db.String(500))
    title_ar = db.Column(db.String(200))
    description_ar = db.Column(db.Text)
    content_ar = db.Column(db.Text)
    category_ar = db.Column(db.String(100))
    tags_ar = db.Column(db.String(500))
    author = db.Column(db.String(100))
    author_ar = db.Column(db.String(100))
    status = db.Column(db.String(20), default='published')  # published, draft, archived
    featured = db.Column(db.Boolean, default=False)
    download_count = db.Column(db.Integer, default=0)
    view_count = db.Column(db.Integer, default=0)
    reading_time = db.Column(db.Integer)  # in minutes
    published_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_localized_title(self, lang='en'):
        """Get title in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.title_ar:
            return self.title_ar
        return self.title or ''
    
    def get_localized_description(self, lang='en'):
        """Get description in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.description_ar:
            return self.description_ar
        return self.description or ''
    
    def get_localized_content(self, lang='en'):
        """Get content in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.content_ar:
            return self.content_ar
        return self.content or ''
    
    def get_localized_category(self, lang='en'):
        """Get category in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.category_ar:
            return self.category_ar
        return self.category or ''
    
    def get_localized_author(self, lang='en'):
        """Get author in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.author_ar:
            return self.author_ar
        return self.author or ''
    
    def get_localized_tags(self, lang='en'):
        """Get tags in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.tags_ar:
            return self.tags_ar
        return self.tags or ''
    
    def get_tag_list(self, lang='en'):
        """Get tags as a list"""
        tags_str = self.get_localized_tags(lang)
        if tags_str:
            return [tag.strip() for tag in tags_str.split(',') if tag.strip()]
        return []
    
    def increment_download_count(self):
        """Increment download count"""
        self.download_count += 1
        db.session.commit()
    
    def increment_view_count(self):
        """Increment view count"""
        self.view_count += 1
        db.session.commit()
    
    def __repr__(self):
        return f'<Report {self.title}>'

class Webinar(db.Model):
    __tablename__ = 'webinar'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    title_ar = db.Column(db.String(200))
    description_ar = db.Column(db.Text)
    instructor_name = db.Column(db.String(120), nullable=False)
    instructor_email = db.Column(db.String(120))
    duration = db.Column(db.String(50))  # stored as string like "90 minutes"
    scheduled_date = db.Column(db.DateTime, nullable=False)
    registration_link = db.Column(db.String(500))
    image_url = db.Column(db.String(250))
    status = db.Column(db.String(20), default='upcoming')  # upcoming, live, completed, cancelled
    max_participants = db.Column(db.Integer, default=100)
    current_participants = db.Column(db.Integer, default=0)
    category = db.Column(db.String(100))
    level = db.Column(db.String(50), default='all')  # beginner, intermediate, advanced, all
    tags = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_localized_title(self, lang='en'):
        """Get title in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.title_ar:
            return self.title_ar
        return self.title or ''
    
    def get_localized_description(self, lang='en'):
        """Get description in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.description_ar:
            return self.description_ar
        return self.description or ''
    
    def get_localized_instructor_name(self, lang='en'):
        """Get instructor name in the specified language, fallback to English if not available"""
        return self.instructor_name or ''
    
    def get_localized_category(self, lang='en'):
        """Get category in the specified language, fallback to English if not available"""
        return self.category or ''
    
    def get_localized_tags(self, lang='en'):
        """Get tags in the specified language, fallback to English if not available"""
        return self.tags or ''
    
    def get_tag_list(self, lang='en'):
        """Get tags as a list"""
        tags_str = self.get_localized_tags(lang)
        if tags_str:
            return [tag.strip() for tag in tags_str.split(',') if tag.strip()]
        return []
    
    def is_registration_open(self):
        """Check if registration is still open"""
        return datetime.utcnow() < self.scheduled_date
    
    def is_full(self):
        """Check if webinar is at full capacity"""
        return self.current_participants >= self.max_participants
    
    def get_status_display(self, lang='en'):
        """Get localized status display"""
        status_map = {
            'en': {
                'upcoming': 'Upcoming',
                'live': 'Live Now',
                'completed': 'Completed',
                'cancelled': 'Cancelled'
            },
            'ar': {
                'upcoming': 'قادم',
                'live': 'مباشر الآن',
                'completed': 'مكتمل',
                'cancelled': 'ملغي'
            }
        }
        return status_map.get(lang, status_map['en']).get(self.status, self.status)
    
    def get_level_display(self, lang='en'):
        """Get localized level display"""
        level_map = {
            'en': {
                'beginner': 'Beginner',
                'intermediate': 'Intermediate',
                'advanced': 'Advanced',
                'all': 'All Levels'
            },
            'ar': {
                'beginner': 'مبتدئ',
                'intermediate': 'متوسط',
                'advanced': 'متقدم',
                'all': 'جميع المستويات'
            }
        }
        return level_map.get(lang, level_map['en']).get(self.level, self.level)
    
    def __repr__(self):
        return f'<Webinar {self.title}>'

class Insight(db.Model):
    """Insight model for blog posts and articles"""
    __tablename__ = 'insights'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Bilingual title
    title_en = db.Column(db.String(200), nullable=False)
    title_ar = db.Column(db.String(200), nullable=False)
    
    # Bilingual content
    content_en = db.Column(db.Text, nullable=False)
    content_ar = db.Column(db.Text, nullable=False)
    
    # Bilingual excerpt
    excerpt_en = db.Column(db.String(500))
    excerpt_ar = db.Column(db.String(500))
    
    # Author information
    author = db.Column(db.String(100), nullable=False)
    
    # Category and tags
    category = db.Column(db.String(50), nullable=False)
    tags = db.Column(db.String(200))  # Comma-separated tags
    
    # Metadata
    featured = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(20), default='draft')  # draft, published
    reading_time = db.Column(db.Integer)  # Estimated reading time in minutes
    
    # Image
    image_url = db.Column(db.String(500))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    published_at = db.Column(db.DateTime)
    
    def get_title(self, lang='en'):
        """Get localized title"""
        return self.title_ar if lang == 'ar' else self.title_en
    
    def get_content(self, lang='en'):
        """Get localized content"""
        return self.content_ar if lang == 'ar' else self.content_en
    
    def get_excerpt(self, lang='en'):
        """Get localized excerpt"""
        if lang == 'ar':
            return self.excerpt_ar or self.content_ar[:200] + '...' if self.content_ar else ''
        return self.excerpt_en or self.content_en[:200] + '...' if self.content_en else ''
    
    def get_status_display(self, lang='en'):
        """Get localized status display"""
        status_map = {
            'en': {'draft': 'Draft', 'published': 'Published'},
            'ar': {'draft': 'مسودة', 'published': 'منشور'}
        }
        return status_map.get(lang, status_map['en']).get(self.status, self.status)
    
    def get_reading_time(self):
        """Calculate estimated reading time"""
        if self.reading_time:
            return self.reading_time
        
        # Calculate based on content length (average reading speed: 200 words per minute)
        content = self.content_en or self.content_ar or ''
        word_count = len(content.split())
        return max(1, round(word_count / 200))
    
    def publish(self):
        """Publish the insight"""
        self.status = 'published'
        self.published_at = datetime.utcnow()
    
    def unpublish(self):
        """Unpublish the insight"""
        self.status = 'draft'
        self.published_at = None
    
    def get_localized_title(self, lang='en'):
        """Get localized title"""
        return self.get_title(lang)
    
    def get_localized_content(self, lang='en'):
        """Get localized content"""
        return self.get_content(lang)
    
    def get_localized_excerpt(self, lang='en'):
        """Get localized excerpt"""
        return self.get_excerpt(lang)
    
    def get_localized_category(self, lang='en'):
        """Get localized category"""
        category_map = {
            'en': {
                'Technology': 'Technology',
                'Business': 'Business',
                'Education': 'Education',
                'Marketing': 'Marketing',
                'Design': 'Design'
            },
            'ar': {
                'Technology': 'التقنية',
                'Business': 'الأعمال',
                'Education': 'التعليم',
                'Marketing': 'التسويق',
                'Design': 'التصميم'
            }
        }
        return category_map.get(lang, category_map['en']).get(self.category, self.category)
    
    def get_localized_author(self, lang='en'):
        """Get localized author (same for both languages)"""
        return self.author
    
    def __repr__(self):
        return f'<Insight {self.get_title()}>'

class CourseCity(db.Model):
    """Model to store cities where courses are available"""
    __tablename__ = 'course_city'
    
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    city_name = db.Column(db.String(100), nullable=False)
    city_name_ar = db.Column(db.String(100))
    country = db.Column(db.String(100))
    country_ar = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    course = db.relationship('Course', backref='cities')
    
    def get_localized_city_name(self, lang='en'):
        """Get city name in the specified language"""
        if lang == 'ar' and self.city_name_ar:
            return self.city_name_ar
        return self.city_name
    
    def get_localized_country(self, lang='en'):
        """Get country name in the specified language"""
        if lang == 'ar' and self.country_ar:
            return self.country_ar
        return self.country
    
    def __repr__(self):
        return f'<CourseCity {self.city_name}>'

class CourseDate(db.Model):
    """Model to store multiple course dates/schedules"""
    __tablename__ = 'course_date'
    
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime)
    start_time = db.Column(db.String(10))  # HH:MM format
    end_time = db.Column(db.String(10))    # HH:MM format
    timezone = db.Column(db.String(50))
    location = db.Column(db.String(200))
    location_ar = db.Column(db.String(200))
    max_participants = db.Column(db.Integer)
    current_participants = db.Column(db.Integer, default=0)
    is_online = db.Column(db.Boolean, default=False)
    meeting_link = db.Column(db.String(500))
    status = db.Column(db.String(20), default='upcoming')  # upcoming, ongoing, completed, cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    course = db.relationship('Course', backref='dates')
    
    def get_localized_location(self, lang='en'):
        """Get location in the specified language"""
        if lang == 'ar' and self.location_ar:
            return self.location_ar
        return self.location
    
    def is_full(self):
        """Check if the course date is at full capacity"""
        if not self.max_participants:
            return False
        return self.current_participants >= self.max_participants
    
    def get_status_display(self, lang='en'):
        """Get localized status display"""
        status_map = {
            'en': {
                'upcoming': 'Upcoming',
                'ongoing': 'Ongoing',
                'completed': 'Completed',
                'cancelled': 'Cancelled'
            },
            'ar': {
                'upcoming': 'قادم',
                'ongoing': 'جاري',
                'completed': 'مكتمل',
                'cancelled': 'ملغي'
            }
        }
        return status_map.get(lang, status_map['en']).get(self.status, self.status)
    
    def __repr__(self):
        return f'<CourseDate {self.start_date}>'

class Chapter(db.Model):
    """Model to store course chapters"""
    __tablename__ = 'chapter'
    
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    title_ar = db.Column(db.String(200))
    description = db.Column(db.Text)
    description_ar = db.Column(db.Text)
    sort_order = db.Column(db.Integer, default=0)
    is_published = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    course = db.relationship('Course', backref='chapters')
    lessons = db.relationship('Lesson', backref='chapter', cascade='all, delete-orphan', order_by='Lesson.sort_order')
    
    def get_localized_title(self, lang='en'):
        """Get title in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.title_ar:
            return self.title_ar
        return self.title or ''
    
    def get_localized_description(self, lang='en'):
        """Get description in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.description_ar:
            return self.description_ar
        return self.description or ''
    
    def get_lesson_count(self):
        """Get the number of lessons in this chapter"""
        return len(self.lessons)
    
    def get_total_duration(self):
        """Get total duration of all lessons in this chapter (if duration is stored)"""
        total = 0
        for lesson in self.lessons:
            if lesson.duration:
                total += lesson.duration
        return total
    
    def __repr__(self):
        return f'<Chapter {self.title}>'

class Lesson(db.Model):
    """Model to store lessons within chapters"""
    __tablename__ = 'lesson'
    
    id = db.Column(db.Integer, primary_key=True)
    chapter_id = db.Column(db.Integer, db.ForeignKey('chapter.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    title_ar = db.Column(db.String(200))
    description = db.Column(db.Text)
    description_ar = db.Column(db.Text)
    content = db.Column(db.Text)  # Lesson content/text
    content_ar = db.Column(db.Text)  # Arabic content
    video_url = db.Column(db.String(500))  # Video URL if any
    duration = db.Column(db.Integer)  # Duration in minutes
    sort_order = db.Column(db.Integer, default=0)
    is_published = db.Column(db.Boolean, default=True)
    is_free = db.Column(db.Boolean, default=False)  # Free preview lesson
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_localized_title(self, lang='en'):
        """Get title in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.title_ar:
            return self.title_ar
        return self.title or ''
    
    def get_localized_description(self, lang='en'):
        """Get description in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.description_ar:
            return self.description_ar
        return self.description or ''
    
    def get_localized_content(self, lang='en'):
        """Get content in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.content_ar:
            return self.content_ar
        return self.content or ''
    
    def get_duration_display(self):
        """Get human readable duration"""
        if not self.duration:
            return "N/A"
        hours = self.duration // 60
        minutes = self.duration % 60
        if hours > 0:
            return f"{hours}h {minutes}m" if minutes > 0 else f"{hours}h"
        return f"{minutes}m"
    
    def __repr__(self):
        return f'<Lesson {self.title}>'

class Review(db.Model):
    """Review model for course reviews and ratings"""
    __tablename__ = 'review'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Foreign keys
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    
    # Review content
    rating = db.Column(db.Integer, nullable=False)  # 1-5 stars
    comment = db.Column(db.Text)
    comment_ar = db.Column(db.Text)  # Arabic version of comment
    
    # Metadata
    is_approved = db.Column(db.Boolean, default=True)  # For admin moderation
    helpful_count = db.Column(db.Integer, default=0)  # Number of "helpful" votes
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref=db.backref('reviews', lazy=True, cascade='all, delete-orphan'))
    course = db.relationship('Course', backref=db.backref('reviews', lazy=True, cascade='all, delete-orphan'))
    
    def __init__(self, **kwargs):
        super(Review, self).__init__(**kwargs)
        # Validate rating is between 1 and 5
        if self.rating and (self.rating < 1 or self.rating > 5):
            raise ValueError("Rating must be between 1 and 5")
    
    def get_localized_comment(self, lang='en'):
        """Get comment in the specified language, fallback to English if not available"""
        if lang == 'ar' and self.comment_ar:
            return self.comment_ar
        return self.comment or ''
    
    def get_stars_display(self):
        """Get star rating display (HTML)"""
        stars = ''
        for i in range(1, 6):
            if i <= self.rating:
                stars += '<i class="fas fa-star text-yellow-400"></i>'
            else:
                stars += '<i class="far fa-star text-gray-300"></i>'
        return stars
    
    def get_rating_percentage(self):
        """Get rating as percentage (for progress bars)"""
        return (self.rating / 5) * 100
    
    def can_be_edited_by(self, user):
        """Check if user can edit this review"""
        return user == self.user or (hasattr(user, 'is_admin') and user.is_admin)
    
    def mark_helpful(self):
        """Increment helpful count"""
        self.helpful_count += 1
        db.session.commit()
    
    def approve(self):
        """Approve the review"""
        self.is_approved = True
        db.session.commit()
    
    def unapprove(self):
        """Unapprove the review"""
        self.is_approved = False
        db.session.commit()
    
    @staticmethod
    def get_rating_distribution(course_id):
        """Get rating distribution for a course (1-5 stars)"""
        distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        reviews = Review.query.filter_by(course_id=course_id, is_approved=True).all()
        
        for review in reviews:
            distribution[review.rating] += 1
        
        return distribution
    
    @staticmethod
    def get_average_rating(course_id):
        """Get average rating for a course"""
        reviews = Review.query.filter_by(course_id=course_id, is_approved=True).all()
        if not reviews:
            return 0.0
        
        total_rating = sum(review.rating for review in reviews)
        return round(total_rating / len(reviews), 1)
    
    @staticmethod
    def get_review_count(course_id):
        """Get total number of approved reviews for a course"""
        return Review.query.filter_by(course_id=course_id, is_approved=True).count()
    
    def __repr__(self):
        return f'<Review {self.rating} stars by {self.user.username} for {self.course.title}>'
