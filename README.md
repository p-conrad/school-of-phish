# School of Phish 🐟🐟🐟

One day, as I was sitting at my desk in the computer science
department of my university doing computer scientist things, a
mysterious researcher reached out to me with a strange email:
_“Your paycheck calendar for 2022 is ready and can be accessed on the
following site: [LINK].”_

Curious, I clicked the link and found myself on a page that closely
resembled the login form of my university, though the URL was
suspiciously off. It was clear: this was a phishing attempt, likely an
exercise in gathering real-world login data for some kind of
cybersecurity experiment—strictly confidential, of course, and surely
to be deleted after publishing their findings.

With nothing new to learn from this tired tactic, I went on with my
day. It was probably just another low-stakes experiment, destined for
a minor publication—or, who knows, one of those conferences in
vacation hotspots where researchers pretend to do serious work.

Still, I couldn’t quite shake the thought: What if I helped them make
their experiment a little more exciting? After all, they had already
gone through the trouble of setting up their test system, and it
seemed only fair to join in and contribute. Surely, they wouldn’t mind
if I lent a helping hand.

Cybersecurity, after all, is a constant arms race between attackers
and defenders. If I took the defenders' side, I could add some noise
to their experiment, perhaps sending fake credentials every now and
then to make it harder for them to distinguish real data from fake. Or
maybe I could stress-test their system a bit to evaluate its
robustness. After all, an attacker wouldn’t want to leave any openings
for the defenders to exploit, right? With a joint effort like this, we
might even stumble upon something novel and publish-worthy.

And so, excited by the prospect of new insights, I set out to do my
part in this research effort—leading to the creation of this project.


## About This Project

