from pydantic import BaseModel, EmailStr
from datetime import date, datetime
from typing import Optional

# ==========================================
# 1. ADMIN & AUTH SCHEMAS
# ==========================================
class AdminCreate(BaseModel):
    email: EmailStr
    password: str

class AdminOut(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[int] = None

# ==========================================
# 2. GROUP SCHEMAS
# ==========================================
class GroupBase(BaseModel):
    name: str

class GroupCreate(GroupBase):
    pass

class GroupOut(GroupBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# 3. TEAM SCHEMAS
# ==========================================
class TeamBase(BaseModel):
    name: str
    country: str
    group_id: Optional[int] = None

class TeamCreate(TeamBase):
    pass

class TeamOut(TeamBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# 4. PLAYER SCHEMAS
# ==========================================
class PlayerBase(BaseModel):
    name: str
    position: str
    jersey_number: int
    team_id: int

class PlayerCreate(PlayerBase):
    pass

class PlayerOut(PlayerBase):
    id: int
    created_at: datetime
    team: TeamOut  # প্লেয়ারের সাথে টিমের ডিটেইলসও রেসপন্সে দেখাবে

    class Config:
        from_attributes = True

# ==========================================
# 5. STADIUM SCHEMAS
# ==========================================
class StadiumBase(BaseModel):
    name: str
    city: str
    capacity: int

class StadiumCreate(StadiumBase):
    pass

class StadiumOut(StadiumBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# 6. MATCH SCHEMAS
# ==========================================
class MatchBase(BaseModel):
    home_team_id: int
    away_team_id: int
    stadium_id: Optional[int] = None
    match_date: date
    home_score: Optional[int] = None
    away_score: Optional[int] = None
    status: Optional[str] = "scheduled"

class MatchCreate(MatchBase):
    pass

class MatchOut(MatchBase):
    id: int
    created_at: datetime
    home_team: TeamOut
    away_team: TeamOut
    stadium: Optional[StadiumOut] = None

    class Config:
        from_attributes = True

# ==========================================
# 7. STANDING (পয়েন্ট টেবিল) SCHEMAS
# ==========================================
class StandingBase(BaseModel):
    group_id: int
    team_id: int
    played: Optional[int] = 0
    won: Optional[int] = 0
    drawn: Optional[int] = 0
    lost: Optional[int] = 0
    points: Optional[int] = 0

class StandingCreate(StandingBase):
    pass

class StandingOut(StandingBase):
    id: int
    group: GroupOut
    team: TeamOut

    class Config:
        from_attributes = True

# ==========================================
# 8. NEWS SCHEMAS
# ==========================================
class NewsBase(BaseModel):
    title: str
    content: str
    published: Optional[bool] = True

class NewsCreate(NewsBase):
    pass

class NewsOut(NewsBase):
    id: int
    created_at: datetime
    admin_id: int

    class Config:
        from_attributes = True