from utils import gpt4_generate, generate_metadata, save_content
from datetime import datetime

def generate_tactics_page(session, match_id):
    match = session.query(Match).get(match_id)
    if not match:
        print(f"Match with ID {match_id} not found")
        return

    # Fetch match details
    innings = session.query(Inning).filter(Inning.match_id == match_id).all()
    
    # Fetch player performances
    top_performers = session.query(
        Player.name,
        func.sum(Inning.runs_scored).label('runs'),
        func.sum(Inning.wickets_taken).label('wickets')
    ).join(Inning).filter(Inning.match_id == match_id).group_by(Player.id).order_by(
        (func.sum(Inning.runs_scored) + func.sum(Inning.wickets_taken) * 20).desc()
    ).limit(5).all()

    # Generate content using GPT-4 with the fetched data
    content = gpt4_generate(f"""Generate a detailed tactics analysis for the {match.format} match between {match.team1} and {match.team2} on {match.date}. Use the following information:

    Match Result: {match.result}
    Innings Details:
    {', '.join([f"{inning.team}: {inning.runs}/{inning.wickets} ({inning.overs} overs)" for inning in innings])}

    Top Performers:
    {', '.join([f"{player.name}: {player.runs} runs, {player.wickets} wickets" for player in top_performers])}

    Provide insights on:
    1. Key tactical decisions made by both teams (e.g., batting order, bowling changes)
    2. Field placements and their effectiveness
    3. How the teams adapted their strategies throughout the match
    4. Use of specific players in crucial moments
    5. Impact of the pitch and weather conditions on tactics
    6. Comparison of tactics used by both teams
    7. Any innovative or unexpected tactical moves
    8. How the winning team's tactics contributed to their victory
    9. Lessons that can be learned from this match for future tactical approaches

    The analysis should be detailed, insightful, and appealing to both casual fans and serious cricket tacticians.""")

    metadata = generate_metadata("Tactical Analysis: {match.team1} vs {match.team2} - {match.date}", content)
    
    save_content("tactics_analysis_{match_id}", metadata, content)

    return metadata['slug']