from sqlalchemy import func
from models import Team, Player, Match, Inning
from utils import gpt4_generate, generate_metadata, save_content

def generate_team_page(session, team_name):
    team = session.query(Team).filter_by(name=team_name).first()
    if not team:
        print(f"Team {team_name} not found in database.")
        return

    # Fetch team statistics
    total_matches = session.query(func.count(Match.id)).filter(Match.teams.contains(team.name)).scalar()
    wins = session.query(func.count(Match.id)).filter(Match.teams.contains(team.name), Match.result == team.name).scalar()
    losses = session.query(func.count(Match.id)).filter(Match.teams.contains(team.name), Match.result != team.name, Match.result != 'Draw').scalar()
    draws = total_matches - wins - losses

    # Fetch current squad
    current_squad = session.query(Player).filter(Player.team == team.name, Player.retirement_date == None).all()

    # Fetch top performers
    top_run_scorer = session.query(Player, func.sum(Inning.runs_scored).label('total_runs')).join(Inning).filter(Player.team == team.name).group_by(Player.id).order_by(func.sum(Inning.runs_scored).desc()).first()
    top_wicket_taker = session.query(Player, func.sum(Inning.wickets_taken).label('total_wickets')).join(Inning).filter(Player.team == team.name).group_by(Player.id).order_by(func.sum(Inning.wickets_taken).desc()).first()

    # Fetch recent performances
    recent_matches = session.query(Match).filter(Match.teams.contains(team.name)).order_by(Match.dates.desc()).limit(5).all()

    prompt = f"""Generate a comprehensive team profile for {team_name}. Use the following information:

    Team Statistics:
    Total Matches: {total_matches}
    Wins: {wins}
    Losses: {losses}
    Draws: {draws}
    Win Percentage: {(wins/total_matches)*100:.2f}%

    Current Squad:
    {', '.join([player.name for player in current_squad])}

    Top Performers:
    All-time top run-scorer: {top_run_scorer[0].name} ({top_run_scorer[1]} runs)
    All-time top wicket-taker: {top_wicket_taker[0].name} ({top_wicket_taker[1]} wickets)

    Recent Performances:
    {', '.join([f"{match.teams[0]} vs {match.teams[1]}: {match.result}" for match in recent_matches])}

    Include:
    1. A compelling introduction about the team's history and significance in cricket
    2. Analysis of the team's overall performance based on the provided statistics
    3. Detailed look at the current squad, including key players and their roles
    4. Discussion of the team's playing style and strategies
    5. Analysis of the team's performance in different formats (Test, ODI, T20)
    6. Notable achievements and records held by the team
    7. Rivalry with other teams and performance in key tournaments
    8. The team's home ground advantage and performance in different conditions
    9. Current team management and coaching staff
    10. Youth development and domestic structure feeding into the national team
    11. Fan base and cricket culture surrounding the team
    12. Future outlook and upcoming challenges for the team

    The content should be informative, engaging, and provide deep insights for fans of {team_name} and cricket enthusiasts in general."""

    content = gpt4_generate(prompt)

    metadata = generate_metadata(f"{team_name}: Comprehensive Team Profile and Analysis", content)
    
    save_content("teams", metadata, content)

    return metadata['slug']