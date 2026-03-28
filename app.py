from __future__ import annotations
import base64
import io as stdlib_io
import tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, Future

import numpy as np
import plotly.graph_objects as go
from dash import Dash, html, dcc, Input, Output, State, callback, no_update
from fastapi import FastAPI
from starlette.middleware.wsgi import WSGIMiddleware

from loaders.nest_reader import auto_read
from loaders.validators import validate_spike_train, validate_time_window
from analysis.gc import compute_gc
from analysis.order_select import select_order
from layout.upload import upload_component
from layout.controls import controls_sidebar
from layout.heatmap import heatmap_panel
from layout.spectrogram import spectrogram_panel

executor = ThreadPoolExecutor(max_workers=4)
_store: dict = {}

server = FastAPI()
dash_app = Dash(
    __name__,
    requests_pathname_prefix="/",
    suppress_callback_exceptions=True,
)

dash_app.layout = html.Div([
    html.H1("pyGC Studio", style={"textAlign": "center", "padding": "16px"}),
    html.Div([
        html.Div([
            upload_component,
            html.Hr(),
            controls_sidebar,
        ], style={"width": "300px", "flexShrink": 0}),
        html.Div([
            html.Div(id="validation-summary", style={"marginBottom": "16px"}),
            heatmap_panel,
            spectrogram_panel,
        ], style={"flex": 1, "padding": "0 20px"}),
    ], style={"display": "flex", "maxWidth": "1400px", "margin": "0 auto"}),
    dcc.Store(id="spike-store"),
    dcc.Store(id="gc-store"),
], style={"fontFamily": "system-ui, sans-serif", "padding": "20px"})


@callback(
    Output("spike-store", "data"),
    Output("upload-status", "children"),
    Output("validation-summary", "children"),
    Output("t-end", "value"),
    Input("upload-data", "contents"),
    Input("load-path-btn", "n_clicks"),
    State("upload-data", "filename"),
    State("file-path-input", "value"),
    prevent_initial_call=True,
)
def load_data(contents, n_clicks, filename, file_path):
    from dash import ctx

    spike_train = None
    source_name = ""

    if ctx.triggered_id == "upload-data" and contents:
        content_type, content_string = contents.split(",")
        decoded = base64.b64decode(content_string)
        suffix = Path(filename).suffix.lower()
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(decoded)
            tmp_path = tmp.name
        spike_train = auto_read(tmp_path)
        Path(tmp_path).unlink(missing_ok=True)
        source_name = filename

    elif ctx.triggered_id == "load-path-btn" and file_path:
        spike_train = auto_read(file_path)
        source_name = Path(file_path).name

    if spike_train is None:
        return no_update, no_update, no_update, no_update

    summary = validate_spike_train(spike_train)
    _store["spike_train"] = spike_train

    status_msg = f"Loaded: {source_name}"
    summary_div = html.Div([
        html.H4("Data Summary"),
        html.Ul([
            html.Li(f"Neurons: {summary['n_neurons']}"),
            html.Li(f"Timepoints: {summary['n_timepoints']}"),
            html.Li(f"Duration: {summary['t_max_ms']:.1f} ms"),
            html.Li(f"Total spikes: {summary['total_spikes']}"),
        ]),
    ])

    return summary, status_msg, summary_div, summary["t_max_ms"]


def _run_gc(spike_train, t_start, t_end, order, auto_order_flag, freq_min, freq_max, dt=0.1):
    fs = 1000.0 / dt
    windowed = validate_time_window(spike_train, t_start, t_end, dt)

    if auto_order_flag:
        order = select_order(windowed, max_order=20, criterion="bic")

    gc_result = compute_gc(windowed, order, fs)

    freq = gc_result["freq"]
    freq_mask = (freq >= freq_min) & (freq <= freq_max)
    gc_filtered = gc_result["gc"][:, :, freq_mask]
    gc_integrated = np.trapezoid(gc_filtered, freq[freq_mask], axis=2)

    return {
        "gc_result": gc_result,
        "gc_integrated": gc_integrated,
        "freq_mask": freq_mask,
        "order_used": gc_result["order_used"],
    }


