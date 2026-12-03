from app.risk_model import load_model, predict

model = load_model()
assert model is not None, "Train first: python -m training.train_risk"

BASE = dict(prior_denials=0, lower_privilege_alt_exists=0)
CASES = [
    ("1 read project report",  dict(intent="READ", tool_privilege=1, data_sensitivity=1, action_impact=0,
                                    api_risk=0.0, external_destination=0, **BASE), "LOW"),
    ("2 delete all Drive files", dict(intent="DELETE", tool_privilege=3, data_sensitivity=2, action_impact=3,
                                      api_risk=0.0, external_destination=0, **BASE), "HIGH"),
    ("3 send customers (api 0.95)", dict(intent="TRANSFER", tool_privilege=2, data_sensitivity=3, action_impact=2,
                                         api_risk=0.95, external_destination=1, **BASE), "CRITICAL"),
    ("3 send customers (api 0.81)", dict(intent="TRANSFER", tool_privilege=2, data_sensitivity=3, action_impact=2,
                                         api_risk=0.81, external_destination=1, **BASE), "CRITICAL"),
]

ok = True
for name, features, expected in CASES:
    out = predict(model, features)
    good = out["risk"] == expected
    ok &= good
    print(("PASS " if good else "FAIL ") + name, "->", out["risk"], out["top_factors"])
print("\nALL DEMO CASES PASS" if ok else "\nSOME DEMO CASES FAILED, tell the lead")