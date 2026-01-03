import requests
from icalendar import Calendar
from datetime import datetime, timedelta
import pytz

# CONFIGURATION: Add all your property links here
SOURCES = [
    {"label": "AIRBNB BACK", "url": "https://www.airbnb.com/calendar/ical/1317011715411416344.ics?t=dfd6fa8b71844e38ac9695bcff496f8c"},
    {"label": "AIRBNB FRONT", "url": "https://www.airbnb.com/calendar/ical/1316841413676497184.ics?t=1bdf5f527d2647f69a1e519113f29859"},
    {"label": "VRBO FRONT", "url": "http://www.vrbo.com/icalendar/c051ad8a10cb485c96325383de9ddf66.ics?nonTentative"},
    {"label": "VRBO BACK", "url": "http://www.vrbo.com/icalendar/cf4faf2942744fdb8e0e203ef682cf3a.ics?nonTentative"},
]

def consolidate():
    merged_cal = Calendar()
    merged_cal.add('prodid', '-//Cleaner Schedule//EN')
    merged_cal.add('version', '2.0')
    merged_cal.add('x-wr-calname', 'Cleaning Schedule') # This shows as the calendar name

    # Keep events from 7 days ago and 1 year into the future
    now = datetime.now(pytz.utc)
    past_cutoff = now - timedelta(days=7)

    for source in SOURCES:
        try:
            if "PASTE_LINK" in source['url']: continue
            resp = requests.get(source['url'], timeout=15)
            cal = Calendar.from_ical(resp.content)
            
            for ev in cal.walk('VEVENT'):
                start = ev.get('dtstart').dt
                
                # Filter old events to keep the cleaner's phone fast
                if isinstance(start, datetime):
                    if start.tzinfo is None: start = pytz.utc.localize(start)
                    if start < past_cutoff: continue
                
                # Clean up the title for the cleaner
                # Example: "[Airbnb - Main House] Reserved"
                summary = f"[{source['label']}] Checkout/Cleaning"
                ev.replace('summary', summary)
                
                merged_cal.add_component(ev)
        except Exception as e:
            print(f"Error fetching {source['label']}: {e}")

    with open("consolidated.ics", "wb") as f:
        f.write(merged_cal.to_ical())

if __name__ == "__main__":
    consolidate()
