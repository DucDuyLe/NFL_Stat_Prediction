from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
import time

# Setup
edge_driver_path = r"C:\\Users\\Admin\\OneDrive\\Desktop\\Projects\\$$$kazz\\msedgedriver.exe"
edge_options = Options()
edge_options.add_argument("--headless")  # Turn off if you want to see the page
edge_options.add_argument("--disable-gpu")
service = Service(executable_path=edge_driver_path)

driver = webdriver.Edge(service=service, options=edge_options)

week = 1
week_url = f"https://www.pro-football-reference.com/years/2024/week_{week}.htm"
driver.get(week_url)
time.sleep(3)

# ✅ NEW CORRECT XPATH
boxscore_links = driver.find_elements(By.XPATH, '//td[@class="right gamelink"]/a')

print(f"✅ Found {len(boxscore_links)} games with boxscore links in Week {week}")

for i, link in enumerate(boxscore_links):
    href = link.get_attribute("href")
    print(f"🔗 Game {i + 1}: https://www.pro-football-reference.com{href}")

driver.quit()
