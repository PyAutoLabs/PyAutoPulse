"""Made-up property records for every row of a capture. They never reach the live page."""

import copy

from pulse import catalogue, evidence

FAULT = "3 of 256 models drawn from the prior returned a value that is not a number"
ROUGH = "The value is not smooth in 61 of 246 steps"
#: Statuses by check for each kind of row, in turn: well behaved, rough, partly checked, numba.
KINDS = (
    {},
    {"prior_finite": "failed", "smoothness": "failed", "mock_truth": "inconclusive"},
    {"parameter_limits": "not_measured", "smoothness": "inconclusive", "mock_truth": "failed"},
    {"smoothness": "not_measured", "mock_truth": "unsupported", "local_shape": "unsupported"},
)
REASONS = {
    ("prior_finite", "failed"): FAULT,
    ("smoothness", "failed"): ROUGH,
    ("smoothness", "inconclusive"): "The jumps are the same size as the noise between runs",
    ("smoothness", "not_measured"): "Not in this run",
    ("parameter_limits", "not_measured"): "Too large for a laptop",
    ("mock_truth", "inconclusive"): "The limit for this check has not been agreed",
    ("mock_truth", "failed"): "Chi-squared at the true model is 1.4, outside the limit",
    ("mock_truth", "unsupported"): "This likelihood has no simulator",
    ("local_shape", "inconclusive"): "Condition number 4.2e+03; least constrained: shear.gamma_1. "
    "Reported only: no limit is set, so it neither passes nor fails",
    ("local_shape", "unsupported"): "This set-up has no gradients",
}
MEASURED = {
    "prior_finite": {
        "counts": {"evaluations": 256, "failures": 0, "rejected": 10, "declined_but_finite": 7},
    },
    "repeatability": {
        "metric": "max_abs_difference", "value": 2.0e-10, "unit": "log_likelihood",
        "tolerance": 1.0e-8, "threshold_id": "repeat_v1",
    },
    "parameter_limits": {"counts": {"evaluations": 32, "failures": 0, "rejected": 4}},
    "smoothness": {
        "metric": "jump_fraction", "value": 0.0, "unit": "dimensionless", "tolerance": 0.01,
        "threshold_id": "smooth_v1",
        "counts": {"evaluations": 246, "failures": 0, "rejected": 0, "directions_smooth": 3,
                   "directions_jump": 0, "directions_rough": 0, "directions_flat": 0},
    },
    "mock_truth": {
        "metric": "reduced_chi_squared", "value": 1.0, "unit": "dimensionless",
        "uncertainty": 0.02, "tolerance": 0.1, "threshold_id": "mock_v1",
    },
    "local_shape": {"metric": "condition_number", "value": 4200.0, "unit": "dimensionless"},
}  # fmt: skip


def probe(name, status="passed", path="results/properties.json", **changes):
    out = {
        "status": status,
        "expectation": "expected" if status in ("passed", "failed") else None,
        "point": None if name == "prior_finite" else "prior_median",
    }
    if status != "passed":
        out["reason"] = REASONS.get((name, status), "A made-up reason")
    if status in ("passed", "failed", "inconclusive"):
        measured = MEASURED.get(name, {"metric": "size", "value": 1.0, "unit": "dimensionless"})
        out |= copy.deepcopy(measured) | {"evidence": {"path": path, "fragment": f"/{name}"}}
    return out | changes


def record(base, probes=None, **changes):
    """A property record on ``base``'s likelihood, instrument and set-up."""
    out = copy.deepcopy(base)
    for key in ("resources", "projected_node_throughput", "estimated_12_core", "gradient"):
        out.pop(key, None)
    key = "-".join(str(base.get(k)) for k in ("instrument", "setup_id", "host_class"))
    path = "results/{dataset_type}/{variant}/".format(**base["likelihood"])
    path += f"{base['instrument']}/{base['setup_id']}/{base['host_class']}/properties.json"
    if probes is None:
        # The real check of the local shape only reports: it never passes.
        only_reported = {"local_shape": "inconclusive"}
        probes = {
            name: probe(name, only_reported.get(name, "passed"), path=path) for name in MEASURED
        }
    out.update(
        id="properties/{dataset_type}-{variant}-".format(**base["likelihood"]) + key,
        measurement="properties",
        metric="probes_recorded",
        unit="dimensionless",
        values={"probes_recorded": len(probes)},
        day_zero=None,
        measured_at="2026-12-20T12:00:00Z",
        release_pin="2026.12.16.1",
        limitations=[],
        evidence={"path": path, "fragment": None},
        properties={
            "points": [{"id": "prior_median", "description": "Median of every free prior"}],
            "parameterisation": {
                "id": "free_parameters",
                "description": "Physical units",
                "n_parameters": 8,
            },
            "probes": probes,
        },
    )
    out.update(changes)
    return out


def earlier(current, **statuses):
    """The superseded record that ``current`` replaced, with some checks reading differently."""
    old = copy.deepcopy(current)
    old.update(
        id=f"{current['id']}-earlier",
        status="superseded",
        superseded_by=current["id"],
        measured_at="2026-11-20T12:00:00Z",
    )
    old["evidence"]["path"] = "results/earlier/properties.json"
    for name, status in statuses.items():
        old["properties"]["probes"][name] = probe(name, status)
    return old


def add(doc, *records):
    """``records`` added to ``doc``, with the capture's own record counts kept right."""
    doc["records"] += records
    counts = catalogue.lifecycle_counts(doc)
    observed = doc.setdefault("coverage", {"observed": {}})["observed"]
    observed["records"] = len(doc["records"])
    observed.update({k: v for k, v in counts.items() if k in observed})
    return doc


