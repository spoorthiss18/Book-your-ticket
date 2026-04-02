import os
from werkzeug.security import generate_password_hash
from app import app, db
from models import User, Movie, Theatre, Show

def init_database():
    with app.app_context():
        # Clean current DB
        db.drop_all()
        db.create_all()

        print("Database initialized.")

        # Add Admin User
        admin_pass = generate_password_hash("admin")
        admin_user = User(username="admin", password_hash=admin_pass, is_admin=True)
        db.session.add(admin_user)

        # Add Regular User
        user_pass = generate_password_hash("user")
        reg_user = User(username="user", password_hash=user_pass, is_admin=False)
        db.session.add(reg_user)

        # Add Movies
        m1 = Movie(
            title="Inception",
            description="A thief who steals corporate secrets through the use of dream-sharing technology is given the inverse task of planting an idea into the mind of a C.E.O.",
            duration=148,
            image_url="https://images.unsplash.com/photo-1536440136628-849c177e76a1?q=80&w=600&auto=format&fit=crop"
        )
        m2 = Movie(
            title="Interstellar",
            description="A team of explorers travel through a wormhole in space in an attempt to ensure humanity's survival.",
            duration=169,
            image_url="https://images.unsplash.com/photo-1419242902214-272b3f66ee7a?q=80&w=600&auto=format&fit=crop"
        )
        m3 = Movie(
            title="The Dark Knight",
            description="When the menace known as the Joker wreaks havoc and chaos on the people of Gotham, Batman must accept one of the greatest psychological and physical tests of his ability to fight injustice.",
            duration=152,
            image_url="https://images.unsplash.com/photo-1509347528160-9a9e33742cdb?q=80&w=600&auto=format&fit=crop"
        )
        
        db.session.add_all([m1, m2, m3])
        db.session.commit() # Commit to get IDs

        # Add Theatres
        t1 = Theatre(name="Cineplex IMAX", location="Downtown 5th Ave")
        t2 = Theatre(name="Starlight Cinema", location="Westside Mall")
        
        db.session.add_all([t1, t2])
        db.session.commit()

        # Add Shows
        s1 = Show(movie_id=m1.id, theatre_id=t1.id, start_time="2026-05-15 18:00", price=15.00)
        s2 = Show(movie_id=m1.id, theatre_id=t2.id, start_time="2026-05-15 21:00", price=12.50)
        s3 = Show(movie_id=m2.id, theatre_id=t1.id, start_time="2026-05-16 19:30", price=18.00)
        s4 = Show(movie_id=m3.id, theatre_id=t2.id, start_time="2026-05-16 20:00", price=14.00)

        db.session.add_all([s1, s2, s3, s4])
        db.session.commit()

        print("Sample data added successfully!")
        print("Admin user -> Username: admin, Password: admin")
        print("Regular user -> Username: user, Password: user")

if __name__ == "__main__":
    init_database()
