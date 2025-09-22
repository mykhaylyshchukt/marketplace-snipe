import subprocess
import logging
import time
import config

# Set up logging using the path from our config file
logging.basicConfig(filename=config.STATUS_LOG_FILE, 
                    level=logging.DEBUG, 
                    format='%(asctime)s %(levelname)s %(message)s')

class ScriptMonitor:
    """A class to monitor a script and restart it if it stops."""
    def __init__(self, script_path: str, restart_delay: int):
        """
        Initializes the monitor.

        Args:
            script_path (str): The path to the python script to monitor.
            restart_delay (int): Seconds to wait before restarting the script.
        """
        self.script_path = script_path
        self.restart_delay = restart_delay

    def run(self):
        """Starts the monitoring loop."""
        logging.info(f"Monitoring of '{self.script_path}' started...")
        while True:
            process = None
            try:
                # Start the target script as a subprocess
                process = subprocess.Popen(['python', self.script_path])
                logging.info(f"Script '{self.script_path}' started successfully with PID {process.pid} at {time.ctime()}")
                
                # Wait for the process to complete
                process.wait()  

                # Log the process exit status
                if process.returncode == 0:
                    logging.info(f"Script exited cleanly with code {process.returncode} at {time.ctime()}.")
                else:
                    logging.warning(f"Script exited with code {process.returncode} at {time.ctime()}.")

            except FileNotFoundError:
                logging.critical(f"Error: The script '{self.script_path}' was not found. Please check the path.")
                break # Stop monitoring if the file doesn't exist
            except Exception as e:
                logging.error(f"An error occurred while managing the script: {e}", exc_info=True)
            
            logging.info(f"Restarting script in {self.restart_delay} seconds.")
            time.sleep(self.restart_delay)

if __name__ == '__main__':
    # The script to be monitored is main.py
    PARSER_SCRIPT = 'main.py'

    # Create an instance of the monitor and run it
    monitor = ScriptMonitor(
        script_path=PARSER_SCRIPT, 
        restart_delay=config.MONITOR_RESTART_DELAY_SECONDS
    )
    monitor.run()
