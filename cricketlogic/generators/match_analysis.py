from sqlalchemy import func
from models import Match, Inning, Player
from utils import gpt4_generate, generate_metadata, save_content

def generate_match_analysis(session, match_id):
    match = session.query(Match).filter_by(id=match_id).first()
    if not match:
        print(f"Match with ID {match_id} not found in database.")
        return

    # Fetch comprehensive match statistics
    team1_score = session.query(func.sum(Inning.runs_scored)).filter(Inning.match_id == match.id, Inning.team == match.teams[0]).scalar()
    team2_score = session.query(func.sum(Inning.runs_scored)).filter(Inning.match_id == match.id, Inning.team == match.teams[1]).scalar()
    top_scorer = session.query(Player).join(Inning).filter(Inning.match_id == match.id).order_by(Inning.runs_scored.desc()).first()
    top_wicket_taker = session.query(Player).join(Inning).filter(Inning.match_id == match.id).order_by(Inning.wickets_taken.desc()).first()
    
    # Fetch detailed inning statistics
    innings = session.query(Inning).filter(Inning.match_id == match.id).order_by(Inning.innings_number).all()
    inning_details = []
    for inning in innings:
        inning_details.append({
            'team': inning.team,
            'runs': inning.runs_scored,
            'wickets': inning.wickets_lost,
            'overs': inning.overs,
            'run_rate': inning.runs_scored / inning.overs if inning.overs > 0 else 0
        })

    # Fetch player performances
    top_performances = session.query(Player, Inning).join(Inning).filter(Inning.match_id == match.id).order_by(Inning.runs_scored.desc(), Inning.wickets_taken.desc()).limit(5).all()

    prompt = f"""Generate a detailed match analysis for the {match.format} match between {match.teams[0]} and {match.teams[1]} on {match.dates[0]}. Use the following statistics:

    Match Result:
    {match.teams[0]} score: {team1_score}
    {match.teams[1]} score: {team2_score}
    Result: {match.result}

    Top Performers:
    Top scorer: {top_scorer.name} ({session.query(Inning.runs_scored).filter(Inning.match_id == match.id, Inning.player_id == top_scorer.id).scalar()} runs)
    Top wicket-taker: {top_wicket_taker.name} ({session.query(Inning.wickets_taken).filter(Inning.match_id == match.id, Inning.player_id == top_wicket_taker.id).scalar()} wickets)

    Inning Details:
    {', '.join([f"{ind['team']}: {ind['runs']}/{ind['wickets']} ({ind['overs']} overs, RR: {ind['run_rate']:.2f})" for ind in inning_details])}

    Notable Performances:
    {', '.join([f"{player.name}: {inning.runs_scored} runs, {inning.wickets_taken} wickets" for player, inning in top_performances])}

    Include:
    1. A captivating introduction setting the stage for the match (context, venue, importance)
    2. Pre-match analysis including team compositions, key player matchups, and pitch conditions
    3. Detailed analysis of each innings, highlighting key partnerships, bowling spells, and turning points
    4. In-depth look at standout player performances and their impact on the match
    5. Analysis of captaincy decisions and their influence on the match outcome
    6. Key statistical highlights and how they compared to team/player averages or records
    7. Examination of any controversial moments or unusual occurrences during the match
    8. Post-match analysis including player reactions, expert commentary, and implications for future matches/series
    9. Fan reactions and atmosphere in the stadium (if applicable)
    10. Technical analysis of batting techniques or bowling strategies that were particularly effective

    The content should be engaging, provide deep tactical insights, and appeal to both casual fans and serious cricket analysts."""

    content = gpt4_generate(prompt)

    metadata = generate_metadata(f"Match Analysis: {match.teams[0]} vs {match.teams[1]} - {match.dates[0]}", content)
    
    save_content("matches", metadata, content)

    return metadata['slug']