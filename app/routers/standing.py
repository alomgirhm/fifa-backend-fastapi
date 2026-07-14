from fastapi import APIRouter, Depends, status, HTTPException, Response
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import models, schemas, oauth2, database

router = APIRouter(
    prefix="/standings",
    tags=['Standings']
)

# ১. পয়েন্ট টেবিলে নতুন এন্ট্রি বা রেকর্ড যোগ করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.StandingOut)
def create_standing(standing: schemas.StandingCreate, db: Session = Depends(database.get_db), current_user: int = Depends(oauth2.get_current_user)):
    
    # গ্রুপ এবং টিম ডাটাবেজে এক্সিস্ট করে কি না চেক করা
    group = db.query(models.Group).filter(models.Group.id == standing.group_id).first()
    team = db.query(models.Team).filter(models.Team.id == standing.team_id).first()
    
    if not group or not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group or Team does not exist"
        )
        
    # এই টিমের জন্য অলরেডি এই গ্রুপে কোনো স্ট্যান্ডিং এন্ট্রি আছে কি না চেক করা
    existing_standing = db.query(models.Standing).filter(
        models.Standing.group_id == standing.group_id, 
        models.Standing.team_id == standing.team_id
    ).first()
    
    if existing_standing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Standing record for this team in this group already exists"
        )

    new_standing = models.Standing(**standing.dict())
    db.add(new_standing)
    db.commit()
    db.refresh(new_standing)
    return new_standing


# ২. সম্পূর্ণ পয়েন্ট টেবিল দেখা (পাবলিক - গ্রুপ আইডি দিয়ে ফিল্টার করার অপশনসহ)
# ইউজার চাইলে নির্দিষ্ট কোনো গ্রুপের পয়েন্ট টেবিল ফিল্টার করে দেখতে পারবে (যেমন: ?group_id=1)
@router.get("/", response_model=List[schemas.StandingOut])
def get_standings(db: Session = Depends(database.get_db), group_id: Optional[int] = None):
    query = db.query(models.Standing)
    
    if group_id:
        query = query.filter(models.Standing.group_id == group_id)
        
    # পয়েন্ট টেবিল সাধারণত পয়েন্টের উপর ভিত্তি করে বড় থেকে ছোট (Descending Order) সাজানো হয়
    standings = query.order_by(models.Standing.points.desc()).all()
    return standings


# ৩. নির্দিষ্ট কোনো টিমের স্ট্যান্ডিং স্ট্যাটাস আপডেট করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
# ম্যাচ শেষ হওয়ার পর ম্যানুয়ালি বা অটোমেটিক পয়েন্ট আপডেট করতে এটি ব্যবহৃত হবে
@router.put("/{id}", response_model=schemas.StandingOut)
def update_standing(id: int, updated_standing: schemas.StandingCreate, db: Session = Depends(database.get_db), current_user: int = Depends(oauth2.get_current_user)):
    standing_query = db.query(models.Standing).filter(models.Standing.id == id)
    standing = standing_query.first()
    
    if standing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Standing record with id: {id} does not exist"
        )
        
    standing_query.update(updated_standing.dict(), synchronize_session=False)
    db.commit()
    return standing_query.first()


# ৪. স্ট্যান্ডিং এন্ট্রি ডিলিট করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_standing(id: int, db: Session = Depends(database.get_db), current_user: int = Depends(oauth2.get_current_user)):
    standing_query = db.query(models.Standing).filter(models.Standing.id == id)
    standing = standing_query.first()
    
    if standing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Standing record with id: {id} does not exist"
        )
        
    standing_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)