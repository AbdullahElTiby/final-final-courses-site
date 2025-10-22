# Vibe Coding - E-learning Platform

A modern, responsive e-learning platform built with Flask, SQLAlchemy, and TailwindCSS for browsing and purchasing coding courses.

## Features

- 🎓 **Course Browsing**: Browse and filter through a variety of coding courses
- 💳 **Purchase System**: Complete checkout flow with payment simulation
- 📱 **Responsive Design**: Mobile-first design that works on all devices
- 🎨 **Modern UI**: Dark theme with neon accents and smooth animations
- 🔍 **Course Details**: Detailed course pages with curriculum and features
- 📊 **LMS Integration**: Subscription page for Learning Management System

## Tech Stack

- **Backend**: Flask (Python 3)
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: HTML + TailwindCSS + Vanilla JavaScript
- **Templating**: Jinja2
- **Animations**: CSS transitions and JavaScript effects

## Project Structure

```
vibe_coding/
├── app.py                 # Main Flask application
├── models.py              # SQLAlchemy models
├── seed_data.py           # Database seeding script
├── requirements.txt       # Python dependencies
├── routes/
│   ├── __init__.py
│   ├── main_routes.py     # Home and subscribe routes
│   └── course_routes.py   # Course-related routes
├── static/
│   ├── css/
│   │   └── custom.css     # Custom styles
│   ├── js/
│   │   └── main.js        # JavaScript interactions
│   └── images/            # Course images
└── templates/
    ├── layout.html        # Base template
    ├── home.html          # Home page
    ├── courses.html       # Course listing
    ├── course_detail.html # Individual course page
    ├── subscribe.html     # LMS subscription
    └── buy.html           # Checkout page
```

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd vibe_coding
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the database**:
   ```bash
   python seed_data.py
   ```

5. **Run the application**:
   ```bash
   python app.py
   ```

6. **Open your browser** and navigate to `http://localhost:5000`

## Available Routes

- `/` - Home page with hero section and course preview
- `/courses` - List all available courses
- `/course/<id>` - Detailed course page
- `/subscribe` - LMS subscription information
- `/buy/<id>` - Course checkout page

## Database Schema

The application uses a simple `Course` model with the following fields:

- `id` - Primary key
- `title` - Course title
- `description` - Course description
- `price` - Course price
- `category` - Course category
- `image_url` - Course image URL
- `created_at` - Creation timestamp

## Sample Courses

The database comes pre-seeded with 8 sample courses:

1. Full Stack Web Development - $89.99
2. Python for Beginners - $69.99
3. AI Fundamentals - $99.99
4. Flutter Mobile Apps - $79.99
5. React Advanced Patterns - $94.99
6. Data Science with Python - $109.99
7. DevOps with Docker & Kubernetes - $119.99
8. Blockchain Development - $129.99

## Features Implemented

### Frontend
- ✅ Responsive grid layout for courses
- ✅ Dark theme with neon blue/purple accents
- ✅ Smooth animations and transitions
- ✅ Card hover effects with tilt
- ✅ Mobile navigation menu
- ✅ Form validation
- ✅ Loading states and notifications

### Backend
- ✅ Flask application with Blueprints
- ✅ SQLAlchemy database integration
- ✅ Dynamic template rendering
- ✅ Course CRUD operations
- ✅ Database seeding

### Pages
- ✅ Home page with hero section
- ✅ Course listing with filtering
- ✅ Course detail pages
- ✅ Subscription pricing page
- ✅ Checkout simulation

## Customization

### Adding New Courses

You can add new courses by modifying the `seed_data.py` file:

```python
{
    'title': 'Your New Course',
    'description': 'Course description here...',
    'price': 99.99,
    'category': 'Category Name',
    'image_url': 'https://example.com/image.jpg'
}
```

### Styling

- Custom styles are in `static/css/custom.css`
- TailwindCSS is loaded via CDN in the base template
- CSS variables are defined for easy theme customization

### JavaScript

- Main interactions are in `static/js/main.js`
- Includes scroll animations, form validation, and UI effects
- Uses modern ES6+ features

## Deployment

For production deployment:

1. Set environment variables:
   ```bash
   export FLASK_ENV=production
   export SECRET_KEY=your-secret-key
   ```

2. Use a production WSGI server like Gunicorn:
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:8000 app:app
   ```

3. Configure a reverse proxy (nginx/Apache) if needed

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the [MIT License](LICENSE).

## Support

For questions or support, please open an issue in the repository.

---

**Built with ❤️ for the coding community**