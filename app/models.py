from threading import Lock
from datetime import datetime

class URLStore:
    def __init__(self):
        self.lock = Lock()
        self.url_map = {}       # short_code -> {'url': ..., 'clicks': ..., 'created_at': ...}

    def create_short_url(self, short_code, original_url):
        with self.lock:
            if short_code in self.url_map:
                raise ValueError("Short code already exists")
            self.url_map[short_code] = {
                'url': original_url,
                'clicks': 0,
                'created_at': datetime.utcnow()
            }

    def get_url(self, short_code):
        with self.lock:
            return self.url_map.get(short_code)

    def increment_clicks(self, short_code):
        with self.lock:
            if short_code in self.url_map:
                self.url_map[short_code]['clicks'] += 1

    def get_stats(self, short_code):
        with self.lock:
            entry = self.url_map.get(short_code)
            if entry:
                return {
                    'url': entry['url'],
                    'clicks': entry['clicks'],
                    'created_at': entry['created_at'].isoformat()
                }
            return None

# Global store instance
store = URLStore()
