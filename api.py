from __future__ import annotations
import io as stdlib_io
import tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse

from loaders.nest_reader import auto_read
from loaders.validators import validate_spike_train, validate_gid_continuity
from analysis.gc import compute_gc
from analysis.order_select import select_order

api = FastAPI()
executor = ThreadPoolExecutor(max_workers=4)

_state: dict = {}


@api.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    content = await file.read()
    suffix = Path(file.filename).suffix.lower()

    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    spike_train = auto_read(tmp_path)
    summary = validate_spike_train(spike_train)
    _state["spike_train"] = spike_train
    _state["summary"] = summary
    Path(tmp_path).unlink(missing_ok=True)
    return summary


@api.post("/load-path")
async def load_path(path: str):
    p = Path(path)
    if not p.exists():
        raise HTTPException(status_code=404, detail=f"File not found: {path}")
    spike_train = auto_read(p)
    summary = validate_spike_train(spike_train)
    _state["spike_train"] = spike_train
    _state["summary"] = summary
    return summary


@api.post("/analyze")
async def analyze(
    t_start: float = 0,
    t_end: float = 5000,
    order: int = 5,
    auto_order: bool = False,
    freq_min: float = 0,
    freq_max: float = 500,
    dt: float = 0.1,
):
    if "spike_train" not in _state:
        raise HTTPException(status_code=400, detail="No data loaded")

    spike_train = _state["spike_train"]
    fs = 1000.0 / dt

    i_start = max(0, int(t_start / dt))
    i_end = min(spike_train.shape[1], int(t_end / dt))
    windowed = spike_train[:, i_start:i_end]

    if auto_order:
        order = select_order(windowed, max_order=20, criterion="bic")

    gc_result = compute_gc(windowed, order, fs)

    freq = gc_result["freq"]
    freq_mask = (freq >= freq_min) & (freq <= freq_max)

    gc_filtered = gc_result["gc"][:, :, freq_mask]
    gc_integrated = np.trapezoid(gc_filtered, freq[freq_mask], axis=2)

    _state["gc_result"] = gc_result
    _state["gc_integrated"] = gc_integrated
    _state["freq_mask"] = freq_mask

    return {
        "order_used": gc_result["order_used"],
        "n_channels": int(windowed.shape[0]),
        "n_freq": int(freq_mask.sum()),
        "gc_integrated": gc_integrated.tolist(),
    }


@api.get("/export/npy")
async def export_npy():
    if "gc_result" not in _state:
        raise HTTPException(status_code=400, detail="No analysis results")
    buf = stdlib_io.BytesIO()
    np.save(buf, _state["gc_result"]["gc"])
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/octet-stream",
        headers={"Content-Disposition": "attachment; filename=gc_matrix.npy"},
    )
