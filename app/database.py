import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# এটি প্রজেক্টের রুট ডিরেক্টরি থেকে একদম ফোর্সফুলি .env ফাইলটি লোড করবে
load_dotenv()

# সরাসরি ওএস এনভায়রনমেন্ট থেকে ভ্যালুগুলো নিয়ে ইউআরএল তৈরি
SQLALCHEMY_DATABASE_URL = (
    f"postgresql://{os.getenv('DATABASE_USERNAME')}:{os.getenv('DATABASE_PASSWORD')}"
    f"@{os.getenv('DATABASE_HOSTNAME')}:{os.getenv('DATABASE_PORT')}/{os.getenv('DATABASE_NAME')}"
)

# জাস্ট কনফার্ম হওয়ার জন্য টার্মিনালে ইউআরএলটি প্রিন্ট করে দেখা
print("\n--- CONNECTING TO DATABASE ---")
print(f"URL: postgresql://{os.getenv('DATABASE_USERNAME')}:***@{os.getenv('DATABASE_HOSTNAME')}:{os.getenv('DATABASE_PORT')}/{os.getenv('DATABASE_NAME')}")
print("------------------------------\n")

engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()