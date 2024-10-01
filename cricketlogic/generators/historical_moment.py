from sqlalchemy import func
from models import Match, Player, Inning
from utils import gpt4_generate, generate_metadata, save_content
import random

def generate_historical_moment(session, date):
    # Fetch a significant match from history (e.g., on this day in a previous year)
    historical_match = session.query(Match).filter(
        func.extract('month', Match.date) == date.month,
        func.extract('day', Match.date) == date.day,
        Match.date < date
    ).order_by(func.random()).first()

    if not historical_match:
        print(f"No historical match found for {date}")
        return
    
    # Fetch details about the match
    match_details = session.query(Match, func.sum(Inning.runs_scored).label('total_runs'), func.sum(Inning.wickets_taken).label('total_wickets')).join(Inning).filter(Match.id == historical_match.id).first()

    # Fetch top performers of the match
    top_scorer = session.query(Player, Inning.runs_scored).join(Inning).filter(Inning.match_id == historical_match.id).order_by(Inning.runs_scored.desc()).first()
    top_wicket_taker = session.query(Player, Inning.wickets_taken).join(Inning).filter(Inning.match_id == historical_match.id).order_by(Inning.wickets_taken.desc()).first()

    prompt = f"""Generate an article about a significant historical moment in cricket, focusing on the match between {historical_match.teams[0]} and {historical_match.teams[1]} on {historical_match.dates[0]}. Use the following information:

    Match Details:
    Teams: {historical_match.teams[0]} vs {historical_match.teams[1]}
    Date: {historical_match.dates[0]}
    Venue: {historical_match.venue}
    Format: {historical_match.format}
    Result: {historical_match.result}
    Total Runs: {match_details.total_runs}
    Total Wickets: {match_details.total_wickets}

    Top Performers:
    Top Scorer: {top_scorer[0].name} ({top_scorer[1]} runs)
    Top Wicket Taker: {top_wicket_taker[0].name} ({top_wicket_taker[1]} wickets)

    Include:
    1. Setting the scene: context of the cricket world at the time
    2. Detailed description of the match and its key moments
    3. Performances of the top players and their impact on the game
    4. Any records set or broken during this match
    5. The significance of this match in the context of the series or tournament
    6. Long-term effects on cricket, if any
    7. Reactions from players, coaches, and cricket experts
    8. Fan memories or interesting anecdotes related to this match
    9. How this match is remembered in cricket history

    The content should be vivid, engaging, and convey the excitement and significance of the moment."""

    content = gpt4_generate(prompt)

    metadata = generate_metadata(f"Cricket History: {historical_match.teams[0]} vs {historical_match.teams[1]} - A Memorable Encounter", content)
    
    save_content("history", metadata, content)

    return metadata['slug']