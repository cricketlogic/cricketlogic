from sqlalchemy import func
from models import Player, Match, Inning
from utils import gpt4_generate, generate_metadata, save_content
from datetime import datetime, timedelta

def generate_fantasy_tips(session, date=None):
    if date is None:
        date = datetime.now().date()

    # Fetch upcoming matches
    upcoming_matches = session.query(Match).filter(Match.dates >= date, Match.dates < date + timedelta(days=7)).all()

    # Fetch in-form players
    in_form_players = session.query(Player, func.sum(Inning.runs_scored).label('runs'), func.sum(Inning.wickets_taken).label('wickets')).join(Inning).join(Match).filter(Match.dates >= date - timedelta(days=30), Match.dates < date).group_by(Player.id).order_by((func.sum(Inning.runs_scored) + func.sum(Inning.wickets_taken) * 20).desc()).limit(10).all()

    prompt = f"""Generate fantasy cricket tips for the upcoming week starting from {date}. Use the following information:

    Upcoming Matches:
    {', '.join([f"{match.teams[0]} vs {match.teams[1]} ({match.dates[0]})" for match in upcoming_matches])}

    In-form Players:
    {', '.join([f"{player.name}: {stats.runs} runs, {stats.wickets} wickets" for player, stats in in_form_players])}

    Include:
    1. Overview of upcoming matches and their significance
    2. Detailed analysis of in-form players and why they should be considered
    3. Potential bargain picks - lesser-known players who might perform well
    4. Risky selections to avoid and why
    5. Captain and vice-captain suggestions with reasoning
    6. Strategy for balancing the team considering the upcoming fixtures
    7. Advice on using boosters and other special features in fantasy cricket
    8. Analysis of pitch conditions and how they might affect player selection
    9. Impact of any recent team news or player injuries on selection strategy
    10. Differential picks - players with high potential but low ownership

    Base your suggestions on recent performances, player form, upcoming match conditions, and historical data. The content should be strategic, data-driven, and helpful for fantasy cricket players of all levels."""

    content = gpt4_generate(prompt)

    metadata = generate_metadata(f"Fantasy Cricket Tips and Strategies for the Week of {date}", content)
    
    save_content("fantasy", metadata, content)

    return metadata['slug']