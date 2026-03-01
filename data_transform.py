import pandas as pd 
import os 

player_stat = pd.DataFrame()
team_stat = pd.DataFrame()
drive_stat = pd.DataFrame()

base_path = r'C:\Users\Admin\OneDrive\Desktop\Projects\$$$kazz\scrape_data'

for week in range(1, 18):
    week_path = os.path.join(base_path, f"Week_{week}")
    for game_folder in os.listdir(week_path):
        game_path = os.path.join(week_path, game_folder)

        try:
            # Read and clean player stats
            df = pd.read_csv(os.path.join(game_path, 'player_stats.csv'), header=[1])
            df['Week'] = week
            df['Game'] = game_folder

            # Assign opponent
            teams = df['Tm'].unique()
            if len(teams) == 2:
                team1, team2 = teams
                df['Opponent'] = df['Tm'].apply(lambda x: team2 if x == team1 else team1)
            else:
                df['Opponent'] = None  # fallback if more/less than 2 teams somehow

            player_stat = pd.concat([player_stat, df], ignore_index=True)

        except Exception as e:
            print(f"❌ Error in {game_folder}: {e}")
            continue

# Export cleaned + tagged player dataset
player_stat.to_csv('testing.csv', index=False)
