"""Peak memory + wall time of v3 pricing a full 16-game Sunday slate (20,000 draws each, neutral + conditioned). Run under /usr/bin/time -l."""
import resource, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from prediction_market_bot.nfl_engine import board_v3 as b
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext
t0 = time.time()
for i in range(16):
    w = WeatherContext(source="forecast", lead_h=24.0, roof="outdoors", wind_mph=5 + i, temp_f=55 - 2 * i, precip_mm=1.0 if i % 4 == 0 else 0.0)
    r = b.price_board_v3(b.GameConditions(w, b.SideCross(0.02 * (i % 3), 0.0, 0.0), b.SideCross(0.0, 0.01, 0.0)), 3.0 - i % 7, 44.5)
    r.board.mean_total()
print("games 16  secs %.1f  maxrss MB %.0f" % (time.time() - t0, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6))
