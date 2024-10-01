from sqlalchemy import func
from models import Tournament, Match, Team, Player
from utils import gpt4_generate, generate_metadata, save_content

def generate_tournament_page(session, tournament_name):
    tournament = session.query(Tournament).filter_by(name=tournament_name).first()
    if not tournament:
        print(f"Tournament {tournament_name} not found in database.")
        return

    # Fetch tournament statistics
    total_matches = session.query(func.count(Match.id)).filter(Match.tournament_id == tournament.id).scalar()
    participating_teams = session.query(Team).join(Match).filter(Match.tournament_id == tournament.id).distinct().all()
    
    # Fetch top performers
    top_run_scorer = session.query(Player, func.sum(Inning.runs_scored).label('total_runs')).join(Inning).join(Match).filter(Match.tournament_id == tournament.id).group_by(Player.id).order_by(func.sum(Inning.runs_scored).desc()).first()
    top_wicket_taker = session.query(Player, func.sum(Inning.wickets_taken).label('total_wickets')).join(Inning).join(Match).filter(Match.tournament_id == tournament.id).group_by(Player.id).order_by(func.sum(Inning.wickets_taken).desc()).first()

    # Fetch previous winners
    previous_winners = session.query(Match.result, Match.dates).filter(Match.tournament_id == tournament.id, Match.match_type == 'Final').order_by(Match.dates.desc()).all()

    prompt = f"""Generate a comprehensive overview of the {tournament_name}. Use the following information:

    Tournament Details:
    Start Date: {tournament.start_date}
    End Date: {tournament.end_date}
    Format: {tournament.format}
    Total Matches: {total_matches}

    Participating Teams:
    {', '.join([team.name for team in participating_teams])}

    Top Performers:
    Top run-scorer: {top_run_scorer[0].name} ({top_run_scorer[1]} runs)
    Top wicket-taker: {top_wicket_taker[0].name} ({top_wicket_taker[1]} wickets)

    Previous Winners:
    {', '.join([f"{winner.result} ({winner.dates.year})" for winner in previous_winners])}

    Include:
    1. An engaging introduction about the tournament's history and significance in cricket
    2. Detailed explanation of the tournament format and any unique rules
    3. Analysis of participating teams and their chances in the current/upcoming tournament
    4. Notable records and statistics from previous editions
    5. Impact of the tournament on players' careers and team rankings
    6. Memorable moments from past tournaments
    7. Analysis of how the tournament has evolved over the years
    8. Economic and cultural impact of the tournament on host nations
    9. Media coverage and global viewership statistics
    10. Controversies or challenges faced by the tournament
    11. Future of the tournament and potential changes in format or structure
    12. Preview of the upcoming tournament (if applicable)

    The content should be engaging, informative, and provide deep insights for both casual fans and serious cricket enthusiasts."""

    content = gpt4_generate(prompt)

    metadata = generate_metadata(f"{tournament_name}: Comprehensive Tournament Guide", content)
    
    save_content("tournaments", metadata, content)

    return metadata['slug']