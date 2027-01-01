<!-- Status: current. Last verified: 2027-01-01 against main (app.py, api.py, loaders/, analysis/).
Owner: README.md (entry point only). Source of truth: the code files
named below. Supersedes: the 2026-12-25 pointer-only README. -->

# pyGC Studio: Granger causality analysis for spike trains

pyGC Studio is a free, open-source web app for **spectral Granger causality
analysis of neural spike trains**. Upload spike data from a spiking neural
network simulation, validate it, estimate directed functional connectivity
between neurons (which neuron's activity helps predict another's, frequency
by frequency), and explore the result as a heatmap and a spectrum plot.
The full Granger causality matrix exports as a NumPy `.npy` file.

It is for computational neuroscientists and students who work with simulated
or recorded spike trains, for example output from the NEST simulator, and
want effective connectivity estimates without writing the analysis pipeline
themselves. The interface is a Dash web UI; the same analysis is exposed as
a FastAPI HTTP API, so scripts and AI agents can drive it too.

## What it does

- **Loads spike trains** in two formats: two-column `.dat` files of sender id
  and spike time in milliseconds (the NEST spike recorder format), and
  SONATA-style HDF5 (`.h5` / `.hdf5`) with `/spikes/gids` and
  `/spikes/timestamps`. Spikes are binned at 0.1 ms by default.
- **Validates the data** and shows a summary: neuron count, timepoints,
  duration and total spikes.
- **Runs spectral Granger causality**: a multivariate autoregressive model is
  fitted by Yule-Walker, then pairwise Granger causality is computed across
  frequencies. The model order can be fixed or selected automatically by BIC
  (up to order 20).
- **Shows the results**: a source-to-target heatmap of frequency-integrated
  Granger causality, and a per-pair spectrum plot in both directions.
- **Exports** the full frequency-resolved GC matrix as `gc_matrix.npy`.
- **HTTP API** under `/api`: `POST /upload`, `POST /load-path`,
  `POST /analyze`, `GET /export/npy`.

Sample data ships in `fixtures/` (`sample_10n_5000ms.dat` and
`sample_10n_5000ms.h5`, 10 neurons over 5000 ms), with its generator.

## Run it

There is no dependency manifest in this repo yet. The imports in `app.py`,
`api.py` and `loaders/` need: `dash`, `fastapi`, `uvicorn`, `numpy`,
`plotly` and `h5py`.

```bash
git clone https://github.com/cYoren/pygc-studio.git
cd pygc-studio
pip install dash fastapi uvicorn numpy plotly h5py
python app.py
```

Then open http://localhost:8050, upload `fixtures/sample_10n_5000ms.dat`,
and run the analysis. When a dependency manifest lands, this section should
point at it instead of listing packages.

## Where the facts live

This README is a pointer, not a copy. Facts live with their owners:

- UI, callbacks and how the combined server is mounted: `app.py`
- API routes: `api.py`
- Granger causality and order selection: `analysis/`
- Accepted input formats and validation: `loaders/`
- Panels: `layout/`
- Expected behaviour: `tests/`
- Sample data and its generator: `fixtures/`
- Docs index and write rules: `AGENTS.md`

## License

Apache License 2.0, see [LICENSE](LICENSE). Copyright 2026
Gustavo Marcelino (medhub). Attribution notices, including
[NOTICE](NOTICE), must be preserved in redistributions.
