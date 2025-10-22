from flask import Flask
from flask_login import LoginManager
from database import init_database, db

# Import blueprints
from routes.main_routes import main_bp
from routes.course_routes import course_bp
from routes.admin_routes import admin_bp

def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config['SECRET_KEY'] = 'supersecretkey'
    app.config['UPLOAD_FOLDER'] = 'static/uploads'

    # Initialize database
    init_database(app)

    # Setup Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'admin.admin_login'
    
    @login_manager.user_loader
    def load_user(user_id):
        from models import User
        return db.session.get(User, int(user_id))

    # Register blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(course_bp)
    app.register_blueprint(admin_bp)

    # Debug check — print all routes
    with app.app_context():
        print("Registered routes:")
        for rule in app.url_map.iter_rules():
            print(rule)

    return app









if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5001)