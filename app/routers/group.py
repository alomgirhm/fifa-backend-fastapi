from fastapi import APIRouter, Depends, status, HTTPException, Response
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas, oauth2, database

# রাউটার ইনিশিয়ালাইজ করা
router = APIRouter(
    prefix="/groups",
    tags=['Groups']
)

# ১. নতুন গ্রুপ তৈরি করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.GroupOut)
def create_group(group: schemas.GroupCreate, db: Session = Depends(database.get_db), current_user: int = Depends(oauth2.get_current_user)):
    
    # গ্রুপটি আগে থেকেই আছে কি না তা চেক করা
    existing_group = db.query(models.Group).filter(models.Group.name == group.name).first()
    if existing_group:
        raise HTTPException(status_code=400, detail="Group already exists")
        
    new_group = models.Group(**group.dict())
    db.add(new_group)
    db.commit()
    db.refresh(new_group)
    return new_group


# ২. সব গ্রুপের লিস্ট দেখা (পাবলিক - যে কেউ দেখতে পারবে)
@router.get("/", response_model=List[schemas.GroupOut])
def get_groups(db: Session = Depends(database.get_db)):
    groups = db.query(models.Group).all()
    return groups


# ৩. নির্দিষ্ট একটি গ্রুপের ডিটেইলস দেখা (পাবলিক)
@router.get("/{id}", response_model=schemas.GroupOut)
def get_group(id: int, db: Session = Depends(database.get_db)):
    group = db.query(models.Group).filter(models.Group.id == id).first()
    if not group:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Group with id: {id} was not found")
    return group


# ৪. গ্রুপ ডিলিট করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_group(id: int, db: Session = Depends(database.get_db), current_user: int = Depends(oauth2.get_current_user)):
    group_query = db.query(models.Group).filter(models.Group.id == id)
    group = group_query.first()
    
    if group is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Group with id: {id} does not exist")
        
    group_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)