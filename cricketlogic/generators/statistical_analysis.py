from sqlalchemy import func, case
from models import Match, Inning, Player, Team
from utils import gpt4_generate, generate_metadata, save_content
from datetime import datetime

def generate_statistical_analysis(session, date, gender, time_period):
    if time_period == 'month':
        start_date = date.replace(day=1)
    elif time_period == 'year':
        start_date = date.replace(day=1, month=1)
    elif time_period == '5year':
        start_date = date.replace(day=1, month=1, year=date.year-5)
    elif time_period == '10year':
        start_date = date.replace(day=1, month=1, year=date.year-10)
    else:  # overall
        start_date = session.query(func.min(Match.date)).filter(Match.gender == gender).scalar()

    # Fetch overall statistics
    overall_stats = session.query(
        func.count(Match.id).label('matches'),
        func.sum(Inning.runs_scored).label('runs'),
        func.sum(Inning.wickets_taken).label('wickets'),
        func.avg(Inning.runs_scored).label('average_score')
    ).join(Inning).filter(
        Match.date >= start_date,
        Match.date <= date,
        Match.gender == gender
    ).first()

    # Fetch top performers
    top_batsmen = session.query(
        Player.name,
        func.sum(Inning.runs_scored).label('runs')
    ).join(Inning).join(Match).filter(
        Match.date >= start_date,
        Match.date <= date,
        Match.gender == gender
    ).group_by(Player.id).order_by(func.sum(Inning.runs_scored).desc()).limit(5).all()

    top_bowlers = session.query(
        Player.name,
        func.sum(Inning.wickets_taken).label('wickets')
    ).join(Inning).join(Match).filter(
        Match.date >= start_date,
        Match.date <= date,
        Match.gender == gender
    ).group_by(Player.id).order_by(func.sum(Inning.wickets_taken).desc()).limit(5).all()

    # Fetch format-wise statistics
    format_stats = session.query(
        Match.format,
        func.count(Match.id).label('matches'),
        func.avg(Inning.runs_scored).label('average_score')
    ).join(Inning).filter(
        Match.date >= start_date,
        Match.date <= date,
        Match.gender == gender
    ).group_by(Match.format).all()

    # Generate content using GPT-4 with the fetched data
    content = gpt4_generate(f"""Generate a comprehensive statistical analysis for {gender} cricket from {start_date} to {date}. Use the following data:

    Overall Statistics:
    Total Matches: {overall_stats.matches}
    Total Runs: {overall_stats.runs}
    Total Wickets: {overall_stats.wickets}
    Average Score: {overall_stats.average_score:.2f}

    Top Batsmen:
    {', '.join([f"{player.name}: {player.runs} runs" for player in top_batsmen])}

    Top Bowlers:
    {', '.join([f"{player.name}: {player.wickets} wickets" for player in top_bowlers])}

    Format-wise Statistics:
    {', '.join([f"{stat.format}: {stat.matches} matches, Avg. Score {stat.average_score:.2f}" for stat in format_stats])}

    Provide insights on:
    1. Overall trends in batting and bowling performances
    2. Standout players and their achievements
    3. Comparison between different formats
    4. Any notable records or milestones achieved during this period
    5. How these statistics compare to historical data (if applicable)
    6. Factors that might have influenced these statistics (e.g., rule changes, new tournaments)
    7. Predictions for future trends based on this data

    The analysis should be detailed, insightful, and appealing to both casual fans and serious cricket statisticians.""")

   
    metadata = generate_metadata(f"Statistical Analysis: {gender.capitalize()} Cricket {time_period.capitalize()} Report", content)

    save_content("statistical_analysis_{gender}_{time_period}", metadata, content)

    return metadata['slug']