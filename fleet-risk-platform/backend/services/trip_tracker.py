import datetime

class TripTracker:
    def __init__(self):
        self.start_time = None
        self.is_active = False

    def start(self):
        self.start_time = datetime.datetime.now()
        self.is_active = True
        return self.start_time

    def get_simulated_hours(self):
        if not self.start_time:
            return 0
        real_seconds = (datetime.datetime.now() - self.start_time).total_seconds()
        # 1 real minute = 1 simulated hour
        return real_seconds / 60