import argparse
import os
import shutil
import datetime
import time
import random
import subprocess

class AntiForensicsTool:
    def __init__(self):
        pass

    def _overwrite_file(self, file_path, passes, wipe_method):
        file_size = os.path.getsize(file_path)
        with open(file_path, 'r+b') as f:
            for i in range(passes):
                print(f"  Overwrite pass {i + 1}/{passes} with {wipe_method}...")
                f.seek(0)
                if wipe_method == "zero":
                    f.write(b'\x00' * file_size)
                elif wipe_method == "random":
                    f.write(os.urandom(file_size))
                elif wipe_method == "one":
                    f.write(b'\xFF' * file_size)
                elif wipe_method == "dod": # DoD 5220.22-M (3-pass)
                    if i == 0: # Pass 1: Write a fixed character (e.g., 0x00)
                        f.write(b'\x00' * file_size)
                    elif i == 1: # Pass 2: Write the complement (0xFF)
                        f.write(b'\xFF' * file_size)
                    elif i == 2: # Pass 3: Write random characters
                        f.write(os.urandom(file_size))
                elif wipe_method == "gutmann": # Gutmann (simplified 3-pass for demonstration)
                    if i == 0: # Pass 1: Random
                        f.write(os.urandom(file_size))
                    elif i == 1: # Pass 2: Zero
                        f.write(b'\x00' * file_size)
                    elif i == 2: # Pass 3: One
                        f.write(b'\xFF' * file_size)
                f.flush()
                os.fsync(f.fileno())

    def secure_delete(self, file_path, passes=3, wipe_method="random"):
        """Securely deletes a file by overwriting its content multiple times with specified method."""
        if not os.path.exists(file_path):
            print(f"Error: File not found at '{file_path}'.")
            return False

        print(f"\n--- Securely Deleting: {file_path} using {wipe_method.upper()} method ---")
        
        if wipe_method == "dod" and passes < 3:
            print("Warning: DoD 5220.22-M method typically requires 3 passes. Adjusting passes to 3.")
            passes = 3
        elif wipe_method == "gutmann" and passes < 3:
            print("Warning: Gutmann method (simplified) typically requires 3 passes. Adjusting passes to 3.")
            passes = 3

        try:
            self._overwrite_file(file_path, passes, wipe_method)
            os.remove(file_path)
            print(f"Successfully and securely deleted '{file_path}'.")
            return True
        except Exception as e:
            print(f"Error during secure deletion of '{file_path}': {e}")
            return False

    def secure_delete_directory(self, directory_path, passes=3, wipe_method="random"):
        """Securely deletes all files within a directory and then removes the directory."""
        if not os.path.isdir(directory_path):
            print(f"Error: Directory not found at '{directory_path}'.")
            return False

        print(f"\n--- Securely Deleting Directory: {directory_path} using {wipe_method.upper()} method ---")
        for root, _, files in os.walk(directory_path):
            for file in files:
                file_path = os.path.join(root, file)
                self.secure_delete(file_path, passes, wipe_method)
        try:
            shutil.rmtree(directory_path)
            print(f"Successfully removed directory '{directory_path}'.")
            return True
        except Exception as e:
            print(f"Error removing directory '{directory_path}': {e}")
            return False

    def metadata_manipulation(self, file_path, new_creation_time=None, new_modification_time=None, new_access_time=None, randomize=False):
        """Manipulates the creation, modification, and access times of a file, or randomizes them."""
        if not os.path.exists(file_path):
            print(f"Error: File not found at '{file_path}'.")
            return False

        print(f"\n--- Manipulating Metadata for: {file_path} ---")
        original_stat = os.stat(file_path)
        original_ctime = datetime.datetime.fromtimestamp(original_stat.st_ctime)
        original_mtime = datetime.datetime.fromtimestamp(original_stat.st_mtime)
        original_atime = datetime.datetime.fromtimestamp(original_stat.st_atime)

        print(f"Original Creation Time: {original_ctime}")
        print(f"Original Modification Time: {original_mtime}")
        print(f"Original Access Time: {original_atime}")

        if randomize:
            # Generate random timestamps within a reasonable range (e.g., last 5 years)
            random_seconds_ago = random.randint(0, 5 * 365 * 24 * 3600)
            random_time = datetime.datetime.now() - datetime.timedelta(seconds=random_seconds_ago)
            atime = random_time.timestamp()
            mtime = random_time.timestamp()
        else:
            atime = new_access_time.timestamp() if new_access_time else original_stat.st_atime
            mtime = new_modification_time.timestamp() if new_modification_time else original_stat.st_mtime

        try:
            os.utime(file_path, (atime, mtime))
            print("Modification and Access times updated.")
            updated_stat = os.stat(file_path)
            print(f"New Modification Time: {datetime.datetime.fromtimestamp(updated_stat.st_mtime)}")
            print(f"New Access Time: {datetime.datetime.fromtimestamp(updated_stat.st_atime)}")
            return True
        except Exception as e:
            print(f"Error manipulating metadata for '{file_path}': {e}")
            return False

    def clear_logs(self, log_file_path):
        """Clears the content of a specified log file."""
        if not os.path.exists(log_file_path):
            print(f"Error: Log file not found at '{log_file_path}'.")
            return False

        print(f"\n--- Clearing Log File: {log_file_path} ---")
        try:
            with open(log_file_path, 'w') as f:
                f.write("")
            print(f"Successfully cleared log file '{log_file_path}'.")
            return True
        except Exception as e:
            print(f"Error clearing log file '{log_file_path}': {e}")
            return False

    def clear_windows_event_logs(self, log_names=None):
        """Clears specified Windows Event Logs or all common logs if none are specified."""
        print("\n--- Clearing Windows Event Logs ---")
        if os.name != 'nt':
            print("This function is only applicable to Windows operating systems.")
            return False

        common_logs = ["Application", "Security", "System", "Setup", "ForwardedEvents"]
        logs_to_clear = log_names if log_names else common_logs

        success = True
        for log in logs_to_clear:
            try:
                print(f"Attempting to clear '{log}' event log...")
                subprocess.run(["wevtutil", "cl", log], check=True, capture_output=True, text=True)
                print(f"Successfully cleared '{log}' event log.")
            except subprocess.CalledProcessError as e:
                print(f"Error clearing '{log}' event log: {e.stderr.strip()}")
                success = False
            except FileNotFoundError:
                print("Error: 'wevtutil' command not found. Ensure it's in your system PATH.")
                success = False
        return success

    def timeline_alteration(self, directory_path, days_offset=0, hours_offset=0, minutes_offset=0, set_specific_time=None):
        """Alters the modification and access times of all files in a directory by an offset or to a specific time."""
        if not os.path.isdir(directory_path):
            print(f"Error: Directory not found at '{directory_path}'.")
            return False

        print(f"\n--- Altering Timelines in: {directory_path} ---")
        
        success = True
        for root, _, files in os.walk(directory_path):
            for file in files:
                file_path = os.path.join(root, file)
                try:
                    if set_specific_time:
                        new_timestamp = set_specific_time.timestamp()
                        os.utime(file_path, (new_timestamp, new_timestamp))
                        print(f"Set timestamp for '{file_path}' to {set_specific_time}.")
                    else:
                        offset_seconds = (days_offset * 24 * 3600) + (hours_offset * 3600) + (minutes_offset * 60)
                        current_stat = os.stat(file_path)
                        new_atime = current_stat.st_atime + offset_seconds
                        new_mtime = current_stat.st_mtime + offset_seconds
                        os.utime(file_path, (new_atime, new_mtime))
                        print(f"Altered timestamp for '{file_path}' by offset.")
                except Exception as e:
                    print(f"Error altering timestamp for '{file_path}': {e}")
                    success = False
        print(f"Timeline alteration completed for '{directory_path}'.")
        return success


    def clear_shell_history(self):
        """Clears shell history for common shells (Bash, PowerShell)."""
        print("\n--- Clearing Shell History ---")
        success = True

        # Clear Bash history (Linux/WSL)
        bash_history_path = os.path.expanduser("~/.bash_history")
        if os.path.exists(bash_history_path):
            try:
                with open(bash_history_path, 'w') as f:
                    f.write("")
                print(f"Successfully cleared Bash history at '{bash_history_path}'.")
            except Exception as e:
                print(f"Error clearing Bash history: {e}")
                success = False
        else:
            print("Bash history file not found.")

        # Clear PowerShell history (Windows)
        powershell_history_path = os.path.expanduser("~\\AppData\\Roaming\\Microsoft\\Windows\\PowerShell\\PSReadline\\ConsoleHost_history.txt")
        if os.path.exists(powershell_history_path):
            try:
                with open(powershell_history_path, 'w') as f:
                    f.write("")
                print(f"Successfully cleared PowerShell history at '{powershell_history_path}'.")
            except Exception as e:
                print(f"Error clearing PowerShell history: {e}")
                success = False
        else:
            print("PowerShell history file not found.")

        return success

    def clear_temp_files(self):
        """Clears temporary files from common locations."""
        print("\n--- Clearing Temporary Files ---")
        success = True

        temp_dirs = []
        if os.name == 'nt':  # Windows
            temp_dirs.append(os.environ.get('TEMP'))
            temp_dirs.append(os.environ.get('TMP'))
            temp_dirs.append(os.path.join(os.environ.get('SystemRoot'), 'Temp'))
        else:  # Linux/macOS
            temp_dirs.append('/tmp')
            temp_dirs.append('/var/tmp')

        for temp_dir in temp_dirs:
            if temp_dir and os.path.exists(temp_dir):
                print(f"Clearing temporary files in: {temp_dir}")
                for item in os.listdir(temp_dir):
                    item_path = os.path.join(temp_dir, item)
                    try:
                        if os.path.isfile(item_path) or os.path.islink(item_path):
                            os.remove(item_path)
                            print(f"  Removed file: {item_path}")
                        elif os.path.isdir(item_path):
                            shutil.rmtree(item_path)
                            print(f"  Removed directory: {item_path}")
                    except Exception as e:
                        print(f"  Error removing {item_path}: {e}")
                        success = False
            else:
                print(f"Temporary directory not found: {temp_dir}")
        return success


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Advanced Anti-Forensics Tool. This tool is for ethical hacking and educational purposes only. Unauthorized use is illegal and unethical. Use with extreme caution.",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--action", required=True, 
                        choices=["secure_delete_file", "secure_delete_directory", "metadata_manipulation", 
                                 "clear_logs_file", "clear_windows_event_logs", "timeline_alteration",
                                 "clear_shell_history", "clear_temp_files"],
                        help="\nAction to perform:\n  secure_delete_file: Securely delete a single file.\n  secure_delete_directory: Securely delete all files within a directory.\n  metadata_manipulation: Alter file metadata (creation, modification, access times).\n  clear_logs_file: Clear the content of a specified log file.\n  clear_windows_event_logs: Clear Windows Event Logs.\n  timeline_alteration: Alter timestamps of files in a directory.\n  clear_shell_history: Clear shell history for common shells.\n  clear_temp_files: Clear temporary files from common locations.")
    
    # Arguments for secure_delete_file and secure_delete_directory
    parser.add_argument("--file_path", help="\nPath to the file for secure deletion or metadata manipulation (e.g., /path/to/sensitive_doc.txt).")
    parser.add_argument("--directory_path", help="\nPath to the directory for secure deletion or timeline alteration (e.g., /path/to/temp_data/).")
    parser.add_argument("--passes", type=int, default=3, help="\nNumber of overwrite passes for secure deletion (default: 3). More passes increase security but take longer.")
    parser.add_argument("--wipe_method", default="random", 
                        choices=["zero", "random", "one", "dod", "gutmann"], 
                        help="\nWiping method for secure deletion (default: random):\n  zero: Overwrite with zeros.\n  random: Overwrite with random data.\n  one: Overwrite with ones.\n  dod: DoD 5220.22-M standard (3 passes: zero, one, random).\n  gutmann: Simplified Gutmann method (3 passes: random, zero, one).")

    # Arguments for metadata_manipulation
    parser.add_argument("--new_creation_time", help="\nNew creation time (YYYY-MM-DD HH:MM:SS) for metadata manipulation (e.g., '2023-01-15 10:30:00').")
    parser.add_argument("--new_modification_time", help="\nNew modification time (YYYY-MM-DD HH:MM:SS) for metadata manipulation.")
    parser.add_argument("--new_access_time", help="\nNew access time (YYYY-MM-DD HH:MM:SS) for metadata manipulation.")
    parser.add_argument("--randomize_metadata", action="store_true", help="\nRandomize file metadata timestamps to obscure original times.")

    # Arguments for clear_logs_file and clear_windows_event_logs
    parser.add_argument("--log_file_path", help="\nPath to the log file to clear (e.g., /var/log/syslog or C:\\Windows\\System32\\winevt\\Logs\\Application.evtx).")
    parser.add_argument("--windows_log_names", nargs='*', help="\nSpecific Windows Event Log names to clear (e.g., 'Application Security System'). If not specified, common logs will be cleared.")

    # Arguments for timeline_alteration
    parser.add_argument("--directory_path_timeline", help="\nPath to the directory for timeline alteration (e.g., /path/to/evidence/).")
    parser.add_argument("--days_offset", type=int, default=0, help="\nDays offset for timeline alteration (e.g., -7 for 7 days in the past, 30 for 30 days in the future).")
    parser.add_argument("--hours_offset", type=int, default=0, help="\nHours offset for timeline alteration.")
    parser.add_argument("--minutes_offset", type=int, default=0, help="\nMinutes offset for timeline alteration.")
    parser.add_argument("--set_specific_time", help="\nSet specific time (YYYY-MM-DD HH:MM:SS) for timeline alteration (e.g., '2022-06-01 09:00:00'). This overrides offsets.")

    args = parser.parse_args()
    tool = AntiForensicsTool()

    if args.action == "secure_delete_file":
        if not args.file_path:
            parser.error("'--file_path' is required for 'secure_delete_file' action.")
        tool.secure_delete(args.file_path, args.passes, args.wipe_method)
    elif args.action == "secure_delete_directory":
        if not args.directory_path:
            parser.error("'--directory_path' is required for 'secure_delete_directory' action.")
        tool.secure_delete_directory(args.directory_path, args.passes, args.wipe_method)
    elif args.action == "metadata_manipulation":
        if not args.file_path:
            parser.error("'--file_path' is required for 'metadata_manipulation' action.")
        new_ctime = datetime.datetime.strptime(args.new_creation_time, '%Y-%m-%d %H:%M:%S') if args.new_creation_time else None
        new_mtime = datetime.datetime.strptime(args.new_modification_time, '%Y-%m-%d %H:%M:%S') if args.new_modification_time else None
        new_atime = datetime.datetime.strptime(args.new_access_time, '%Y-%m-%d %H:%M:%S') if args.new_access_time else None
        tool.metadata_manipulation(args.file_path, new_ctime, new_mtime, new_atime, args.randomize_metadata)
    elif args.action == "clear_logs_file":
        if not args.log_file_path:
            parser.error("'--log_file_path' is required for 'clear_logs_file' action.")
        tool.clear_logs(args.log_file_path)
    elif args.action == "clear_windows_event_logs":
        tool.clear_windows_event_logs(args.windows_log_names)
    elif args.action == "timeline_alteration":
        if not args.directory_path_timeline:
            parser.error("'--directory_path_timeline' is required for 'timeline_alteration' action.")
        specific_time = datetime.datetime.strptime(args.set_specific_time, '%Y-%m-%d %H:%M:%S') if args.set_specific_time else None
        tool.timeline_alteration(args.directory_path_timeline, args.days_offset, args.hours_offset, args.minutes_offset, specific_time)
    elif args.action == "clear_shell_history":
        tool.clear_shell_history()
    elif args.action == "clear_temp_files":
        tool.clear_temp_files()

    print("\n[LEGAL DISCLAIMER] This tool is for ethical hacking and educational purposes only. Unauthorized use is illegal and unethical. Use with extreme caution.")