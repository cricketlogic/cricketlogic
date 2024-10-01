from sqlalchemy import create_engine, Column, Integer, String, Date, Boolean, ForeignKey, JSON
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

Base = declarative_base()

class Match(Base):
    __tablename__ = 'matches'
    id = Column(Integer, primary_key=True)
    data_version = Column(String)
    created = Column(Date)
    revision = Column(Integer)
    balls_per_over = Column(Integer)
    city = Column(String)
    competition = Column(String)
    dates = Column(JSON)
    gender = Column(String)
    match_type = Column(String)
    match_type_number = Column(Integer)
    neutral_venue = Column(Boolean)
    overs = Column(Integer)
    player_of_match = Column(JSON)
    teams = Column(JSON)
    toss_decision = Column(String)
    toss_winner = Column(String)
    toss_uncontested = Column(Boolean)
    venue = Column(String)
    outcome = Column(JSON)
    innings = relationship("Inning", back_populates="match")

class Inning(Base):
    __tablename__ = 'innings'
    id = Column(Integer, primary_key=True)
    match_id = Column(Integer, ForeignKey('matches.id'))
    team = Column(String)
    absent_hurt = Column(JSON)
    penalty_runs_pre = Column(Integer)
    penalty_runs_post = Column(Integer)
    declared = Column(Boolean)
    forfeited = Column(Boolean)
    match = relationship("Match", back_populates="innings")
    deliveries = relationship("Delivery", back_populates="inning")

class Delivery(Base):
    __tablename__ = 'deliveries'
    id = Column(Integer, primary_key=True)
    inning_id = Column(Integer, ForeignKey('innings.id'))
    over = Column(Integer)
    ball = Column(Integer)
    batsman = Column(String)
    bowler = Column(String)
    non_striker = Column(String)
    runs_batsman = Column(Integer)
    runs_extras = Column(Integer)
    runs_total = Column(Integer)
    runs_non_boundary = Column(Boolean)
    wicket = Column(JSON)
    extras = Column(JSON)
    replacements = Column(JSON)
    inning = relationship("Inning", back_populates="deliveries")

engine = create_engine('sqlite:///cricket_matches.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)