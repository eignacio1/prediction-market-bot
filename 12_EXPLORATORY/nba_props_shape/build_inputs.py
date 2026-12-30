"""W165.4: build the NBA engine inputs ONCE (nba_inputs.load, W161.4's recipe, vendored) and pickle them: game id, true tip, ladder suffix, GameInputs.
The box's score read timed out on exactly this step (exit 124); here it runs locally from the evidence copy."""
import os, pickle, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nba_inputs as NIN  # noqa: E402
sys.path.append(os.path.join(HERE, "..", "..", "scripts"))
import data_store  # noqa: E402
import base_run as BR  # noqa: E402  (its local safe_out fence)
RAW = os.environ.get("NBA_RAW") or str(data_store.path("exp_output/NBA_EVENTS/raw", evidence_first=True))
t0 = time.time()
d = NIN.load(RAW, limit=int(sys.argv[1]) if len(sys.argv) > 1 else None)
print("loaded", len(d["games"]), "skipped", d["skipped"], round(time.time() - t0), "s", flush=True)
pickle.dump(d, open(BR.safe_out(os.path.join(HERE, "out", "inputs.pkl")), "wb"))
