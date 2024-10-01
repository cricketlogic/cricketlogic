from utils import gpt4_generate, generate_metadata, save_content
from datetime import datetime

def generate_tactics_page(session):
    # Fetch some recent matches for context
    recent_matches = session.query(Match).order_by(Match.dates.desc()).limit(5).all()

    prompt = f"""Generate a comprehensive guide to cricket tactics and strategies. Include:

    1. Batting strategies for different formats (Test, ODI, T20)
    2. Bowling tactics and variations
    3. Field placement strategies
    4. Captain's role in strategy
    5. How to read and exploit pitch conditions
    6. Mental tactics and psychological aspects of the game
    7. Innovative strategies in modern cricket
    8. Data analytics in cricket strategy
    9. Adaptation of tactics for different player types (e.g., aggressive batsmen, swing bowlers)
    10. Historical evolution of cricket tactics

    Use specific examples from famous matches or players to illustrate these tactics. You can reference these recent matches for context:
    {', '.join([f"{match.teams[0]} vs {match.teams[1]} ({match.dates})" for match in recent_matches])}

    The content should be educational and engaging for both new fans and experienced cricket enthusiasts, providing deep insights into the strategic aspects of the game."""

    content = gpt4_generate(prompt)

    metadata = generate_metadata("Cricket Tactics and Strategies: A Comprehensive Guide", content)
    
    save_content("tactics", metadata, content)

    return metadata['slug']