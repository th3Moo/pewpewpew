import os
import hashlib
import json
import time
import logging
import argparse

logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s: %(message)s')

class FileIntegrityMonitor:
    """
    A conceptual example of a File Integrity Monitor.
    This tool demonstrates how to monitor files for changes using hash comparisons.

    WARNING: This tool is for educational and ethical hacking purposes ONLY.
    Unauthorized monitoring of systems can have legal implications. Use responsibly.
    The developer is not responsible for any misuse or damage caused by this software.
    """

    def __init__(self, target_directory, database_file="file_integrity.json", exclude_paths=None):
        self.target_directory = target_directory
        self.database_file = database_file
        self.baseline = {}
        self.exclude_paths = [os.path.abspath(p) for p in exclude_paths] if exclude_paths else []
        self._load_baseline()

    def _calculate_file_hash(self, filepath, hash_algorithm='sha256'):
        """Calculates the hash of a file."""
        hasher = hashlib.new(hash_algorithm)
        try:
            with open(filepath, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b''):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except FileNotFoundError:
            logging.warning(f"File not found during hash calculation: {filepath}")
            return None
        except PermissionError:
            logging.warning(f"Permission denied to read file: {filepath}")
            return None
        except IOError as e:
            logging.error(f"I/O error while calculating hash for {filepath}: {e}")
            return None
        except Exception as e:
            logging.error(f"Unexpected error calculating hash for {filepath}: {e}")
            return None

    def _is_excluded(self, filepath):
        """Checks if a filepath should be excluded from monitoring."""
        abs_filepath = os.path.abspath(filepath)
        for excluded_path in self.exclude_paths:
            if abs_filepath.startswith(excluded_path):
                return True
        return False

    def _load_baseline(self):
        """Loads the baseline hashes from the database file."""
        if os.path.exists(self.database_file):
            try:
                with open(self.database_file, 'r') as f:
                    self.baseline = json.load(f)
                logging.info(f"Loaded baseline from {self.database_file}")
            except json.JSONDecodeError as e:
                logging.error(f"Error decoding JSON from {self.database_file}: {e}. Baseline might be corrupted. Starting with empty baseline.")
                self.baseline = {}
            except IOError as e:
                logging.error(f"I/O error loading baseline from {self.database_file}: {e}. Starting with empty baseline.")
                self.baseline = {}
            except Exception as e:
                logging.error(f"Unexpected error loading baseline from {self.database_file}: {e}. Starting with empty baseline.")
                self.baseline = {}
        else:
            logging.info("No existing baseline found. A new one will be created upon first scan.")

    def _save_baseline(self):
        """Saves the current baseline hashes to the database file."""
        try:
            with open(self.database_file, 'w') as f:
                json.dump(self.baseline, f, indent=4)
            logging.info(f"Saved baseline to {self.database_file}")
        except IOError as e:
            logging.error(f"I/O error saving baseline to {self.database_file}: {e}")
        except Exception as e:
            logging.error(f"Unexpected error saving baseline to {self.database_file}: {e}")

    def create_baseline(self):
        """Creates an initial baseline of file hashes for the target directory."""
        logging.info(f"Creating baseline for directory: {self.target_directory}")
        new_baseline = {}
        for root, _, files in os.walk(self.target_directory):
            for file in files:
                filepath = os.path.join(root, file)
                if self._is_excluded(filepath):
                    logging.debug(f"Excluding {filepath} from baseline creation.")
                    continue
                file_hash = self._calculate_file_hash(filepath)
                if file_hash:
                    new_baseline[filepath] = file_hash
        self.baseline = new_baseline
        self._save_baseline()
        logging.info("Baseline creation complete.")

    def check_integrity(self):
        """Checks the integrity of files against the established baseline."""
        logging.info(f"Checking integrity of directory: {self.target_directory}")
        changes_detected = False
        current_state = {}

        # Check for modified and new files
        for root, _, files in os.walk(self.target_directory):
            for file in files:
                filepath = os.path.join(root, file)
                if self._is_excluded(filepath):
                    logging.debug(f"Excluding {filepath} from integrity check.")
                    continue
                current_hash = self._calculate_file_hash(filepath)
                current_state[filepath] = current_hash

                if filepath not in self.baseline:
                    if current_hash:
                        logging.warning(f"[NEW FILE] {filepath}")
                        changes_detected = True
                elif self.baseline[filepath] != current_hash:
                    logging.warning(f"[MODIFIED] {filepath}")
                    changes_detected = True

        # Check for deleted files
        for filepath in self.baseline:
            if self._is_excluded(filepath):
                logging.debug(f"Excluding {filepath} from deleted file check.")
                continue
            if filepath not in current_state:
                logging.warning(f"[DELETED] {filepath}")
                changes_detected = True

        if not changes_detected:
            logging.info("No integrity violations detected.")
        else:
            logging.info("Integrity check complete. Changes detected.")

    def start_monitoring(self, interval=60):
        """Starts continuous monitoring of the target directory."""
        logging.info(f"Starting continuous monitoring of {self.target_directory} every {interval} seconds.")
        try:
            while True:
                self.check_integrity()
                time.sleep(interval)
        except KeyboardInterrupt:
            logging.info("Monitoring stopped by user.")
        except Exception as e:
            logging.error(f"An unexpected error occurred during monitoring: {e}")

if __name__ == "__main__":
    # Legal Warning
    print("--------------------------------------------------------------------")
    print("WARNING: This tool is for educational and ethical hacking purposes ONLY.")
    print("Unauthorized monitoring of systems can have legal implications. Use responsibly.")
    print("The developer is not responsible for any misuse or damage caused by this software.")
    print("--------------------------------------------------------------------\n")

    parser = argparse.ArgumentParser(description="File Integrity Monitor.")
    parser.add_argument("--directory", required=True, help="Directory to monitor.")
    parser.add_argument("--database", default="file_integrity.json", help="Database file to store baseline hashes.")
    parser.add_argument("--create_baseline", action="store_true", help="Create a new baseline for the directory.")
    parser.add_argument("--check_integrity", action="store_true", help="Perform a one-time integrity check.")
    parser.add_argument("--monitor", action="store_true", help="Start continuous monitoring.")
    parser.add_argument("--interval", type=int, default=60, help="Monitoring interval in seconds (for --monitor mode).")
    parser.add_argument("--exclude", nargs='*', help="Paths to exclude from monitoring (e.g., --exclude /path/to/logs /path/to/temp).")

    args = parser.parse_args()

    monitor = FileIntegrityMonitor(args.directory, args.database, args.exclude)

    if args.create_baseline:
        monitor.create_baseline()
    elif args.check_integrity:
        monitor.check_integrity()
    elif args.monitor:
        monitor.start_monitoring(args.interval)
    else:
        print("Please specify an action: --create_baseline, --check_integrity, or --monitor.")
        parser.print_help()