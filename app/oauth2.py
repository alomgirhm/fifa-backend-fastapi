from jose import JWTError, jwt
from datetime import datetime, timedelta
from . import schemas, database, models
from fastapi import Depends, status, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from .config import settings

# লগইন ইউজার টোকেন পাঠানোর জন্য FastAPI এর ডিপেন্ডেন্সি রুট ডিফাইন করা হচ্ছে
oauth2_scheme = OAuth2PasswordBearer(tokenUrl='login')

# config.py থেকে সিক্রেট কনফিগারেশন ভ্যালুগুলো অ্যাসাইন করা হচ্ছে
SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes


def create_access_token(data: dict):
    """
    লগইন সফল হলে একটি নির্দিষ্ট মেয়াদের জন্য JWT সিকিউর টোকেন তৈরি করবে।
    """
    to_encode = data.copy()

    # টোকেনের এক্সপায়ার বা মেয়াদের টাইম সেট করা
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})

    # টোকেন এনকোড বা জেনারেট করা
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt


def verify_access_token(token: str, credentials_exception):
    """
    ইউজারের পাঠানো টোকেনটি সঠিক এবং ভ্যালিড কি না তা যাচাই করবে।
    """
    try:
        # টোকেন ডিকোড করা
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        id: str = payload.get("user_id")
        
        if id is None:
            raise credentials_exception
            
        token_data = schemas.TokenData(id=id)
    except JWTError:
        raise credentials_exception

    return token_data


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(database.get_db)):
    """
    যেকোনো সুরক্ষিত এপিআই রুটে এই ফাংশনটি ডিপেন্ডেন্সি হিসেবে ব্যবহার করলে 
    এটি স্বয়ংক্রিয়ভাবে বর্তমান লগইন থাকা অ্যাডমিনের তথ্য ডাটাবেজ থেকে খুঁজে বের করবে।
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,  # এখানে HTTP_401 হবে
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # টোকেন ভেরিফাই করে আইডি বের করা
    token_res = verify_access_token(token, credentials_exception)

    # ডাটাবেজ থেকে সেই অ্যাডমিনকে খুঁজে বের করা
    user = db.query(models.Admin).filter(models.Admin.id == token_res.id).first()

    if user is None:
        raise credentials_exception

    return user