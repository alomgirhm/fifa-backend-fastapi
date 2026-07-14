from fastapi import FastAPI
from .database import engine
from .config import settings
from .routers import auth, group, team, player, stadium, match, standing, news

# ডেবিল ট্র্যাকিং প্রিন্ট (আপনার আগের কোড অনুযায়ী রাখা হলো)
print("DEBUG — Database name:", settings.database_name)
print("DEBUG — Database port:", settings.database_port)
print("DEBUG — Database username:", settings.database_username)

app = FastAPI(title="FIFA World Cup 2026 API")

# ==========================================
# ROUTERS INCLUSION (সব রাউটার কানেক্ট করা হলো)
# ==========================================
app.include_router(auth.router)
app.include_router(group.router)
app.include_router(team.router)
app.include_router(player.router)
app.include_router(stadium.router)
app.include_router(match.router)
app.include_router(standing.router)
app.include_router(news.router)


@app.get("/")
def root():
    return {"message": "FIFA World Cup 2026 API is running"}