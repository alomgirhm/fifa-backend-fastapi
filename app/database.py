import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# প্রজেক্টের রুট ডিরেক্টরি থেকে .env ফাইলটি লোড করবে
load_dotenv()

# এনভায়রনমেন্ট (.env) থেকে ভ্যালুগুলো রিড করা হচ্ছে
db_username = os.getenv('DATABASE_USERNAME', 'postgres')
db_password = os.getenv('DATABASE_PASSWORD')
db_hostname = os.getenv('DATABASE_HOSTNAME', '127.0.0.1')
db_port = os.getenv('DATABASE_PORT', '5432')
db_name = os.getenv('DATABASE_NAME', 'fifa_worldcup_2026')

# ডাইনামিক কানেকশন ইউআরএল তৈরি (যা উইন্ডোজের IPv6 কনফ্লিক্ট এড়াবে)
SQLALCHEMY_DATABASE_URL = f"postgresql://{db_username}:{db_password}@{db_hostname}:{db_port}/{db_name}?host=127.0.0.1"

print("\n--- CONNECTING TO DATABASE ---")
print(f"URL: postgresql://{db_username}:***@{db_hostname}:{db_port}/{db_name}")
print("------------------------------\n")

engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# ডাটাবেজ সেশন ডিপেন্ডেন্সি
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()