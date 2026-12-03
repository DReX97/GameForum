# GameForum
A secure gaming forum developed for Secure Application Programming module at NCI (National College of Ireland).

The purpose of this project is to demonstrate common web application vulnerabilities and their corresponding security mitigations.

## Technologies used

- Python
- Flask
- SQLite
- HTML and Jinja2
- JavaScript

## Features

- User registration, login and logout
- Browse and search discussions
- Create discussion posts
- Posts comments
- Security logging and monitoring (for the secure branch)

## GitHub Branches

- Main: Initial application development
- Insecure: Application containing intentional vulnerabilities
- Secure: Application containing security mitigation

## Installation and Configuration

1. Clone the repo:

git clone https://github.com/DReX97/GameForum.git

2. Navigate to the project directory:

cd GameForum

3. Switch to the secure branch:

git switch secure

4. Create a virtual enviroment:

python -m venv .venv

5. Activate the virtual enviroment on Windows:

.\.venv\Scripts\Activate.ps1

6. Install the required dependencies:

 python -m pip install -r requirements.txt

7. Run the application:

python -m flask --app gameforum run

8. Open http://127.0.0.1:5000/ in your browser.

The SQLite database is automatically created when the application starts.

## Running the Insecure version

Stop the application using Ctrl + C.

Switch to the insecure branch: 
git switch insecure

Run the application:
python -m flask --app gameforum run

The insecure version contains intentional vulnerabilities and should only be used locally with dummy data for educational purposes.

## Automated Testing

Switch to the secure branch before running the tests.

Run the functional and security tests:
python -m unittest discover -s tests -v

## Browser Automation Testing

Install Chromium:
python -m playwright install chromium

Keep GameForum running and open a separate terminal with the virtual enviroment activated.

Run the browser tests:
python -m pytest browser_tests -v --headed

## Security Logging and Monitoring

Security related events are recorded in logs/security.log.

To start the monitoring script, keep the secure version running and open a separate terminal with the virtual enviroment activated.

python monitor.py

A security alert is generated when 5 or more failed login attempts are detected within 5 minutes.

## Limitations

GameForum is developed for educational purposes and is not intended for production use.


