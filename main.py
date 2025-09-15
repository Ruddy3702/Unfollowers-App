import time
from operator import contains
from selenium.webdriver.common.keys import Keys
from selenium import webdriver
from selenium.common.exceptions import TimeoutException, ElementClickInterceptedException
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.common.by import By
import os
import random

SIMILAR_ACCOUNT = "ACCOUNT YOU WANT TO SCRAPE"
USERNAME = "BOT USER"
PASSWORD = "BOT PASSWORD"

class InstaFollower:
    def __init__(self):
        self.follower_list = []
        self.following_list = []
        self.unfollowers_list = []
        user_data_dir = os.path.join(os.getcwd(), "chrome_profile")
        chrome_options = webdriver.ChromeOptions()
        chrome_options.add_experimental_option("detach", True)
        chrome_options.add_argument(f"--user-data-dir={user_data_dir}")
        self.driver = webdriver.Chrome(options= chrome_options)
        self.wait = WebDriverWait(self.driver, 10)
        self.long_wait = WebDriverWait(self.driver, 60)

    def login(self):
        #OPEN THE LOGIN PAGE
        self.driver.get(url= "https://www.instagram.com/accounts/login/")
        try:
            #INPUT ALL FIELDS AND SUBMIT
            username = self.wait.until(ec.presence_of_element_located((By.CSS_SELECTOR, "input[name='username']")))
            username.send_keys(USERNAME)
            password = self.driver.find_element(By.CSS_SELECTOR, "input[name='password']")
            password.send_keys(PASSWORD)
            login_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            login_button.click()
            #ADDITIONAL POP UPS
            save_login_decline = self.wait.until(ec.presence_of_element_located((By.XPATH,
                                                                                    "//div[contains(text(), 'Not now')]")))
            save_login_decline.click()
        except TimeoutException:
            print("Logged in Already")

    def open_followers(self, account_name):
        self.driver.get(url= f"https://www.instagram.com/{account_name}/")
        follower_button = self.wait.until(ec.presence_of_element_located((By.XPATH,"//ul/li[2]/div/a")))
        follower_button.click()

    def open_following(self, account_name):
        # OPEN FOLLOWING
        self.driver.get(url=f"https://www.instagram.com/{account_name}/")
        following_button = self.wait.until(ec.presence_of_element_located((By.XPATH, "//ul/li[3]/div/a")))
        following_button.click()

    def scroll(self):
        last_height = self.driver.execute_script("return arguments[0].scrollHeight", self.long_wait.until(
            ec.presence_of_element_located((By.XPATH,
                                            "/html/body/div[4]/div[2]/div/div/div[1]/div/div[2]/div/div/div/div/div[2]/div/div/div[3]"))))
        while True:
            # SCROLL TO END OF LOADED LIST
            self.driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", self.long_wait.until(
                ec.presence_of_element_located((By.XPATH,
                                                "/html/body/div[4]/div[2]/div/div/div[1]/div/div[2]/div/div/div/div/div[2]/div/div/div[3]"))))

            # SCROLL BY 500PX
            # self.driver.execute_script("arguments[0].scrollTop += 500;", self.long_wait.until(
            #     ec.presence_of_element_located((By.XPATH,
            #                                     "/html/body/div[4]/div[2]/div/div/div[1]/div/div[2]/div/div/div/div/div[2]/div/div/div[3]"))))

            # WAIT FOR FOLLOWERS TO LOAD
            time.sleep(random.randint(2,4))
            new_height = self.driver.execute_script("return arguments[0].scrollHeight", self.long_wait.until(
                ec.presence_of_element_located((By.XPATH,
                                                "/html/body/div[4]/div[2]/div/div/div[1]/div/div[2]/div/div/div/div/div[2]/div/div/div[3]"))))
            if new_height == last_height:
                break
            last_height = new_height

    def user_check(self):
        self.open_followers(SIMILAR_ACCOUNT)
        #SCROLL 5 TIMES AS IT KEEPS UPDATING THE LOCATION OF THE LAST INDEX - EXPLAIN BETTER
        for i in range(10):
            print(i)
            self.scroll()

        #GET ALL FOLLOWER USERNAMES
        follower_usernames = self.wait.until(ec.presence_of_all_elements_located((By.XPATH,'//div/span/div/a/div/div/span')))
        for username in follower_usernames:
            self.follower_list.append(username.text.strip().lower())

        #CLOSE FOLLOWERS POPUP
        self.driver.find_element(By.CLASS_NAME, "_abm0").click()

        self.open_following(SIMILAR_ACCOUNT)

        for i in range(10):
            print(i)
            self.scroll()

        #GET ALL FOLLOWING USERNAMES
        following_usernames = self.wait.until(ec.presence_of_all_elements_located((By.XPATH,'//div/span/div/a/div/div/span')))
        for username in following_usernames:
            self.following_list.append(username.text.strip().lower())

        print(f"Total followers scraped: {len(self.follower_list)}")
        print(f"Total following scraped: {len(self.following_list)}")

        for user in self.following_list:
            if user in self.follower_list:
                print(f"{user} follows you back.")
                pass
            elif user not in self.follower_list:
                self.unfollowers_list.append(user)
                print(f"{user} does not follow you back.")

    def save_to_file(self):
        with open(file=f"{SIMILAR_ACCOUNT} details", mode= "w") as file:
            file.write(f"{SIMILAR_ACCOUNT} follows {len(self.follower_list)} people and has a following of {len(self.following_list)}\n")
            for i in range(len(self.unfollowers_list)):
                content = file.write(f"{self.unfollowers_list[i]}\n")

    def unfollow_users(self):
        self.open_following(SIMILAR_ACCOUNT)

        for i in range(10):
            print(i)
            self.scroll()

        for user in self.unfollowers_list:
            try:
                #PRESS FOLLOWING BUTTON USING USERNAME
                follow_button = self.wait.until(ec.element_to_be_clickable((By.XPATH,
                f'//a[@href="/{user}/"]/ancestor::div[contains(@class,"x9f619")]//button[.//div[text()="Following"]]')))
                follow_button.click()

                # CONFIRM UNFOLLOW
                confirm_btn = self.wait.until(ec.element_to_be_clickable((By.XPATH, '//button[text()="Unfollow"]')))
                confirm_btn.click()
                print(f"Unfollowed {user}")
                #DONT WANT A BOT FLAG
                time.sleep(2)
            except Exception as e:
                print(f"Could not unfollow {user}: {e}")


bot = InstaFollower()
bot.login()
bot.user_check()
bot.save_to_file()
bot.unfollow_users()