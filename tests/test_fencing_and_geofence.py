import unittest
from fromfive.fencing import FencingTokenLedger, validate_geofence_event

class FencingTests(unittest.TestCase):
    def test_fencing_rejects_stale_token(self):
        led = FencingTokenLedger()
        t1 = led.issue("job-1")
        t2 = led.issue("job-1")
        self.assertFalse(led.validate_write("job-1", t1))
        self.assertTrue(led.validate_write("job-1", t2))
    def test_geofence_blocks_raw_coords(self):
        self.assertFalse(validate_geofence_event({"transition": "arrive_home", "lat": 37.5})[0])
        self.assertTrue(validate_geofence_event({"transition": "arrive_home"})[0])
