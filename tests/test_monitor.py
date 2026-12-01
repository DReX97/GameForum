import tempfile
import unittest
from pathlib import Path
from datetime import datetime
from unittest.mock import patch, call

from monitor import count_failed_logins, monitor_security


class MonitoringTests(unittest.TestCase):

    #Test the counting of recent failed login attempts
    def test_count_failed_logins(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            log_file = Path(temp_dir) / 'test.log'

            log_file.write_text(
                "2026-12-01 10:56:00,000 - WARNING - Failed login attempt\n"
                "2026-12-01 10:57:00,000 - WARNING - Failed login attempt\n"
                "2026-12-01 10:58:00,000 - WARNING - Failed login attempt\n"
                "2026-12-01 10:59:00,000 - WARNING - Failed login attempt\n"
                "2026-12-01 11:00:00,000 - WARNING - Failed login attempt\n"
                "2026-12-01 10:50:00,000 - WARNING - Failed login attempt\n"
                "2026-12-01 10:59:00,000 - INFO - Successful login\n",
                encoding='utf-8'
            )

            current_time = datetime(2026, 12, 1, 11, 0, 0)

            result = count_failed_logins(log_file, current_time)

            self.assertEqual(result, 5)


    #Test the security alert and prevent repeated alerts
    def test_monitoring_alert(self):
        with patch('monitor.count_failed_logins', side_effect=[4, 5, 5]):
            with patch('monitor.sleep', side_effect=[None, None, KeyboardInterrupt]):
                with patch('builtins.print') as output:
                    with self.assertRaises(KeyboardInterrupt):
                        monitor_security()

        self.assertEqual(output.call_args_list, [
            call("GameForum security monitoring started."),
            call("Failed login attempts: 4"),
            call("Failed login attempts: 5"),
            call("SECURITY ALERT: Multiple failed login attempts detected!"),
            call("Failed login attempts: 5")
        ])


if __name__ == '__main__':
    unittest.main()