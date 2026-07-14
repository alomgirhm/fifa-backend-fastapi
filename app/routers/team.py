from fastapi import APIRouter, Depends, status, HTTPException, Response
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import models, schemas, oauth2, database

# রাউটার ইনিশিয়ালাইজ করা
router = APIRouter(
    prefix="/teams",
    tags=['Teams']
)

# ১. নতুন ফুটবল টিম তৈরি করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.TeamOut)
def create_team(team: schemas.TeamCreate, db: Session = Depends(database.get_db), current_user: int = Depends(oauth2.get_current_user)):
    
    # একই নামের টিম অলরেডি আছে কি না চেক করা
    existing_team = db.query(models.Team).filter(models.Team.name == team.name).first()
    if existing_team:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Team with this name already exists"
        )
    
    # যদি group_id পাঠানো হয়, তবে সেই গ্রুপটি আসলেই ডাটাবেজে আছে কি না চেক করা
    if team.group_id:
        group = db.query(models.Group).filter(models.Group.id == team.group_id).first()
        if not group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, 
                detail=f"Group with id: {team.group_id} does not exist"
            )

    new_team = models.Team(**team.dict())
    db.add(new_team)
    db.commit()
    db.refresh(new_team)
    return new_team


# ২. সব টিমের লিস্ট দেখা (পাবলিক - যে কেউ দেখতে পারবে)
# এখানে চাইলে নির্দিষ্ট গ্রুপের টিম ফিল্টার করার অপশনও রাখা হয়েছে (Optional)
@router.get("/", response_model=List[schemas.TeamOut])
def get_teams(db: Session = Depends(database.get_db), group_id: Optional[int] = None):
    query = db.query(models.Team)
    
    if group_id:
        query = query.filter(models.Team.group_id == group_id)
        
    teams = query.all()
    return teams


# ৩. নির্দিষ্ট একটি টিমের ডিটেইলস দেখা (পাবলিক)
@router.get("/{id}", response_model=schemas.TeamOut)
def get_team(id: int, db: Session = Depends(database.get_db)):
    team = db.query(models.Team).filter(models.Team.id == id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Team with id: {id} was not found"
        )
    return team


# ৪. টিমের তথ্য আপডেট করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.put("/{id}", response_model=schemas.TeamOut)
def update_team(id: int, updated_team: schemas.TeamCreate, db: Session = Depends(database.get_db), current_user: int = Depends(oauth2.get_current_user)):
    team_query = db.query(models.Team).filter(models.Team.id == id)
    team = team_query.first()
    
    if team is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Team with id: {id} does not exist"
        )
        
    team_query.update(updated_team.dict(), synchronize_session=False)
    db.commit()
    return team_query.first()


# ৫. টিম ডিলিট করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_team(id: int, db: Session = Depends(database.get_db), current_user: int = Depends(oauth2.get_current_user)):
    team_query = db.query(models.Team).filter(models.Team.id == id)
    team = team_query.first()
    
    if team is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Team with id: {id} does not exist"
        )
        
    team_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)