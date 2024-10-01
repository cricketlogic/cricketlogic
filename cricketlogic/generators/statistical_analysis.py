from sqlalchemy import func, case
from models import Match, Inning, Player, Team
from utils import gpt4_generate, generate_metadata, save_content
from datetime import datetime

def generate_statistical_analysis(session, date=None):
    if date is None:
        date = datetime.now().date()

    # Fetch overall statistics
    total_matches = session.query(func.count(Match.id)).filter(Match.dates <= date).scalar()
    total_runs = session.query(func.sum(Inning.runs_scored)).join(Match).filter(Match.dates <= date).scalar()
    total_wickets = session.query(func.sum(Inning.wickets_taken)).join(Match).filter(Match.dates <= date).scalar()

    # Fetch top performers of all time
    top_run_scorer = session.query(Player, func.sum(Inning.runs_scored).label('total_runs')).join(Inning).join(Match).filter(Match.dates <= date).group_by(Player.id).order_by(func.sum(Inning.runs_scored).desc()).first()
    top_wicket_taker = session.query(Player, func.sum(Inning.wickets_taken).label('total_wickets')).join(Inning).join(Match).filter(Match.dates <= date).group_by(Player.id).order_by(func.sum(Inning.wickets_taken).desc()).first()

    # Fetch team statistics
    team_stats = session.query(Team.name, func.count(Match.id).label('matches'), func.sum(case([(Match.result == Team.name, 1)], else_=0)).label('wins')).join(Match).filter(Match.dates <= date).group_by(Team.id).all()

    # Fetch format-wise statistics
    format_stats = session.query(Match.format, func.avg(Inning.runs_scored).label('avg_score'), func.avg(Inning.wickets_taken).label('avg_wickets')).join(Inning).filter(Match.dates <= date).group_by(Match.format).all()

    prompt = f"""Generate an in-depth statistical analysis of cricket up to {date}. Use the following information:

    Overall Statistics:
    Total Matches: {total_matches}
    Total Runs Scored: {total_runs}
    Total Wickets Taken: {total_wickets}

    All-time Top Performers:
    Highest Run Scorer: {top_run_scorer[0].name} ({top_run_scorer[1]} runs)
    Highest Wicket Taker: {top_wicket_taker[0].name} ({top_wicket_taker[1]} wickets)

    Team Statistics:
    {', '.join([f"{team.name}: {team.matches} matches, {team.wins} wins" for team in team_stats])}

    Format-wise Statistics:
    {', '.join([f"{stat.format}: Avg. Score {stat.avg_score:.2f}, Avg. Wickets {stat.avg_wickets:.2f}" for stat in format_stats])}

    Include:
    1. An introduction explaining the importance of statistics in cricket analysis
    2. Detailed analysis of the overall statistics and what they reveal about the game's evolution
    3. In-depth look at the careers of the top performers and their impact on the game
    4. Comparative analysis of team performances, including historical trends
    5. Analysis of how different formats affect player and team statistics
    6. Examination of how statistics are changing the way cricket is played and analyzed
    7. Discussion of any surprising or counterintuitive statistical findings
    8. Analysis of how external factors (e.g., pitch conditions, weather) affect statistics
    9. Exploration of advanced cricket analytics and their growing role in team strategy
    10. Predictions for future trends in cricket based on current statistical patterns
    11. Discussion of the limitations of cricket statistics and potential areas for improvement in data collection and analysis

    The content should be insightful, data-driven, and appeal to both casual fans and serious cricket analysts."""

    content = gpt4_generate(prompt)

    metadata = generate_metadata(f"Cricket by the Numbers: A Comprehensive Statistical Analysis as of {date}", content)
    
    save_content("stats", metadata, content)

    return metadata['slug']