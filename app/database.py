import os
from datetime import datetime, timedelta
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, BigInteger
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///data/newsletter.db")

# If the URL is sqlite:///data/newsletter.db, ensure the directory exists
if DATABASE_URL.startswith("sqlite:///"):
    db_path = DATABASE_URL.replace("sqlite:///", "")
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    chat_id = Column(BigInteger, unique=True, index=True, nullable=False)
    college = Column(String, nullable=False)
    program = Column(String, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=False)
    event_date = Column(DateTime, nullable=False)

class Course(Base):
    __tablename__ = "courses"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    reminder = Column(String, nullable=False)
    due_date = Column(DateTime, nullable=False)

class DiningSpecial(Base):
    __tablename__ = "dining_specials"
    id = Column(Integer, primary_key=True, index=True)
    location = Column(String, nullable=False)
    meal = Column(String, nullable=False)
    special_description = Column(String, nullable=False)
    date = Column(DateTime, nullable=False)

def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    # Check and seed events
    if db.query(Event).count() == 0:
        now = datetime.now()
        events = [
            Event(name="Career Fair 2026", description="Annual university career fair in the main hall.", event_date=now + timedelta(days=2)),
            Event(name="AI Seminar", description="Guest lecture on large language models.", event_date=now + timedelta(days=3)),
            Event(name="Spring Concert", description="Live music event featuring local bands.", event_date=now + timedelta(days=4)),
            Event(name="Hackathon Kickoff", description="24-hour coding competition starts.", event_date=now + timedelta(days=5)),
            Event(name="Alumni Networking", description="Connect with successful alumni from your program.", event_date=now + timedelta(days=6)),
        ]
        db.add_all(events)
        
    # Check and seed courses
    if db.query(Course).count() == 0:
        now = datetime.now()
        courses = [
            Course(name="CS101 Intro to Programming", reminder="Midterm exam coming up.", due_date=now + timedelta(days=3)),
            Course(name="CS202 Data Structures", reminder="Assignment 3 is due on Friday.", due_date=now + timedelta(days=4)),
            Course(name="ENG301 Technical Writing", reminder="Draft proposal submission.", due_date=now + timedelta(days=5)),
            Course(name="MATH205 Linear Algebra", reminder="Weekly quiz in class.", due_date=now + timedelta(days=2)),
            Course(name="PHYS101 Physics I", reminder="Lab report submission.", due_date=now + timedelta(days=1)),
        ]
        db.add_all(courses)
        
    # Check and seed dining specials
    if db.query(DiningSpecial).count() == 0:
        now = datetime.now()
        specials = [
            DiningSpecial(location="Main Dining Hall", meal="Lunch", special_description="Taco Tuesday! Build your own tacos.", date=now),
            DiningSpecial(location="Campus Cafe", meal="Breakfast", special_description="Discounted avocado toast and lattes.", date=now + timedelta(days=1)),
            DiningSpecial(location="Student Union Food Court", meal="Dinner", special_description="Sushi Night featuring half-price rolls.", date=now + timedelta(days=2)),
            DiningSpecial(location="Main Dining Hall", meal="Dinner", special_description="Steak and Potatoes Special.", date=now + timedelta(days=3)),
            DiningSpecial(location="Campus Cafe", meal="Lunch", special_description="Artisan Sandwiches and Soups.", date=now + timedelta(days=4)),
        ]
        db.add_all(specials)
        
    db.commit()
    db.close()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
