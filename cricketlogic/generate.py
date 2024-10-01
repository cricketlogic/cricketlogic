import argparse
from datetime import datetime, timedelta
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker
from models import Base, Match, Player, Team, Tournament

# Import individual content generators
from generators.fantasy_tips import generate_fantasy_tips
from generators.historical_moment import generate_historical_moment
from generators.match_analysis import generate_match_analysis
from generators.new_update import generate_news_update
from generators.player_comparison import generate_player_comparison
from generators.player_profile import generate_player_profile
from generators.statistical_analysis import generate_statistical_analysis
from generators.tactics_page import generate_tactics_page
from generators.team_page import generate_team_page
from generators.tournament_page import generate_tournament_page

# Setup database connection
engine = create_engine('sqlite:///cricket_content.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

def generate_all_content(session, start_date, end_date):
    current_date = start_date
    while current_date <= end_date:
        print(f"Generating content for {current_date}")

        # Generate daily content
        generate_news_update(session, current_date)
        generate_fantasy_tips(session, current_date)

        # Generate match analyses for matches on this date
        matches = session.query(Match).filter(Match.dates.contains(current_date)).all()
        for match in matches:
            generate_match_analysis(session, match.id)

        # Generate player profiles for players who debuted on this date
        players = session.query(Player).filter(Player.debut_date == current_date).all()
        for player in players:
            generate_player_profile(session, player.name)

        # Generate weekly content
        if current_date.weekday() == 0:  # Every Monday
            generate_tactics_page(session)
            generate_historical_moment(session)

            # Generate player comparisons
            players = session.query(Player).order_by(func.random()).limit(2).all()
            if len(players) == 2:
                generate_player_comparison(session, players[0].name, players[1].name)

        # Generate monthly content
        if current_date.day == 1:
            generate_statistical_analysis(session, current_date)

            # Generate team pages
            teams = session.query(Team).all()
            for team in teams:
                generate_team_page(session, team.name)

            # Generate tournament pages
            tournaments = session.query(Tournament).filter(Tournament.start_date <= current_date, Tournament.end_date >= current_date).all()
            for tournament in tournaments:
                generate_tournament_page(session, tournament.name)

        current_date += timedelta(days=1)

def main(args):
    session = Session()

    if args.backfill:
        start_date = session.query(func.min(Match.dates)).scalar()
        end_date = datetime.now().date()
        generate_all_content(session, start_date, end_date)
    elif args.date:
        generate_all_content(session, args.date, args.date)
    else:
        if args.all:
            generate_all_content(session, datetime.now().date(), datetime.now().date())
        else:
            if args.players:
                player = session.query(Player).order_by(func.random()).first()
                generate_player_profile(session, player.name)
            if args.matches:
                match = session.query(Match).order_by(func.random()).first()
                generate_match_analysis(session, match.id)
            if args.teams:
                team = session.query(Team).order_by(func.random()).first()
                generate_team_page(session, team.name)
            if args.tournaments:
                tournament = session.query(Tournament).order_by(func.random()).first()
                generate_tournament_page(session, tournament.name)
            if args.stats:
                generate_statistical_analysis(session)
            if args.tactics:
                generate_tactics_page(session)
            if args.history:
                generate_historical_moment(session)
            if args.comparisons:
                players = session.query(Player).order_by(func.random()).limit(2).all()
                generate_player_comparison(session, players[0].name, players[1].name)
            if args.fantasy:
                generate_fantasy_tips(session)
            if args.news:
                generate_news_update(session)

    session.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate cricket content")
    parser.add_argument("--all", action="store_true", help="Generate all content types for today")
    parser.add_argument("--players", action="store_true", help="Generate player profiles")
    parser.add_argument("--matches", action="store_true", help="Generate match analyses")
    parser.add_argument("--teams", action="store_true", help="Generate team pages")
    parser.add_argument("--tournaments", action="store_true", help="Generate tournament pages")
    parser.add_argument("--stats", action="store_true", help="Generate statistical analyses")
    parser.add_argument("--tactics", action="store_true", help="Generate tactics pages")
    parser.add_argument("--history", action="store_true", help="Generate historical moment pages")
    parser.add_argument("--comparisons", action="store_true", help="Generate player comparison pages")
    parser.add_argument("--fantasy", action="store_true", help="Generate fantasy tips")
    parser.add_argument("--news", action="store_true", help="Generate news updates")
    parser.add_argument("--backfill", action="store_true", help="Backfill content from the first match to today")
    parser.add_argument("--date", type=lambda s: datetime.strptime(s, '%Y-%m-%d').date(), help="Generate content for a specific date (YYYY-MM-DD)")
    
    args = parser.parse_args()
    main(args)