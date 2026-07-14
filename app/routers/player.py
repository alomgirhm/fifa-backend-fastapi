from fastapi import APIRouter, Depends, status, HTTPException, Response
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import models, schemas, oauth2, database

# রাуটার ইনিশিয়ালাইজ করা
router = APIRouter(
    prefix="/players",
    tags=['Players']
)

# ১. নতুন খেলোয়াড় বা প্লেয়ার যুক্ত করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.PlayerOut)
def create_player(player: schemas.PlayerCreate, db: Session = Depends(database.get_db), current_user: int = Depends(oauth2.get_current_user)):
    
    # যে team_id দেওয়া হয়েছে, সেই টিমটি আসলেই ডাটাবেজে আছে কি না চেক করা
    team = db.query(models.Team).filter(models.Team.id == player.team_id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Team with id: {player.team_id} does not exist"
        )
        
    new_player = models.Player(**player.dict())
    db.add(new_player)
    db.commit()
    db.refresh(new_player)
    return new_player


# ২. সব প্লেয়ারের লিস্ট দেখা (পাবলিক - যে কেউ দেখতে পারবে)
# এখানে চাইলে নির্দিষ্ট টিমের আইডি (team_id) দিয়েও ফিল্টার করে প্লেয়ার খোঁজা যাবে
@router.get("/", response_model=List[schemas.PlayerOut])
def get_players(db: Session = Depends(database.get_db), team_id: Optional[int] = None):
    query = db.query(models.Player)
    
    if team_id:
        query = query.filter(models.Player.team_id == team_id)
        
    players = query.all()
    return players


# ৩. নির্দিষ্ট একটি প্লেয়ারের ডিটেইলস দেখা (পাবলিক)
@router.get("/{id}", response_model=schemas.PlayerOut)
def get_player(id: int, db: Session = Depends(database.get_db)):
    player = db.query(models.Player).filter(models.Player.id == id).first()
    if not player:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Player with id: {id} was not found"
        )
    return player


# ৪. প্লেয়ারের তথ্য আপডেট করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.put("/{id}", response_model=schemas.PlayerOut)
def update_player(id: int, updated_player: schemas.PlayerCreate, db: Session = Depends(database.get_db), current_user: int = Depends(oauth2.get_current_user)):
    player_query = db.query(models.Player).filter(models.Player.id == id)
    player = player_query.first()
    
    if player is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Player with id: {id} does not exist"
        )
        
    # আপডেট করার সময় নতুন team_id সঠিক কি না তাও চেক করা
    team = db.query(models.Team).filter(models.Team.id == updated_player.team_id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Team with id: {updated_player.team_id} does not exist"
        )

    player_query.update(updated_player.dict(), synchronize_session=False)
    db.commit()
    return player_query.first()


# ৫. প্লেয়ার ডিলিট করা (শুধুমাত্র লগইন করা অ্যাডমিন পারবে)
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_player(id: int, db: Session = Depends(database.get_db), current_user: int = Depends(oauth2.get_current_user)):
    player_query = db.query(models.Player).filter(models.Player.id == id)
    player = player_query.first()
    
    if player is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Player with id: {id} does not exist"
        )
        
    player_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)