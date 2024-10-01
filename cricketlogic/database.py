import os
import yaml
from datetime import datetime
from models import Base, Match, Inning, Delivery, Player
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine('sqlite:///cricket_matches.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

def parse_yaml_file(file_path):
    with open(file_path, 'r') as file:
        return yaml.safe_load(file)

def import_match(session, data):
    match = Match(
        data_version=data['meta']['data_version'],
        created=datetime.strptime(data['meta']['created'], '%Y-%m-%d').date(),
        revision=data['meta']['revision'],
        balls_per_over=data['info'].get('balls_per_over'),
        city=data['info'].get('city'),
        competition=data['info'].get('competition'),
        dates=data['info']['dates'],
        gender=data['info']['gender'],
        match_type=data['info']['match_type'],
        match_type_number=data['info'].get('match_type_number'),
        neutral_venue=data['info'].get('neutral_venue'),
        overs=data['info'].get('overs'),
        player_of_match=data['info'].get('player_of_match'),
        teams=data['info']['teams'],
        toss_decision=data['info']['toss']['decision'],
        toss_winner=data['info']['toss']['winner'],
        toss_uncontested=data['info']['toss'].get('uncontested'),
        venue=data['info'].get('venue'),
        outcome=data['info']['outcome']
    )
    session.add(match)
    session.flush()

    for inning_data in data['innings']:
        inning_key = list(inning_data.keys())[0]
        inning = Inning(
            match_id=match.id,
            team=inning_data[inning_key]['team'],
            absent_hurt=inning_data[inning_key].get('absent_hurt'),
            penalty_runs_pre=inning_data[inning_key].get('penalty_runs', {}).get('pre'),
            penalty_runs_post=inning_data[inning_key].get('penalty_runs', {}).get('post'),
            declared='declared' in inning_data[inning_key],
            forfeited='forfeited' in inning_data[inning_key]
        )
        session.add(inning)
        session.flush()

        for delivery_data in inning_data[inning_key].get('deliveries', []):
            key = list(delivery_data.keys())[0]
            if isinstance(key, float):
                over = int(key)
                ball = int((key - over) * 10)
            else:
                over, ball = map(int, key.split('.'))
            
            delivery_info = delivery_data[key]
            delivery = Delivery(
                inning_id=inning.id,
                over=over,
                ball=ball,
                batsman=delivery_info['batsman'],
                bowler=delivery_info['bowler'],
                non_striker=delivery_info['non_striker'],
                runs_batsman=delivery_info['runs']['batsman'],
                runs_extras=delivery_info['runs']['extras'],
                runs_total=delivery_info['runs']['total'],
                runs_non_boundary='non_boundary' in delivery_info['runs'],
                wicket=delivery_info.get('wicket'),
                extras=delivery_info.get('extras'),
                replacements=delivery_info.get('replacements')
            )
            session.add(delivery)

    session.commit()

def process_directory(directory_path):
    session = Session()
    for filename in os.listdir(directory_path):
        if filename.endswith('.yaml'):
            file_path = os.path.join(directory_path, filename)
            data = parse_yaml_file(file_path)
            import_match(session, data)
        break
    session.close()

if __name__ == '__main__':
    directory_path = 'data/'
    process_directory(directory_path)