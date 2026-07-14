from fastapi import APIRouter, Depends, status, HTTPException, Response
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import models, schemas, oauth2, database

router = APIRouter(
    prefix="/news",
    tags=['News']
)

# ১. নতুন নিউজ বা নোটিশ পোস্ট করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.NewsOut)
def create_news(news: schemas.NewsCreate, db: Session = Depends(database.get_db), current_user: models.Admin = Depends(oauth2.get_current_user)):
    
    # বর্তমান লগইন থাকা অ্যাডমিনের আইডি (current_user.id) দিয়ে নিউজ তৈরি করা
    new_news = models.News(admin_id=current_user.id, **news.dict())
    db.add(new_news)
    db.commit()
    db.refresh(new_news)
    return new_news


# ২. সব নিউজের লিস্ট দেখা (পাবলিক - ফিল্টারিং অপশনসহ)
# ইউজার চাইলে শুধু পাবলিশড হওয়া নিউজ ফিল্টার করে দেখতে পারবে
@router.get("/", response_model=List[schemas.NewsOut])
def get_news(db: Session = Depends(database.get_db), limit: int = 10, skip: int = 0, search: Optional[str] = ""):
    
    # সার্চ ফিল্টার এবং লেটেস্ট নিউজ সবার উপরে দেখানোর লজিক (Order by created_at desc)
    news_list = db.query(models.News).filter(models.News.title.contains(search)).order_by(
        models.News.created_at.desc()).limit(limit).offset(skip).all()
    return news_list


# ৩. নির্দিষ্ট একটি নিউজের ডিটেইলস পড়া (পাবলিক)
@router.get("/{id}", response_model=schemas.NewsOut)
def get_single_news(id: int, db: Session = Depends(database.get_db)):
    news = db.query(models.News).filter(models.News.id == id).first()
    if not news:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"News article with id: {id} was not found"
        )
    return news


# ৪. নিউজের তথ্য এডিট বা আপডেট করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.put("/{id}", response_model=schemas.NewsOut)
def update_news(id: int, updated_news: schemas.NewsCreate, db: Session = Depends(database.get_db), current_user: models.Admin = Depends(oauth2.get_current_user)):
    news_query = db.query(models.News).filter(models.News.id == id)
    news = news_query.first()
    
    if news is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"News article with id: {id} does not exist"
        )
        
    news_query.update(updated_news.dict(), synchronize_session=False)
    db.commit()
    return news_query.first()


# ৫. নিউজ ডিলিট করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_news(id: int, db: Session = Depends(database.get_db), current_user: models.Admin = Depends(oauth2.get_current_user)):
    news_query = db.query(models.News).filter(models.News.id == id)
    news = news_query.first()
    
    if news is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"News article with id: {id} does not exist"
        )
        
    news_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)