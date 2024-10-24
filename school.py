#!/usr/bin/env python
from enum import Enum, auto
from threading import Thread, Lock
import argparse
import json
import random
import requests
import string
import time


# word lists and user agents setup
with open("listfiles/1000-most-common-passwords.txt", "r") as listfile:
    common_passwords = listfile.read().split("\n")
with open("listfiles/german-nouns.txt", "r") as listfile:
    nouns_list = listfile.read().split("\n")
with open("listfiles/german-names.txt", "r") as listfile:
    names_list = listfile.read().split("\n")
with open("listfiles/blns.json", "r") as listfile:
    blns = json.load(listfile)
with open("listfiles/common-numbers.txt", "r") as listfile:
    common_numbers = listfile.read().split("\n")

# common user agents - these are just a fallback and get updated when the script is started
user_agents = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36 Edg/129.0.0.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) obsidian/1.4.14 Chrome/114.0.5735.289 Electron/25.8.1 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:130.0) Gecko/20100101 Firefox/130.0",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_6_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.6 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:127.0) Gecko/20100101 Firefox/127.0",
    "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 14; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.6613.146 Mobile Safari/537.36",
]


PasswordType = Enum(
    "PasswordType", ["RANDOM", "NAUGHTY_STRING", "COMMON", "NOUN", "NAME"]
)


def get_naughty_string():
    # we don't randomly choose from the naughty strings list as we want to be sure to
    # send each one at least once, but we randomize the order
    while True:
        random.shuffle(blns)
        for s in blns:
            yield s


naughty_string_gen = get_naughty_string()


# thread controls and statistics
running = True
success_count = 0
error_count = 0
sc_lock = Lock()
ec_lock = Lock()


# a simple dice for random True/False values with a probability
def yes_or_no(yes_prob=0.5):
    if random.random() <= yes_prob:
        return True
    return False


def get_random_username():
    # creates a random username - you will likely need to adjust this to fit your scheme
    letters = string.ascii_lowercase
    digits = string.digits
    username = "".join(random.choice(letters) for i in range(2))
    username += "".join(random.choice(digits) for i in range(2))
    username += "".join(random.choice(letters) for i in range(3))
    return username


def get_random_password():
    # generates a random password - we either pick from multiple available lists or
    # generate a random one, each with the same probability
    passtype = random.choice(list(PasswordType))
    if passtype == PasswordType.RANDOM:
        passlen = random.randint(8, 20)
        passchars = string.ascii_letters + string.digits + string.punctuation
        password = "".join(random.choice(passchars) for i in range(passlen))
        return password, passtype
    elif passtype == PasswordType.NAUGHTY_STRING:
        return next(naughty_string_gen), passtype
    elif passtype == PasswordType.COMMON:
        return random.choice(common_passwords), passtype
    elif passtype == PasswordType.NOUN:
        wordlist = nouns_list
    elif passtype == PasswordType.NAME:
        wordlist = names_list

    # if we choose from one of the word lists, we add some further variation to make it look more natural
    num_words = 2 if yes_or_no(0.2) else 1
    capitalize = yes_or_no()
    add_char_before_word = yes_or_no(0.1) # people are more likely to add them at the end
    add_char_after_word = yes_or_no(0.2)
    add_number_after_word = yes_or_no(0.5)
    add_char_after_number = yes_or_no(0.2)

    # non-exhaustive list of characters commonly present in passwords
    common_chars = "!?*$#@&%._-"

    # now generate the password using the above parameters
    password = ""
    if add_char_before_word:
        password += random.choice(common_chars)
    for i in range(num_words):
        word = random.choice(wordlist).lower()
        if capitalize:
            word = word.capitalize()
        password += word
        if (i + 1) < num_words and yes_or_no():
            # insert a character between the words
            password += random.choice("-_.")
    if add_char_after_word:
        password += random.choice(common_chars)
    if add_number_after_word:
        if yes_or_no(0.1):
            password += str(random.randint(0, 9999))
        else:
            password += random.choice(common_numbers)
    if add_char_after_number:
        password += random.choice(common_chars)

    return password, passtype


