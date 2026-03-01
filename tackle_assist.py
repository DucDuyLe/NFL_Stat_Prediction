# FINAL CLEANED VERSION

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
import pandas as pd
import io
import os
import time

# --- SETUP ---
edge_driver_path = r"C:\Users\Admin\OneDrive\Desktop\Projects\$$$kazz\msedgedriver.exe"
edge_options = Options()
edge_options.add_argument("--headless")
edge_options.add_argument("--disable-gpu")
service = Service(executable_path=edge_driver_path)


# --- SCRAPE LOGIC FOR A GAME PAGE (uses existing driver) ---
def scrape_game(driver, week):
    def scrape_comment(driver, element_id):
        script = f"""
        var element = document.getElementById('{element_id}');
        var comments = document.createTreeWalker(element, NodeFilter.SHOW_COMMENT, null, false);
        var comment;
        while(comment = comments.nextNode()) {{
                return comment.nodeValue;
        }}
        return '';
        """
        table = driver.execute_script(script)
        table_usable = table.replace('<!--', '').replace('-->', '').strip()
        if table_usable:
            return pd.read_html(io.StringIO(str(table_usable)))[0]
        else:
            return None

    def split_stats_simple(row, team1, team2):
        labels = row[0].split('-')
        values_team1 = row[team1].split('-')
        values_team2 = row[team2].split('-')
        return pd.DataFrame({
            'Category': labels,
            team1: values_team1,
            team2: values_team2
        })

    try:
        game_info = driver.scrape_comment(driver, 'all_game_info')
        defense_ranking = scrape_comment(driver, 'div_expected_points')
        team_stats = scrape_comment(driver, 'all_team_stats')
        player_defense = scrape_comment(driver, 'all_player_defense')
        player_home_snaps = scrape_comment(driver, 'all_home_snap_counts')
        player_away_snaps = scrape_comment(driver, 'all_vis_snap_counts')
        home_drives = scrape_comment(driver, 'all_home_drives')
        away_drives = scrape_comment(driver, 'all_vis_drives')

        if team_stats is None:
            print(f"⚠️ Skipping — no team stats")
            return

        team_stats.drop([9, 10], inplace=True)
        team1 = team_stats.columns[1]
        team2 = team_stats.columns[2]

        result_df = pd.DataFrame()
        for _, row in team_stats.iterrows():
            split_df = split_stats_simple(row, team1, team2)
            result_df = pd.concat([result_df, split_df], ignore_index=True)
        result_df.reset_index(drop=True, inplace=True)

        player_snap = pd.concat([player_home_snaps, player_away_snaps], ignore_index=True)
        player_stats = pd.merge(player_defense, player_snap, on=[('Unnamed: 0_level_0', "Player")], how="inner")

        home_drives['Team'] = team2
        away_drives['Team'] = team1
        total_drives = pd.concat([home_drives, away_drives], ignore_index=True)

        # Get folder name from game title
        folder_name = driver.find_element(By.XPATH, '/html/body/div[4]/div[5]/h1').text
        output_folder = f'C:\\Users\\Admin\\OneDrive\\Desktop\\Projects\\$$$kazz\\scrape_data\\Week_{week}\\{folder_name}'
        os.makedirs(output_folder, exist_ok=True)

        # Save CSVs
        player_stats.to_csv(f'{output_folder}\\player_stats.csv', index=False)
        result_df.to_csv(f'{output_folder}\\team_stats.csv', index=False)
        total_drives.to_csv(f'{output_folder}\\drive_stats.csv', index=False)

        print(f"✅ Saved: {folder_name}")
    except Exception as e:
        print(f"❌ Error scraping game: {e}")


# --- MAIN SCRAPING LOOP ---
for week in range(1, 18):
    print(f"\n📅 WEEK {week}")
    week_url = f"https://www.pro-football-reference.com/years/2024/week_{week}.htm"
    driver = webdriver.Edge(service=service, options=edge_options)
    driver.get(week_url)
    time.sleep(10)
    
    for i in range(20):  # up to 20 games max
        try:
            print(f"🔍 Trying Game {i+1}")

            # Re-fetch boxscore links every time (important!)
            boxes = driver.find_elements(By.XPATH, '//td[@class="right gamelink"]/a')

            if i >= len(boxes):
                print(f"✅ All games done for week {week}")
                break
            href = boxes[i].get_attribute("href")        
            # Scroll + click
            driver.execute_script("arguments[0].scrollIntoView(true);", boxes[i])
            time.sleep(0.5)
            driver.execute_script("arguments[0].click();", boxes[i])


            scrape_game(driver, week)

            # Go back to week page
            driver.get(week_url)
            time.sleep(2)

        except Exception as e:
            print(f"⚠️ Game {i+1} skipped — {e}")
            driver.get(week_url)  # go back anyway
            time.sleep(2)
            continue
    driver.quit()
