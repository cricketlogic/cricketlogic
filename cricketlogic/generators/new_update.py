from sqlalchemy import func
from models import Match, Player, Team, Tournament, Inning
from utils import gpt4_generate, generate_metadata, save_content
from datetime import datetime, timedelta

def generate_news_update(session, date=None):
    if date is None:
        date = datetime.now().date()

    # Fetch recent matches
    recent_matches = session.query(Match).filter(Match.dates >= date - timedelta(days=7), Match.dates <= date).all()

    # Fetch upcoming matches
    upcoming_matches = session.query(Match).filter(Match.dates > date, Match.dates <= date + timedelta(days=7)).all()

    # Fetch recent player achievements
    recent_achievements = session.query(Player, func.max(Inning.runs_scored).label('max_runs'), func.max(Inning.wickets_taken).label('max_wickets')).join(Inning).join(Match).filter(Match.dates >= date - timedelta(days=30), Match.dates <= date).group_by(Player.id).order_by(func.max(Inning.runs_scored).desc(), func.max(Inning.wickets_taken).desc()).limit(5).all()

    # Fetch ongoing or upcoming tournaments
    current_tournaments = session.query(Tournament).filter(Tournament.start_date <= date, Tournament.end_date >= date).all()

    prompt = f"""Generate a cricket news update or opinion piece based on recent events and upcoming fixtures. Use the following information:

    Recent Matches (last 7 days):
    {', '.join([f"{match.teams[0]} vs {match.teams[1]} ({match.dates[0]}): {match.result}" for match in recent_matches])}

    Upcoming Matches (next 7 days):
    {', '.join([f"{match.teams[0]} vs {match.teams[1]} ({match.dates[0]})" for match in upcoming_matches])}

    Recent Player Achievements:
    {', '.join([f"{player.name}: {stats.max_runs} runs, {stats.max_wickets} wickets" for player, stats in recent_achievements])}

    Ongoing/Upcoming Tournaments:
    {', '.join([f"{tournament.name} ({tournament.start_date} to {tournament.end_date})" for tournament in current_tournaments])}

    Include:
    1. A summary of recent match results and their implications for team standings or series outcomes
    2. Analysis of standout player performances and their impact on their team's success
    3. Preview of upcoming matches, including key player matchups and predictions
    4. Discussion of any ongoing or upcoming tournaments and their significance
    5. Any recent controversies, rule changes, or administrative decisions affecting the sport
    6. Emerging players or trends in the sport
    7. Impact of recent performances on team selections or strategies
    8. Any relevant off-field news (e.g., player retirements, coaching changes, technology in cricket)
    9. Global cricket developments and their potential impact on the sport's future

    The content should be timely, informative, and provide insightful analysis that goes beyond just reporting facts. Aim to engage both casual fans and serious cricket enthusiasts with a mix of match analysis, player spotlights, and broader cricketing issues."""

    content = gpt4_generate(prompt)

    metadata = generate_metadata(f"Cricket News Roundup: Latest Updates and Analysis as of {date}", content)
    
    save_content("news", metadata, content)

    return metadata['slug']