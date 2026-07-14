from fastapi import APIRouter, Depends, status, HTTPException, Response
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from .. import database, schemas, models, utils, oauth2

# রাউটার ইনিশিয়ালাইজ করা এবং ট্যাগ যুক্ত করা (FastAPI Swagger UI-তে সুন্দরভাবে দেখানোর জন্য)
router = APIRouter(tags=['Authentication'])


@router.post('/login', response_model=schemas.Token)
def login(user_credentials: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):
    """
    অ্যাডমিন লগইন রুট। 
    এটি OAuth2PasswordRequestForm ব্যবহার করে ইউজারনেম (ইমেইল) এবং পাসওয়ার্ড রিসিভ করে।
    """
    # ডাটাবেজে এই ইমেইলের কোনো অ্যাডমিন আছে কি না তা চেক করা
    # OAuth2PasswordRequestForm ইমেইলকে 'username' ফিল্ডে পাঠায়
    admin = db.query(models.Admin).filter(
        models.Admin.email == user_credentials.username).first()

    if not admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Invalid Credentials"
        )

    # পাসওয়ার্ড ভেরিফাই করা (utils.py থেকে verify ফাংশন ব্যবহার করে)
    if not utils.verify(user_credentials.password, admin.password):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Invalid Credentials"
        )

    # লগইন সফল হলে JWT টোকেন তৈরি করা (oauth2.py থেকে ফাংশন কল করা)
    access_token = oauth2.create_access_token(data={"user_id": admin.id})

    # টোকেন রেসপন্স পাঠানো
    return {"access_token": access_token, "token_type": "bearer"}