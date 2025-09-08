import time
import csv
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from insta_agent import run_instagram_agent
import os

class CSVWatcher(FileSystemEventHandler):
    def __init__(self):
        self.last_row_count = self.get_row_count()
        
    def get_row_count(self):
        """Get current number of rows in CSV"""
        try:
            with open('topics.csv', 'r') as f:
                return sum(1 for line in f) - 1  # Exclude header
        except FileNotFoundError:
            return 0
    
    def on_modified(self, event):
        """Triggered when CSV file is modified"""
        if event.src_path.endswith('topics.csv'):
            current_row_count = self.get_row_count()
            
            # Check if new row was added
            if current_row_count > self.last_row_count:
                print(f"\nNEW ROW DETECTED! Rows: {self.last_row_count} → {current_row_count}", flush=True)
                print("📸 Auto-posting to Instagram...", flush=True)
                
                try:
                    # Run Instagram posting
                    result = run_instagram_agent()
                    print(f" Auto-post completed: {result.get('post_result', 'Unknown')}", flush=True)
                except Exception as e:
                    print(f"Auto-post failed: {e}", flush=True)
                
                self.last_row_count = current_row_count
            else:
                print(" CSV updated but no new rows added", flush=True)

def start_file_watcher():
    """Start watching the CSV file for changes"""
    event_handler = CSVWatcher()
    observer = Observer()
    observer.schedule(event_handler, path='.', recursive=False)
    
    print(" File Watcher Started!", flush=True)
    print(" Watching topics.csv for new rows...", flush=True)
    print(" Add a new row with 'pending' status to auto-post", flush=True)
    print("  Press Ctrl+C to stop\n", flush=True)
    
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\n File Watcher stopped", flush=True)
    
    observer.join()

if __name__ == "__main__":
    start_file_watcher()

 # python file_watcher.py   