**School of Phish** is a Python-based project designed to simulate
realistic-looking user behavior in response to phishing attempts. The
script generates fake credentials using common password patterns and
other strategies that mimic typical user habits. It then sends these
credentials to a target server at random intervals, aiming to flood
phishing systems with false data. As an additional humorous element,
it includes the "[Big List of Naughty
Strings](https://github.com/minimaxir/big-list-of-naughty-strings/)"
to see how well phishing systems handle unexpected input. This
approach not only challenges the robustness of phishing
infrastructures but also aims to dilute the usefulness of stolen data,
making it harder for attackers to identify real credentials. The goal
of this project is to explore strategies that can enhance
cybersecurity defenses through realistic data simulation.

The name "School of Phish" draws inspiration from the behavior of real
fish that form large groups, or schools, as a defensive strategy
against predators. It also highlights the educational and exploratory
aspect of the project, treating it as a learning opportunity to better
understand and challenge phishing tactics.


## How it Works

Upon starting, this script first attempts to fetch an up-to-date list
of common user agents from [this
site](https://microlink.io/user-agents)). If this fails, it will fall
back to a built-in default list. In each iteration, it randomly
selects a user agent from the list, generates random user credentials,
and sends this data to a specified target system.

To create realistic-looking passwords, the script employs several
strategies, loosely based on the analysis of past data breaches:

* Choosing from the 1,000 most common passwords (sourced
  [here](https://lucidar.me/en/security/list-of-1000-most-common-passwords/).
  This is a straightforward approach, though it's somewhat anglo-centric.
* Selecting German nouns or common names. This involves a list of
  common surnames sourced from publicly available census data from
  the city of Cologne, along with a list of common German nouns
  adapted from a language-learning site.
* Generating a completely random password, similar to those created by
  password managers.

If a password is selected from the names or nouns list, additional
transformations are applied to increase variability and realism:

* Occasionally combining two words, with or without a special
  character (such as `-`, `_`, or `.`) in between.
* Randomizing the capitalization of the first letter of each word.
* Appending a random number to the end of the password. This number is
  not _truly_ random; humans tend to use patterns, often influenced by
  convenience or significance. Common examples include:
  * One digit: "Just let me set my password already."
  * Two digits: "I was this old at the time."
  * Three digits: "Look how fast I can type this."
  * Four digits: "My account was created in this year."
  To achieve this, the script includes a curated list of commonly used
  numbers while preserving a small chance of choosing a truly random
  number. Part of this list is sourced from the "[four-digit PIN codes
  sorted by
  frequency](https://github.com/danielmiessler/SecLists/blob/master/Passwords/Common-Credentials/four-digit-pin-codes-sorted-by-frequency-withcount.csv)"
  list.
* Adding special characters, often at the end, to satisfy typical
  security requirements. Most are chosen from a narrow set, with the
  exclamation mark being particularly common, thus adding very little
  to password security.

_(As a side note, these findings are why NIST advises against imposing
strict password composition rules in their [latest
guidelines](https://pages.nist.gov/800-63-3/sp800-63b.html)._

After generating a username and password, the script submits them
using Python's `requests` library. It tracks successful and failed
attempts, displaying the summary upon exit. The script then pauses for
a randomly chosen, normally distributed duration (defaulting to an
average of 30 seconds) before repeating the process.

The script can also spawn multiple threads for sending credentials,
though the default is just one.


## Using This Script

If you want to use this script, the first step is figuring out what
request to send to the site:

1. Open your browser and navigate to the site in question (exercise
   caution).
2. Open the developer tools (right-click -> _Inspect_), and go to the
   "Network" tab.
3. Enter some credentials (not real ones) into the form and submit
   them.
4. A POST request should appear at the top of the list. Open it and
   copy the target URL, headers, and body into the script. Use the
   request data, not the response data.
5. Adjust the `user_key` and `password_key` variables to match the
   format of your payload.
6. Remove the `Content-Length` key from the header data, as this value
   changes dynamically with the length of the credential data. The
   `requests` library will handle this automatically.

Also, adjust the `get_random_username` function to match your desired
naming scheme.

Further customization options:

* Use your own word lists. Since this project was created in Germany,
  it uses German words and names. Depending on your needs, you might
  want to replace them with lists in your native language or add extra
  lists, adjusting the code as necessary.
* Modify the password generation algorithm to comply with the password
  policies of your organization.

This project should work out of the box with a standard Python
installation, with no additional libraries required. The minimum
Python version is `3.9`, as the script uses a feature from `argparse`
introduced in that version.

The script can be started by running `./school.py`. The following
command-line arguments are supported:

* `-i`, `--interval`: Average POST interval per thread in seconds
  (default: 30).
* `-t`, `--threads`: Number of threads to spawn (default: 1).
* `-b`, `--use-blns` or `--no-use-blns`: Whether to include the Big
  List of Naughty Strings in password selection (default: yes).
* `-p`, `--print-blns` or `--no-print-blns`: Whether to print naughty
  strings to the console (default: no, as it may garble the terminal
  output).
* `-h`, `--help`: Print a help message.


## Disclaimer

**This script is intended for educational purposes and
ethical security testing only. Please use this tool responsibly,
adhering to all applicable laws end ethical guidelines. The author
assumes no liability for any misuse of the script.**

The script is not designed to encourage or facilitate unethical
behavior. Keep in mind that many phishing sites are operated by
malicious actors who may host their systems on compromised
infrastructure. Using this script irresponsibly could cause harm to
legitimate businesses or private individuals and may result in legal
consequences.


## References

The following resources were valuable in the development of
this project:

* [SecLists](https://github.com/danielmiessler/SecLists) — A
  comprehensive collection of security-related lists. It was
  particularly useful for gaining insights into common password trends
  and patterns.
* [Philippe Lucidarme's blog](https://lucidar.me/en/) — Provided a
  list of the 1000 most common passwords used in this script.
* [Cologne's open data portal](https://www.offenedaten-koeln.de/) —
  Source of the list of common German surnames.
* [Big List of Naughty
  Strings](https://github.com/minimaxir/big-list-of-naughty-strings/)
  — A resource for testing system robustness with edge-case inputs.
* [Microlink's User agents](https://microlink.io/user-agents) — A
  self-updating list of common user agents, ensuring accurate user
  behavior simulation.


## License

The contents of this repository are licensed under the conditions of
the [MIT License](LICENSE.md).