def populate(doc):
    """One record on every row, each kind in turn, with an unknown check and one earlier run."""
    made = []
    for i, row in enumerate(evidence.rows(doc)):
        base = row.speed("gpu") or row.speed("cpu") or row.gradients[0]
        kind = KINDS[i % len(KINDS)]
        if i % len(KINDS) == 3 and row.speed("cpu"):
            base = row.speed("cpu")
        new = record(base)
        path = new["evidence"]["path"]
        found = new["properties"]["probes"]
        for name, status in kind.items():
            found[name] = probe(name, status, path=path)
        if kind.get("prior_finite") == "failed":
            found["prior_finite"].update(expectation="unexpected")
            found["prior_finite"]["counts"]["failures"] = 3
            found["smoothness"].update(value=0.248)
            # Jumps, roughness, a flat direction, and a producer that does not say, in turn.
            seen = ("directions_jump", "directions_rough", "directions_flat", None)[i // 4 % 4]
            counts = found["smoothness"]["counts"]
            if seen:
                counts.update({"directions_smooth": 1, seen: 2})
            else:
                for key in [k for k in counts if k.startswith("directions_")]:
                    del counts[key]
        if i % 10 == 0:
            found["prior_edges_v2"] = probe("prior_edges_v2", path=path, expectation=None)
        if kind.get("smoothness") == "inconclusive":
            found["smoothness"]["counts"].update(directions_smooth=2, directions_jump=1)
        if kind.get("mock_truth") == "failed":
            found["mock_truth"].update(value=1.4)
        new["values"] = {"probes_recorded": len(found)}
        made.append(new)
    made.append(earlier(made[1], smoothness="passed"))
    return add(doc, *made)


# ---- the shape of two real records ----

ZEROS = dict.fromkeys(("failures", "rejected", "nan", "infinite", "exceptions", "gradients"), 0)
OPEN = "Not yet agreed: {}. At the proposed values it would {}"
SLICE = "fraction of the slice's range"


def _pilot(status, point, reason, evaluations=None, **fields):
    out = {"status": status, "expectation": None, "point": point, "reason": reason}
    if evaluations is None:
        return out
    names = ("extra_evaluations", "declined_but_finite")
    counts = {k: v for k, v in fields.items() if k in names or k.startswith("directions_")}
    out |= {k: v for k, v in fields.items() if k not in counts}
    out["counts"] = {"evaluations": evaluations, **ZEROS, **counts}
    return out | {"evidence": {"path": "results/properties.json", "fragment": None}}


def _pilot_smoothness(point, found, would, value, evaluations, extra, smooth, rough):
    return _pilot(
        "inconclusive", point, f"{found}. {OPEN.format('irregularity_v1 = 0.001', would)}",
        evaluations, metric="largest_irregularity", value=value, unit=SLICE, tolerance=0.001,
        threshold_id="irregularity_v1", extra_evaluations=extra, directions_smooth=smooth,
        directions_jump=0, directions_rough=rough, directions_flat=0,
    )  # fmt: skip


def _pilot_mocks(point, value, uncertainty):
    return _pilot(
        "inconclusive", point, OPEN.format("mock_bias_se_v1 = 3", "pass"), 32,
        metric="chi_squared_bias", value=value, unit="fraction of the expected chi-squared",
        uncertainty=uncertainty, tolerance=3.0, threshold_id="mock_bias_se_v1",
    )  # fmt: skip


def _pilot_prior():
    return _pilot(
        "passed", None, "256 of 256 evaluations returned a finite value", 256,
        metric="failure_fraction", value=0.0, unit="fraction of the prior", uncertainty=0.00739,
        declined_but_finite=0,
    )  # fmt: skip


def pilots():
    """TEST DATA: the probes of phase 5's two local pilot runs, cut to the fields Pulse reads."""
    repeat = {"metric": "largest_change", "unit": "log_likelihood"}
    limits = "No free parameter has a finite prior limit"
    truth, median = "simulator_truth", "prior_median"
    weak = {
        "repeatability": _pilot(
            "inconclusive", truth, OPEN.format("repeat_abs_v1 = 1e-06", "pass"), 30,
            value=2.2737367544323206e-13, tolerance=1e-6, threshold_id="repeat_abs_v1", **repeat,
        ),
        "prior_finite": _pilot_prior(),
        "parameter_limits": _pilot("unsupported", truth, limits),
        "smoothness": _pilot_smoothness(
            truth, "Of 6 slices at the sampled scale: all smooth", "pass",
            3.0549255143060826e-11, 246, 0, 3, 0,
        ),
        "mock_truth": _pilot_mocks(truth, -0.006460929026407269, 0.003930720382083917),
        "local_shape": _pilot(
            "inconclusive", truth, "Condition number 141. Reported only: no limit is set, so it "
            "neither passes nor fails", 10,
            metric="condition_number", value=140.76783504919027, unit="dimensionless",
        ),
    }  # fmt: skip
    point = {
        "repeatability": _pilot(
            "passed", median, "Largest change 0 in log-likelihood", 30, value=0.0, **repeat
        ),
        "prior_finite": _pilot_prior(),
        "parameter_limits": _pilot("unsupported", median, limits),
        "smoothness": _pilot_smoothness(
            median, "Of 6 slices at the sampled scale: spike in 2", "fail",
            0.06566851086576657, 572, 326, 1, 2,
        ),
        "mock_truth": _pilot_mocks(median, 0.014770945272742919, 0.07212848551829153),
        "local_shape": _pilot(
            "unsupported", median, "Only for a smooth likelihood; smoothness found: spike"
        ),
    }  # fmt: skip
    return {"weak": weak, "point": point}
