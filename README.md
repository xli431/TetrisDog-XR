# TetrisDog XR

**Evidence-Based Human Supervision for Physical AI and Embodied Robots**

How can XR interfaces help humans determine whether a robot has sufficient, correctly grounded, and trustworthy evidence to continue acting?

## Start with one ticket

Download the repository and open [index.html](index.html) locally. No server, headset or login is required. The page is a teaching simulator, with the answer visible for inspection.

1. Select a one-row shift and zero uncertainty. Two feeds agree on the wrong window and the rule drops N09.
2. Allow one row of uncertainty. The observations stay fixed but the exclusion becomes a deferral.
3. Inject a two-row shift. The original bound fails. Check the simulated independent marker.

The marker is assumed correct and reports the reference mapping. It does not observe equipment health. A label match always means **check identity**, never permission to move.

## Reproduce the finite checks

Python 3.9+ with the standard library. Run from this directory.

```sh
python3 replay.py
python3 -m unittest -v
```

The rack layout follows the [NVIDIA GB200/GB300 worked example](https://docs.nvidia.com/mission-control/docs/2.0.0/rack-bring-up-install/config-for-provisioning/manual-addition-gb200-rack-entries). Labels are synthetic. The script uses reduced scoring annotations from a 54-card transcription audit. It reproduces selected decision counts without calling a model. It does not reproduce the original inference or estimate any production error rate.

Aligned retrieval across 27 centers and 18 tickets makes 466 fetches, flags 29 tickets, excludes 136 and defers 321. The shared-shift stress test retains only substitutions with valid intact transcriptions. Each ticket is tested against the original three-row window. One exclusion is wrong if that window contains its target.

| Injected shift | Assumed radius | Queries | Exclude | Defer | Wrong exclusions / possible matches |
|---|---|---:|---:|---:|---:|
| 1 | 0 | 306 | 256 | 0 | 15 / 49 |
| 1 | 1 | 306 | 227 | 29 | 0 / 49 |
| 2 | 1 | 288 | 213 | 28 | 13 / 44 |
| 2 | 2 | 288 | 189 | 52 | 0 / 44 |

Remaining queries are identity checks. Compare rows within a fixed shift. The observed ordered triple must identify a unique center on the example map. Unreadable or ambiguous triples defer in the guarded analysis. The guarantee depends on the exact labels, map and error bound. Repeated records are correlated.

## Optional robot replay

Download [Wall-Following Robot Navigation Data](https://doi.org/10.24432/C57C8W) from UCI (Freire, Veloso and Barreto, 2009, CC BY 4.0). Extract the raw 24-channel CSV and run

```sh
python3 replay.py --scans /path/to/sensor_readings_24.csv
```

On 5,456 scans the expected counts are 6,924 reviews among 130,944 overlapping sectors and 3,462 reviews among 8,866 nominal positives. The rule uses a strict 0.500 m cutoff on the three adjacent channels, with circular indexing and a simulated one-channel pointing error bound. The small fragment in the unit test is adapted from scan 333. No threshold here is an operating recommendation.

## Scope and citation

This companion covers selected rack and scan replays. It contains no robot control, headset tracking, participant records or production data. It does not evaluate immersive XR performance. The preprint is in preparation. Use [CITATION.cff](CITATION.cff) for the software and cite the specific commit used in your analysis.
