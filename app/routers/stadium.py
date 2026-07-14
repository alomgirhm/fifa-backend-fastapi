from fastapi import APIRouter, Depends, status, HTTPException, Response
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas, oauth2, database

# রাউটার ইনিশিয়ালাইজ করা
router = APIRouter(
    prefix="/stadiums",
    tags=['Stadiums']
)

# ১. নতুন স্টেডিয়াম যুক্ত করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.StadiumOut)
def create_stadium(stadium: schemas.StadiumCreate, db: Session = Depends(database.get_db), current_user: int = Depends(oauth2.get_current_user)):
    
    # একই নামের স্টেডিয়াম অলরেডি ডাটাবেজে আছে কি না চেক করা
    existing_stadium = db.query(models.Stadium).filter(models.Stadium.name == stadium.name).first()
    if existing_stadium:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Stadium with this name already exists"
        )
        
    new_stadium = models.Stadium(**stadium.dict())
    db.add(new_stadium)
    db.commit()
    db.refresh(new_stadium)
    return new_stadium


# ২. সব স্টেডিয়ামের লিস্ট দেখা (পাবলিক - যে কেউ দেখতে পারবে)
@router.get("/", response_model=List[schemas.StadiumOut])
def get_stadiums(db: Session = Depends(database.get_db)):
    stadiums = db.query(models.Stadium).all()
    return stadiums


# ৩. নির্দিষ্ট একটি স্টেডিয়ামের ডিটেইলস বা ধারণক্ষমতা দেখা (পাবলিক)
@router.get("/{id}", response_model=schemas.StadiumOut)
def get_stadium(id: int, db: Session = Depends(database.get_db)):
    stadium = db.query(models.Stadium).filter(models.Stadium.id == id).first()
    if not stadium:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Stadium with id: {id} was not found"
        )
    return stadium


# ৪. স্টেডিয়ামের তথ্য বা ধারণক্ষমতা আপডেট করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.put("/{id}", response_model=schemas.StadiumOut)
def update_stadium(id: int, updated_stadium: schemas.StadiumCreate, db: Session = Depends(database.get_db), current_user: int = Depends(oauth2.get_current_user)):
    stadium_query = db.query(models.Stadium).filter(models.Stadium.id == id)
    stadium = stadium_query.first()
    
    if stadium is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Stadium with id: {id} does not exist"
        )
        
    stadium_query.update(updated_stadium.dict(), synchronize_session=False)
    db.commit()
    return stadium_query.first()


# ৫. স্টেডিয়াম ডিলিট করা (Cyber security বা ভুল এন্ট্রির কারণে - শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_stadium(id: int, db: Session = Depends(database.get_db), current_user: int = Depends(oauth2.get_current_user)):
    stadium_query = db.query(models.Stadium).filter(models.Stadium.id == id)
    stadium = stadium_query.first()
    
    if stadium is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Stadium with id: {id} does not exist"
        )
        
    stadium_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)