## What does this PR do?

<!-- New signal type? counting logic? CLI flag? -->

## Checklist

- [ ] Tests added/updated and `pytest -q` passes (offline, synthetic signals)
- [ ] `python -m compileall rep_counter` is clean
- [ ] Counting stays deterministic (known-cycle synthetic tests stay green)
- [ ] Stays dependency-free and model-agnostic (keypoints in, counts out)
