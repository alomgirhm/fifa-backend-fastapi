from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Date
from sqlalchemy.orm import relationship
from sqlalchemy.sql.expression import text
from sqlalchemy.sql.sqltypes import TIMESTAMP

from .database import Base


class Team(Base):
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True, nullable=False)
    name = Column(String, nullable=False, unique=True)
    country = Column(String, nullable=False)
    group_id = Column(Integer, ForeignKey(
        "groups.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(TIMESTAMP(timezone=True),
                        nullable=False, server_default=text('now()'))

    group = relationship("Group")


class Player(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True, nullable=False)
    name = Column(String, nullable=False)
    position = Column(String, nullable=False)
    jersey_number = Column(Integer, nullable=False)
    team_id = Column(Integer, ForeignKey(
        "teams.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(TIMESTAMP(timezone=True),
                        nullable=False, server_default=text('now()'))

    team = relationship("Team")


class Stadium(Base):
    __tablename__ = "stadiums"

    id = Column(Integer, primary_key=True, nullable=False)
    name = Column(String, nullable=False, unique=True)
    city = Column(String, nullable=False)
    capacity = Column(Integer, nullable=False)
    created_at = Column(TIMESTAMP(timezone=True),
                        nullable=False, server_default=text('now()'))


class Group(Base):
    __tablename__ = "groups"

    id = Column(Integer, primary_key=True, nullable=False)
    name = Column(String, nullable=False, unique=True)
    created_at = Column(TIMESTAMP(timezone=True),
                        nullable=False, server_default=text('now()'))


class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, nullable=False)
    home_team_id = Column(Integer, ForeignKey(
        "teams.id", ondelete="CASCADE"), nullable=False)
    away_team_id = Column(Integer, ForeignKey(
        "teams.id", ondelete="CASCADE"), nullable=False)
    stadium_id = Column(Integer, ForeignKey(
        "stadiums.id", ondelete="SET NULL"), nullable=True)
    match_date = Column(Date, nullable=False)
    home_score = Column(Integer, nullable=True)
    away_score = Column(Integer, nullable=True)
    status = Column(String, server_default='scheduled', nullable=False)
    created_at = Column(TIMESTAMP(timezone=True),
                        nullable=False, server_default=text('now()'))

    home_team = relationship("Team", foreign_keys=[home_team_id])
    away_team = relationship("Team", foreign_keys=[away_team_id])
    stadium = relationship("Stadium")


class Standing(Base):
    __tablename__ = "standings"

    id = Column(Integer, primary_key=True, nullable=False)
    group_id = Column(Integer, ForeignKey(
        "groups.id", ondelete="CASCADE"), nullable=False)
    team_id = Column(Integer, ForeignKey(
        "teams.id", ondelete="CASCADE"), nullable=False)
    played = Column(Integer, server_default='0', nullable=False)
    won = Column(Integer, server_default='0', nullable=False)
    drawn = Column(Integer, server_default='0', nullable=False)
    lost = Column(Integer, server_default='0', nullable=False)
    points = Column(Integer, server_default='0', nullable=False)

    group = relationship("Group")
    team = relationship("Team")


class News(Base):
    __tablename__ = "news"

    id = Column(Integer, primary_key=True, nullable=False)
    title = Column(String, nullable=False)
    content = Column(String, nullable=False)
    published = Column(Boolean, server_default='TRUE', nullable=False)
    created_at = Column(TIMESTAMP(timezone=True),
                        nullable=False, server_default=text('now()'))
    admin_id = Column(Integer, ForeignKey(
        "admins.id", ondelete="CASCADE"), nullable=False)

    admin = relationship("Admin")


class Admin(Base):
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, nullable=False)
    email = Column(String, nullable=False, unique=True)
    password = Column(String, nullable=False)
    created_at = Column(TIMESTAMP(timezone=True),
                        nullable=False, server_default=text('now()'))