import os
from flask_sqlalchemy import SQLAlchemy

# Create a single SQLAlchemy instance that can be shared across apps
db = SQLAlchemy()

def init_database(app):
    """Initialize the database with the Flask app"""
    # Use absolute path to ensure both apps use the same database
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize the database with the app
    db.init_app(app)
    
    print(f"Database initialized: {db_path}")
    
    return db