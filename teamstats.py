from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from bs4 import BeautifulSoup
import pandas as pd
import io
import time
import os
# Setup Edge options for Selenium (headless for performance)
edge_options = Options()
edge_options.add_argument('--headless')
edge_options.add_argument('--disable-gpu')

# Path to your Edge WebDriver
edge_driver_path = r"C:\Users\Admin\OneDrive\Desktop\Projects\$$$kazz\msedgedriver.exe"
service = Service(executable_path=edge_driver_path)
driver = webdriver.Edge(service=service, options=edge_options)

# Open the webpage
driver.get('https://www.pro-football-reference.com/boxscores/202409050kan.htm')


def scrape_comment(driver, element_id):
    # JavaScript to extract the comment containing the team stats table
    script = f"""
    var element = document.getElementById('{element_id}');
    var comments = document.createTreeWalker(element, NodeFilter.SHOW_COMMENT, null, false);
    var comment;
    while(comment = comments.nextNode()) {{
            return comment.nodeValue;
    }}
    return '';
    """

    # Retrieve team stats HTML comment
    table= driver.execute_script(script)
    table_usable = table.replace('<!--', '').replace('-->', '').strip()

    # If the table is found, convert it to a DataFrame using pandas
    if table_usable:
        return pd.read_html(io.StringIO(str(table_usable)))[0]
    else:
        return None

def split_stats_simple(row, team1, team2):
    
    labels = row[0].split('-')  # Category label split by '-'
    
    values_team1 = row[team1].split('-')  # Team 1 values split by '-'
    values_team2 = row[team2].split('-')  # Team 2 values split by '-'
    
    # Create a DataFrame using the split labels and values, with team names as column headers
    return pd.DataFrame({
        'Category': labels,
        team1: values_team1,
        team2: values_team2
    })
team_stats = scrape_comment(driver, 'all_team_stats')
player_defense = scrape_comment(driver, 'all_player_defense')
player_home_snaps = scrape_comment(driver, 'all_home_snap_counts')
player_away_snaps = scrape_comment(driver, 'all_vis_snap_counts')
home_drives = scrape_comment(driver, 'all_home_drives')
away_drives = scrape_comment(driver, 'all_vis_drives')

# Drop unnecessary rows (make sure these indices exist in the DataFrame)
team_stats.drop([9, 10], inplace=True)
# Get the actual team names from the DataFrame columns
team1 = team_stats.columns[1]  # 'BAL'
team2 = team_stats.columns[2]  # 'KAN'

# Create an empty DataFrame to collect the results
result_df = pd.DataFrame()

# Apply the function row by row, and append the results
for idx, row in team_stats.iterrows():
    # For each row, split stats and concatenate with the result_df
    split_df = split_stats_simple(row, team1, team2)
    result_df = pd.concat([result_df, split_df], ignore_index=True)

# Reset index and display the result
result_df.reset_index(drop=True, inplace=True)

player_snap = pd.concat([player_home_snaps, player_away_snaps], ignore_index=True)
player_stats = pd.merge(player_defense, player_snap, on = [('Unnamed: 0_level_0',"Player")], how = "inner")


home_drives['Team'] = team2
away_drives['Team'] = team1

total_drives = pd.concat([home_drives, away_drives], ignore_index=True)


x_path_folder_name = '/html/body/div[4]/div[5]/h1'
time.sleep(2)  # Wait for the page to load
folder_name = driver.find_element(By.XPATH, x_path_folder_name).text
# Build the full output folder path
output_folder = f'C:\\Users\\Admin\\OneDrive\\Desktop\\Projects\\$$$kazz\\Week_1\\{folder_name}'

# Create the folder if it doesn't already exist
os.makedirs(output_folder, exist_ok=True)

player_stats.to_csv(f'C:\\Users\\Admin\\OneDrive\\Desktop\\Projects\\$$$kazz\\Week_1\\{folder_name}\\player_stats.csv', index=False)
result_df.to_csv(f'C:\\Users\\Admin\\OneDrive\\Desktop\\Projects\\$$$kazz\\Week_1\\{folder_name}\\team_stats.csv', index=False)
total_drives.to_csv(f'C:\\Users\\Admin\\OneDrive\\Desktop\\Projects\\$$$kazz\\Week_1\\{folder_name}\\drive_stats.csv', index=False)

# Close the WebDriver
driver.quit()
