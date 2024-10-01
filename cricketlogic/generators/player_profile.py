from sqlalchemy import func
from models import Player, Match, Inning
from utils import gpt4_generate, generate_metadata, save_content

def generate_player_profile(session, player_name):
    player = session.query(Player).filter_by(name=player_name).first()
    if not player:
        print(f"Player {player_name} not found in database.")
        return

    # Fetch comprehensive player statistics
    matches_played = session.query(func.count(Match.id)).join(Inning).filter(Inning.player_id == player.id).scalar()
    total_runs = session.query(func.sum(Inning.runs_scored)).filter(Inning.player_id == player.id).scalar()
    total_wickets = session.query(func.sum(Inning.wickets_taken)).filter(Inning.player_id == player.id).scalar()
    batting_average = total_runs / matches_played if matches_played > 0 else 0
    highest_score = session.query(func.max(Inning.runs_scored)).filter(Inning.player_id == player.id).scalar()
    
    # Fetch format-specific statistics
    test_matches = session.query(func.count(Match.id)).join(Inning).filter(Inning.player_id == player.id, Match.format == 'Test').scalar()
    odi_matches = session.query(func.count(Match.id)).join(Inning).filter(Inning.player_id == player.id, Match.format == 'ODI').scalar()
    t20_matches = session.query(func.count(Match.id)).join(Inning).filter(Inning.player_id == player.id, Match.format == 'T20').scalar()

    # Fetch performance against top teams
    top_teams = ['Australia', 'India', 'England', 'South Africa', 'New Zealand']
    performance_vs_top = {team: session.query(func.sum(Inning.runs_scored)).join(Match).filter(
        Inning.player_id == player.id,
        Match.opponent == team
    ).scalar() for team in top_teams}

    prompt = f"""Generate a detailed player profile for {player_name}. Use the following statistics:
    Overall career:
    - Matches played: {matches_played}
    - Total runs: {total_runs}
    - Total wickets: {total_wickets}
    - Batting average: {batting_average:.2f}
    - Highest score: {highest_score}

    Format-specific appearances:
    - Test matches: {test_matches}
    - ODI matches: {odi_matches}
    - T20 matches: {t20_matches}

    Performance against top teams:
    {', '.join([f"{team}: {runs} runs" for team, runs in performance_vs_top.items()])}

    Include:
    1. A compelling introduction highlighting the player's significance in cricket history
    2. Detailed analysis of the provided statistics, explaining what they reveal about the player's strengths and style
    3. Career progression and key milestones
    4. Playing style analysis, including technical aspects and preferred shots/deliveries
    5. Performance in different formats and how the player adapts
    6. Notable performances and achievements, with specific match examples
    7. Comparison with contemporaries and cricket legends
    8. Behavioral analysis: how the player performs under pressure, in different conditions, and against top opponents
    9. Impact on the team and cricket in general
    10. Any controversies or challenges faced during their career
    11. Off-field contributions and personality insights

    The content should be engaging, informative, and provide deep insights for cricket fans and analysts alike."""

    content = gpt4_generate(prompt)

    metadata = generate_metadata(f"{player_name}: Comprehensive Cricket Player Profile", content)
    
    save_content("players", metadata, content)

    return metadata['slug']