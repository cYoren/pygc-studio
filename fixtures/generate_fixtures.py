import numpy as np
import h5py
import os

rng = np.random.default_rng(42)
n_neurons = 10
t_max_ms = 5000.0
firing_rate_hz = 5.0
dt_ms = 0.1
n_bins = int(t_max_ms / dt_ms)

spike_times_all = []
spike_senders_all = []

for gid in range(1, n_neurons + 1):
    n_spikes = rng.poisson(firing_rate_hz * t_max_ms / 1000.0)
    times = np.sort(rng.uniform(0.0, t_max_ms, size=n_spikes))
    times = np.round(times / dt_ms) * dt_ms
    spike_times_all.append(times)
    spike_senders_all.append(np.full(n_spikes, gid, dtype=int))

senders = np.concatenate(spike_senders_all)
times = np.concatenate(spike_times_all)

sort_idx = np.argsort(times, kind="stable")
senders = senders[sort_idx]
times = times[sort_idx]

fixture_dir = os.path.dirname(os.path.abspath(__file__))

dat_path = os.path.join(fixture_dir, "sample_10n_5000ms.dat")
with open(dat_path, "w") as f:
    for s, t in zip(senders, times):
        f.write(f"{s} {t:.1f}\n")

h5_path = os.path.join(fixture_dir, "sample_10n_5000ms.h5")
with h5py.File(h5_path, "w") as hf:
    spikes = hf.create_group("spikes")
    spikes.create_dataset("gids", data=senders)
    spikes.create_dataset("timestamps", data=times)

print(f"Generated {len(senders)} spikes across {n_neurons} neurons")
print(f"DAT: {dat_path}")
print(f"H5:  {h5_path}")
