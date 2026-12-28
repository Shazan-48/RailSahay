from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime
import time


def get_next_station(train_no, date):
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=chrome_options)

    try:
        driver.get("https://enquiry.indianrail.gov.in/mntes/")

        wait = WebDriverWait(driver, 30)

        train_input = wait.until(
            EC.element_to_be_clickable((By.ID, "trainNo"))
        )

        train_input.clear()
        train_input.send_keys(str(train_no))
        train_input.send_keys(Keys.ENTER)

        # Convert input date:
        # 2026-08-11 -> 11-Aug-2026
        target_date = datetime.strptime(
            date, "%Y-%m-%d"
        ).strftime("%d-%b-%Y")

        # Website href:
        # #train11-aug-2026
        href_date = target_date.lower()

        # Click requested date
        date_tab = wait.until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    f"//a[@data-bs-toggle='tab' "
                    f"and normalize-space(.)='{target_date}' "
                    f"and @href='#train{href_date}']"
                )
            )
        )

        driver.execute_script(
            "arguments[0].click();",
            date_tab
        )

        # Existing logic
        wait.until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    "//span[contains(@class,'w3-round') "
                    "and contains(normalize-space(.),'PF')]"
                )
            )
        )

        time.sleep(2)

        station_containers = driver.find_elements(
            By.XPATH,
            "//div[contains(@class,'w3-container') "
            "and .//span[contains(@class,'w3-round') "
            "and contains(normalize-space(.),'PF')]]"
        )

        station_data = []

        for container in station_containers:
            try:
                station = container.find_element(
                    By.XPATH,
                    ".//span/font/b[1]"
                ).text.strip()

                platform = container.find_element(
                    By.XPATH,
                    ".//span[contains(@class,'w3-round') "
                    "and contains(normalize-space(.),'PF')]"
                ).text.strip()

                if station and platform:
                    station_data.append((station, platform))


            except Exception:
                continue

        for station, platform in station_data:
            if "*" in platform:
                print(
                    f"NEXT STATION: {station} | "
                    f"PLATFORM: {platform}"
                )
                return station

        print("Next station could not be determined.")
        return None

    except Exception as e:
        print(f"Error tracking train {train_no}: {e}")
        return None

    finally:
        driver.quit()


# --------------------------------------------------
# Terminal input
# --------------------------------------------------