@callback(
    Output("gc-store", "data"),
    Output("gc-heatmap", "figure"),
    Output("computation-status", "children"),
    Output("src-neuron-dd", "options"),
    Output("tgt-neuron-dd", "options"),
    Output("src-neuron-dd", "value"),
    Output("tgt-neuron-dd", "value"),
    Input("run-btn", "n_clicks"),
    State("t-start", "value"),
    State("t-end", "value"),
    State("ar-order-slider", "value"),
    State("auto-order-check", "value"),
    State("freq-min", "value"),
    State("freq-max", "value"),
    prevent_initial_call=True,
)
def run_analysis(n_clicks, t_start, t_end, order, auto_order, freq_min, freq_max):
    if "spike_train" not in _store:
        return no_update, no_update, "No data loaded", no_update, no_update, no_update, no_update

    auto_flag = "auto" in (auto_order or [])
    future: Future = executor.submit(
        _run_gc, _store["spike_train"], t_start, t_end, order, auto_flag, freq_min, freq_max
    )
    result = future.result(timeout=300)

    _store["gc_result"] = result["gc_result"]
    _store["gc_integrated"] = result["gc_integrated"]

    gc_int = result["gc_integrated"]
    n_ch = gc_int.shape[0]
    labels = [f"N{i}" for i in range(n_ch)]

    fig = go.Figure(data=go.Heatmap(
        z=gc_int,
        x=labels,
        y=labels,
        colorscale="Viridis",
        text=np.round(gc_int, 4).astype(str),
        texttemplate="%{text}",
        hovertemplate="From %{x} → To %{y}<br>GC = %{z:.4f}<extra></extra>",
    ))
    fig.update_layout(
        title=f"Integrated GC (order={result['order_used']})",
        xaxis_title="Source",
        yaxis_title="Target",
        yaxis_autorange="reversed",
    )

    neuron_opts = [{"label": f"Neuron {i}", "value": i} for i in range(n_ch)]
    src_default = 0
    tgt_default = min(1, n_ch - 1)

    status = f"Done. AR order = {result['order_used']}"
    return {"order_used": result["order_used"]}, fig, status, neuron_opts, neuron_opts, src_default, tgt_default


@callback(
    Output("gc-spectrum", "figure"),
    Input("src-neuron-dd", "value"),
    Input("tgt-neuron-dd", "value"),
    prevent_initial_call=True,
)
def update_spectrum(src, tgt):
    if "gc_result" not in _store or src is None or tgt is None:
        return go.Figure()

    gc_result = _store["gc_result"]
    freq = gc_result["freq"]
    gc_full = gc_result["gc"]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=freq, y=gc_full[tgt, src, :],
        mode="lines", name=f"N{src} → N{tgt}",
    ))
    fig.add_trace(go.Scatter(
        x=freq, y=gc_full[src, tgt, :],
        mode="lines", name=f"N{tgt} → N{src}", line=dict(dash="dash"),
    ))
    fig.update_layout(
        title=f"GC Spectrum: N{src} ↔ N{tgt}",
        xaxis_title="Frequency (Hz)",
        yaxis_title="Granger Causality",
    )
    return fig


@callback(
    Output("download-npy", "data"),
    Input("export-btn", "n_clicks"),
    prevent_initial_call=True,
)
def export_npy(n_clicks):
    if "gc_result" not in _store:
        return no_update
    buf = stdlib_io.BytesIO()
    np.save(buf, _store["gc_result"]["gc"])
    buf.seek(0)
    return dcc.send_bytes(buf.getvalue(), "gc_matrix.npy")


from api import api as fastapi_routes  # noqa: E402

server.mount("/api", fastapi_routes)
server.mount("/", WSGIMiddleware(dash_app.server))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(server, host="0.0.0.0", port=8050)
