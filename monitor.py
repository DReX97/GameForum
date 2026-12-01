from pathlib import Path
from datetime import datetime, timedelta
from time import sleep

LOG_FILE = Path(__file__).resolve().parent/'logs'/'security.log'
FAILED_LOGIN_LIMIT = 5
TIME_WINDOW = 5
CHECK_INTERVAL = 5

#Count failed login attempts within the last 5 minutes
def count_failed_logins(log_file, current_time):
    failed_attempts = 0
    start_time = current_time - timedelta(minutes=TIME_WINDOW)

    with log_file.open('r', encoding='utf-8') as file:
        for line in file:
            #split the log entry into timestamp, level and message
            parts = line.strip().split(' - ', 2)

            if len(parts) != 3:
                continue

            timestamp, level, message = parts
            #only check failed login attempts
            if level != "WARNING":
                continue

            if message.rstrip('.') != "Failed login attempt":
                continue
            #convert the timestamp into a datetime object
            try:
                event_time = datetime.strptime(
                    timestamp, '%Y-%m-%d %H:%M:%S,%f'
                )
            except ValueError:
                continue

            if start_time <= event_time <= current_time:
                failed_attempts += 1

    return failed_attempts


#Continuously monitor security events
def monitor_security():
    print("GameForum security monitoring started.")
    alert_active = False

    while True:
        try:
            failed_attempts = count_failed_logins(
                LOG_FILE, datetime.now()
            )

            print(f"Failed login attempts: {failed_attempts}")

            if failed_attempts >= FAILED_LOGIN_LIMIT:
                #prevent repeated alerts for the same ongoing incident
                if not alert_active:
                    print("SECURITY ALERT: Multiple failed login attempts detected!")
                    alert_active = True
            else:
                alert_active = False

        except OSError:
            print("Unable to read security log file.")

        sleep(CHECK_INTERVAL)


if __name__ == '__main__':
    try:
        monitor_security()
    except KeyboardInterrupt:
        print("\nSecurity monitoring stopped.")