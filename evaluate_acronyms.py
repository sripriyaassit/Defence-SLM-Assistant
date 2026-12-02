import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
train = pd.read_csv(ROOT / "data/processed/acronym_dataset.csv")
test = pd.read_csv(ROOT / "data/test/acronym_test.csv")
lookup = dict(zip(train["acronym"].astype(str), train["expansion"].astype(str)))

test["prediction"] = test["acronym"].map(lookup).fillna("")
test["covered"] = test["prediction"].ne("")
test["exact_match"] = test["covered"] & (
    test["prediction"].str.strip().str.casefold()
    == test["expected_expansion"].str.strip().str.casefold()
)
test.to_csv(ROOT / "acronym_dictionary_evaluation.csv", index=False)

metrics = {
    "test_rows": int(len(test)),
    "covered_rows": int(test["covered"].sum()),
    "unsupported_rows": int((~test["covered"]).sum()),
    "exact_matches": int(test["exact_match"].sum()),
    "coverage": round(float(test["covered"].mean()), 4),
    "accuracy_all_rows": round(float(test["exact_match"].mean()), 4),
    "accuracy_on_covered_rows": round(float(test.loc[test["covered"], "exact_match"].mean()), 4),
    "unsupported_acronym_types": sorted(test.loc[~test["covered"], "acronym"].unique().tolist()),
    "warning": "Dictionary baseline only. This does not measure SLM accuracy or contextual disambiguation."
}
(ROOT / "acronym_dictionary_metrics.json").write_text(
    json.dumps(metrics, indent=2), encoding="utf-8"
)
print(json.dumps(metrics, indent=2))
