from sqlalchemy import func
from models import Player, Inning, Match
from utils import gpt4_generate, generate_metadata, save_content

def generate_player_comparison(session, player1_name, player2_name):
    player1 = session.query(Player).filter_by(name=player1_name).first()
    player2 = session.query(Player).filter_by(name=player2_name).first()

    if not player1 or not player2:
        print(f"One or both players not found in database.")
        return

    def get_player_stats(player):
        return {
            'matches': session.query(func.count(Match.id)).join(Inning).filter(Inning.player_id == player.id).scalar(),
            'runs': session.query(func.sum(Inning.runs_scored)).filter(Inning.player_id == player.id).scalar(),
            'wickets': session.query(func.sum(Inning.wickets_taken)).filter(Inning.player_id == player.id).scalar(),
            'average': session.query(func.avg(Inning.runs_scored)).filter(Inning.player_id == player.id).scalar(),
            'strike_rate': session.query(func.avg(Inning.strike_rate)).filter(Inning.player_id == player.id).scalar(),
            'highest_score': session.query(func.max(Inning.runs_scored)).filter(Inning.player_id == player.id).scalar(),
            'best_bowling': session.query(Inning).filter(Inning.player_id == player.id).order_by(Inning.wickets_taken.desc(), Inning.runs_conceded).first()
        }

    stats1 = get_player_stats(player1)
    stats2 = get_player_stats(player2)

    prompt = f"""Generate a detailed comparison between {player1.name} and {player2.name}. Use the following statistics:

    {player1.name}:
    Matches: {stats1['matches']}
    Runs: {stats1['runs']}
    Wickets: {stats1['wickets']}
    Average: {stats1['average']:.2f}
    Strike Rate: {stats1['strike_rate']:.2f}
    Highest Score: {stats1['highest_score']}
    Best Bowling: {stats1['best_bowling'].wickets_taken}/{stats1['best_bowling'].runs_conceded}

    {player2.name}:
    Matches: {stats2['matches']}
    Runs: {stats2['runs']}
    Wickets: {stats2['wickets']}
    Average: {stats2['average']:.2f}
    Strike Rate: {stats2['strike_rate']:.2f}
    Highest Score: {stats2['highest_score']}
    Best Bowling: {stats2['best_bowling'].wickets_taken}/{stats2['best_bowling'].runs_conceded}

    Include:
    1. Brief introduction to both players
    2. Detailed comparison of their statistics and what they reveal about each player's strengths
    3. Analysis of playing styles and techniques
    4. Performance in different formats and conditions
    5. Notable achievements and records
    6. Head-to-head performances (if applicable)
    7. Impact on their teams and the game of cricket
    8. Expert opinions and fan perspectives
    9. Comparison of their career trajectories and longevity
    10. Analysis of their performances in key tournaments or series
    11. Off-field contributions and leadership roles
    12. Legacy and influence on younger cricketers

    The comparison should be balanced, insightful, and engaging for cricket fans."""

    content = gpt4_generate(prompt)

    metadata = generate_metadata(f"{player1.name} vs {player2.name}: A Comprehensive Cricket Player Comparison", content)
    
    save_content("comparisons", metadata, content)

    return metadata['slug']