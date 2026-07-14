from fastapi import APIRouter, Depends, status, HTTPException, Response
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import models, schemas, oauth2, database

router = APIRouter(
    prefix="/matches",
    tags=['Matches']
)

# ১. নতুন ম্যাচের শিডিউল তৈরি করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.MatchOut)
def create_match(match: schemas.MatchCreate, db: Session = Depends(database.get_db), current_user: int = Depends(oauth2.get_current_user)):
    
    # হোম টিম এবং অ্যাওয়ে টিম একই কি না চেক করা
    if match.home_team_id == match.away_team_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Home team and Away team cannot be the same"
        )
    
    # টিম দুটি আসলেই ডাটাবেজে আছে কি না তা যাচাই করা
    home_team = db.query(models.Team).filter(models.Team.id == match.home_team_id).first()
    away_team = db.query(models.Team).filter(models.Team.id == match.away_team_id).first()
    
    if not home_team or not away_team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="One or both teams do not exist"
        )
        
    # স্টেডিয়াম আইডি দেওয়া হলে তা চেক করা
    if match.stadium_id:
        stadium = db.query(models.Stadium).filter(models.Stadium.id == match.stadium_id).first()
        if not stadium:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Stadium with id: {match.stadium_id} does not exist"
            )

    new_match = models.Match(**match.dict())
    db.add(new_match)
    db.commit()
    db.refresh(new_match)
    return new_match


# ২. সব ম্যাচের লিস্ট দেখা (পাবলিক - ফিল্টারিং অপশনসহ)
# ইউজার চাইলে নির্দিষ্ট স্ট্যাটাস (যেমন: live, finished) দিয়ে ম্যাচ ফিল্টার করতে পারবে
@router.get("/", response_model=List[schemas.MatchOut])
def get_matches(db: Session = Depends(database.get_db), status: Optional[str] = None):
    query = db.query(models.Match)
    
    if status:
        query = query.filter(models.Match.status == status)
        
    matches = query.all()
    return matches


# ৩. নির্দিষ্ট একটি ম্যাচের ডিটেইলস ও লাইভ স্কোর দেখা (পাবলিক)
@router.get("/{id}", response_model=schemas.MatchOut)
def get_match(id: int, db: Session = Depends(database.get_db)):
    match = db.query(models.Match).filter(models.Match.id == id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Match with id: {id} was not found"
        )
    return match


# ৪. ম্যাচের তথ্য এবং লাইভ স্কোর আপডেট করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.put("/{id}", response_model=schemas.MatchOut)
def update_match(id: int, updated_match: schemas.MatchCreate, db: Session = Depends(database.get_db), current_user: int = Depends(oauth2.get_current_user)):
    match_query = db.query(models.Match).filter(models.Match.id == id)
    match = match_query.first()
    
    if match is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Match with id: {id} does not exist"
        )
        
    match_query.update(updated_match.dict(), synchronize_session=False)
    db.commit()
    return match_query.first()


# ৫. ম্যাচ শিডিউল ডিলিট করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_match(id: int, db: Session = Depends(database.get_db), current_user: int = Depends(oauth2.get_current_user)):
    match_query = db.query(models.Match).filter(models.Match.id == id)
    match = match_query.first()
    
    if match is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Match with id: {id} does not exist"
        )
        
    match_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)