class PostThread(Thread):
    def __init__(self, args):
        Thread.__init__(self)
        self.args = args

    def run(self):
        global success_count, error_count

        # headers and payload configuration
        url = "https://phishingsite.com/login.php"
        headers = {
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Accept-Language": "en-US,en;q=0.5",
            "Connection": "keep-alive",
            "Content-Type": "application/x-www-form-urlencoded",
            "Host": "phishingsite.com",
            "Origin": "https://phishingsite.com",
            "Referer": "https://phishingsite.com/",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "same-origin",
            "Sec-Fetch-User": "?1",
            "Upgrade-Insecure-Requests": "1",
        }
        payload = {"doauth": "login", "username": "", "password": "", "login": "1"}
        user_key = "username"
        password_key = "password"

        # main loop starts here
        while True:
            username = get_random_username()
            password, passtype = get_random_password()

            if passtype == PasswordType.NAUGHTY_STRING and not self.args.use_blns:
                continue

            headers["User-Agent"] = random.choice(user_agents)
            payload[user_key] = username
            payload[password_key] = password

            # pick a random, normal-distributed sleeping time,
            # guarding against occasional negative results
            sleep_time = max(
                random.normalvariate(self.args.interval, self.args.interval / 3), 0
            )

            try:
                # Phishing sites commonly try and redirect to the real site after getting the credentials to avoid suspicion.
                # There is no need to follow these, so we instruct requests to ignore them.
                response = requests.post(
                    url, data=payload, headers=headers, allow_redirects=False
                )
                response.raise_for_status()
                status_code = response.status_code
                resp_time = response.headers["Date"].split(" ")[4]
                if (
                    passtype == PasswordType.NAUGHTY_STRING
                    and not self.args.print_naughty_strings
                ):
                    password = "(not shown)"
                print(
                    f"{resp_time} -- Request sent ({username}, {password}). Status Code: {status_code}. Waiting {sleep_time:.2f}s..."
                )
                with sc_lock:
                    success_count += 1
            except Exception as e:
                print(
                    f"Caught error during POST: {str(e)}, trying again after {sleep_time:.2f}s..."
                )
                with ec_lock:
                    error_count += 1

            if not running:
                break

            # wait for some time
            time.sleep(sleep_time)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        "-i",
        "--interval",
        metavar="NUM",
        type=int,
        help="average POST interval per thread, in seconds",
        default=30,
    )
    parser.add_argument(
        "-t",
        "--threads",
        metavar="NUM",
        type=int,
        help="number of threads to spawn",
        default=1,
    )
    parser.add_argument(
        "-b",
        "--use-blns",
        action=argparse.BooleanOptionalAction,
        help="include the Big List of Naughty Strings in the password choices",
        default=True,
    )
    parser.add_argument(
        "-p",
        "--print-naughty-strings",
        action=argparse.BooleanOptionalAction,
        help="print naughty strings to the terminal",
        default=False,
    )
    args = parser.parse_args()

    print("Fetching latest user agents... ", end="")
    try:
        response = requests.get(
            "https://raw.githubusercontent.com/microlinkhq/top-user-agents/v2.1.24/src/index.json"
        )
        response.raise_for_status()
        user_agents = json.loads(response.text)
        print("success.")
    except Exception as e:
        print(f"FAILED: {str(e)}. Using fallback user agent list.")

    print(
        f"Running with {args.threads} threads and average interval of {args.interval}s..."
    )

    threads = []
    for _ in range(args.threads):
        thread = PostThread(args)
        thread.start()
        threads.append(thread)

    try:
        threads[0].join()
    except KeyboardInterrupt:
        print("Caught keyboard interrupt, waiting for threads to finish...")
        running = False
        for t in threads:
            t.join()
        print(f"{success_count} credentials sent.")
        print(f"There were {error_count} errors.")
