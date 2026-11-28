"""Train and audit the credit model.

python -m creditrisk.ml.train                                  # synthetic data
python -m creditrisk.ml.train --source kaggle --download --data data/raw
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.model_selection import train_test_split

from creditrisk.ml.data import FEATURES, generate
from creditrisk.ml.fairness import fairness_report
from creditrisk.ml.model import CreditModel


def find_csv(folder: Path) -> Path:
    candidates = sorted(folder.rglob("*.csv"))
    if not candidates:
        raise FileNotFoundError(f"no CSV file found under {folder}")
    return candidates[0]


def main(argv: list[str] | None = None) -> dict[str, object]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=["synthetic", "kaggle"], default="synthetic")
    parser.add_argument("--data", type=Path, default=Path("data/raw"))
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--rows", type=int, default=0)
    parser.add_argument("--approve-below", type=float, default=0.2)
    parser.add_argument("--metrics", type=Path, default=None)
    args = parser.parse_args(argv)
    if args.source == "kaggle":
        from creditrisk.ml.credit_risk_data import REAL_FEATURES, load_credit_risk

        if args.download:  # pragma: no cover - network
            from creditrisk.data_sources.kaggle import download

            download("laotse/credit-risk-dataset", args.data)
        x, y, group = load_credit_risk(find_csv(args.data), max_rows=args.rows)
        names = REAL_FEATURES
    else:
        x, y, group = generate(n=args.rows or 8_000)
        names = FEATURES
    x_tr, x_te, y_tr, y_te, _, g_te = train_test_split(
        x, y, group, test_size=0.3, stratify=y, random_state=11
    )
    model = CreditModel.train(x_tr, y_tr, feature_names=names)
    approved = (model.probability_of_default(x_te) < args.approve_below).astype(int)
    fairness = fairness_report(approved, 1 - y_te, g_te)
    result: dict[str, object] = {
        "source": args.source,
        "rows": len(y),
        "default_rate": round(float(np.mean(y)), 4),
        "model": model.report,
        "fairness": {
            **fairness.__dict__,
            "passes_four_fifths_rule": fairness.passes_four_fifths_rule,
        },
        "example_reason_codes": model.reason_codes(x_te[int(np.argmax(y_te))]),
    }
    text = json.dumps(result, indent=2, default=float)
    if args.metrics:
        args.metrics.write_text(text)
    print(text)
    return result


if __name__ == "__main__":
    main()
