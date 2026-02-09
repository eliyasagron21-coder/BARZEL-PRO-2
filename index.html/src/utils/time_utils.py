import datetime
try:
    import pytz
    from suntime import Sun
except ImportError:
    # If dependencies fail, fallback to simplified logic (6pm-6am)
    pass

def is_night_mode() -> bool:
    """
    Calculates if it is currently night time in Tel Aviv.
    Returns True if night, False if day.
    """
    try:
        # Tel Aviv Coordinates
        TA_LAT = 32.0853
        TA_LON = 34.7818
        
        sun = Sun(TA_LAT, TA_LON)
        tz = pytz.timezone('Asia/Jerusalem')
        
        now = datetime.datetime.now(tz)
        
        # Calculate for today
        sunrise = sun.get_sunrise_time(now.date())
        sunset = sun.get_sunset_time(now.date())
        
        # Ensure comparison is timezone aware
        sunrise = sunrise.replace(tzinfo=pytz.utc).astimezone(tz)
        sunset = sunset.replace(tzinfo=pytz.utc).astimezone(tz)
        
        # Logic: Night if before sunrise OR after sunset
        return now < sunrise or now > sunset
        
    except Exception as e:
        # Fallback logic if suntime fails or offline
        hour = datetime.datetime.now().hour
        return hour < 6 or hour >= 18
