import pandas as pd
import os

team_stat = pd.DataFrame()
drive_stat = pd.DataFrame()

base_path = r'C:\Users\Admin\OneDrive\Desktop\Projects\$$$kazz\scrape_data'

for week in range(1, 18):
    week_path = os.path.join(base_path, f"Week_{week}")
    for game_folder in os.listdir(week_path):
        game_path = os.path.join(week_path, game_folder)

    
            # 🧾 TEAM STATS
        df_team = pd.read_csv(os.path.join(game_path, 'team_stats.csv'))
        df_team = df_team.dropna(axis=1, how='all')

        team1 = df_team.columns[1]
        team2 = df_team.columns[2]

        df_team.set_index('Category', inplace=True)
        team_wide = df_team.transpose()
        team_wide.index.name = 'Team'
        team_wide.reset_index(inplace=True)

        team_wide['Week'] = week
        team_wide['Game'] = game_folder
        team_wide['Opponent'] = team_wide['Team'].apply(lambda x: team2 if x == team1 else team1)

        team_stat = pd.concat([team_stat, team_wide], ignore_index=True)

            # 🧾 DRIVE STATS
        drive_df = pd.read_csv(os.path.join(game_path, 'drive_stats.csv'))
        drive_df['Game'] = game_folder
        drive_df['Week'] = week
        # Group by team
        team_summary = (
            drive_df.groupby('Team')
            .agg(
                Drives=('Team', 'count'),
                Total_Plays=('Plays', 'sum'),
                Total_Yards=('Net Yds', 'sum'),
                Punts=('Result', lambda x: (x == 'Punt').sum()),
                FGs=('Result', lambda x: (x == 'Field Goal').sum()),
                TDs=('Result', lambda x: (x == 'Touchdown').sum()),
                Fumbles=('Result', lambda x: (x == 'Fumble').sum()),
                Downs=('Result', lambda x: (x == 'Downs').sum()),
                Turnovers=('Result', lambda x: (x.str.contains('Fumble|INT|Downs')).sum())
            )
            .reset_index()
        )

        # Add meta
        team_summary['Week'] = week
        team_summary['Game'] = game_folder
        team_summary['Avg_Plays_per_Drive'] = team_summary['Total_Plays'] / team_summary['Drives']

        drive_stat = pd.concat([drive_stat, team_summary], ignore_index=True)

# Save if you want
team_stat.to_csv("team_stat.csv", index=False)
drive_stat.to_csv("drive_stat.csv", index=False)
