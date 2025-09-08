import schedule
import time
from insta_agent import run_instagram_agent

def auto_post():
    """Run Instagram posting automatically"""
    print(f"Auto-posting at {time.strftime('%Y-%m-%d %H:%M:%S')}")
    try:
        run_instagram_agent()
    except Exception as e:
        print(f"Error during auto-post: {e}")

# Schedule options - uncomment the one you want:

# Every 30 minutes
schedule.every(2).minutes.do(auto_post)

# Every hour
#schedule.every().hour.do(auto_post)

# Every 2 hours
# schedule.every(2).hours.do(auto_post)

# Every day at specific time
# schedule.every().day.at("10:00").do(auto_post)

# Every 3 days
# schedule.every(3).days.do(auto_post)

print("Auto-scheduler started. Press Ctrl+C to stop.")
print("Current schedule: Every 2 minutes")

while True:
    schedule.run_pending()
    time.sleep(60)  # Check every minute

# python auto_scheduler.py