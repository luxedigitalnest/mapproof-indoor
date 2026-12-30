# MapProof Indoor — spatial evidence quality prototype

**Status:** local offline prototype only. Not connected to Konnex, not a deployed subnet, not physical proof of work. All data is synthetic. No wallet, transactions, collection from real homes, surveillance, hardware navigation or model training.

## Problem
Indoor building documentation needs reliable geometry and evidence that map outputs meet a common accuracy and coverage standard. MapProof is an initial validator harness for civilian facility mapping. It accepts known labeled reference landmarks, an explicitly supplied planar registration transform and submitted observations. It outputs coverage, registration RMSE, maximum deviation, challenge and evidence fingerprints, and acceptance/rejection reason. A caller supplies a durable used-nonce set to block replay. SHA-256 fingerprints detect changed evidence; they do not prove physical acquisition or authenticity. Public references could be copied, so a real deployment must use independent withheld reference features, challenge schedules, independent capture attestation, persistent replay records, and privacy controls. This prototype does not estimate odometry or perform SLAM itself.

## Reproduction
Python 3.10+ standard library only:

```sh
python -m unittest -v
python map_evidence.py
```

Verified locally Dec 30: 15/15 unit tests. Valid synthetic 8-landmark scan: coverage 100%, RMSE 0.02828 m, max 0.02828 m. Drifted scan RMSE 0.27713 m, max 0.78026 m rejected; incomplete scan 62.5% rejected; duplicate and replay rejected. See `demo_results.json`. Open `index.html` for a static visual report. To regenerate, run `python render_demo.py` (outputs `demo.html`). These are small synthetic examples, not external benchmark or real world measurements.

## Proposed integration roadmap (not a funding commitment)
- M1: versioned challenge and scoring schema, robust geometry benchmark with withheld synthetic cases, nonce persistence and independent replay audit.
- M2: civilian sensor-capture evidence with consent and privacy-preserving reference data, independent calibration and attestation review.
- M3: integrate with Konnex SDK and Substrate-compatible runtime after access is granted, run a testnet evaluation, document verifiable receipts and limits.
- No funds or physical missions initiated. No grant milestone commitment until approved.
