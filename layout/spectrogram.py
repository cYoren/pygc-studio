from dash import html, dcc

spectrogram_panel = html.Div([
    html.H4("GC Spectrum by Channel Pair"),
    html.Div([
        html.Label("Source neuron:"),
        dcc.Dropdown(id="src-neuron-dd", style={"width": "120px", "display": "inline-block"}),
        html.Label("Target neuron:", style={"marginLeft": "16px"}),
        dcc.Dropdown(id="tgt-neuron-dd", style={"width": "120px", "display": "inline-block"}),
    ], style={"marginBottom": "12px"}),
    dcc.Graph(id="gc-spectrum", style={"height": "400px"}),
])
