from dash import html, dcc

controls_sidebar = html.Div([
    html.H4("Analysis Parameters"),

    html.Label("Time window (ms)"),
    html.Div([
        dcc.Input(id="t-start", type="number", value=0, step=10, style={"width": "48%"}),
        dcc.Input(id="t-end", type="number", value=5000, step=10, style={"width": "48%"}),
    ], style={"display": "flex", "justifyContent": "space-between", "marginBottom": "12px"}),

    html.Label("AR model order"),
    html.Div([
        dcc.Slider(
            id="ar-order-slider",
            min=1,
            max=30,
            step=1,
            value=5,
            marks={i: str(i) for i in range(0, 31, 5)},
        ),
    ], style={"marginBottom": "8px"}),
    dcc.Checklist(
        id="auto-order-check",
        options=[{"label": " Auto (BIC)", "value": "auto"}],
        value=[],
        style={"marginBottom": "12px"},
    ),

    html.Label("Frequency range (Hz)"),
    html.Div([
        dcc.Input(id="freq-min", type="number", value=0, step=1, style={"width": "48%"}),
        dcc.Input(id="freq-max", type="number", value=500, step=1, style={"width": "48%"}),
    ], style={"display": "flex", "justifyContent": "space-between", "marginBottom": "16px"}),

    html.Button("Run Analysis", id="run-btn", n_clicks=0, style={
        "width": "100%", "padding": "10px", "backgroundColor": "#4CAF50",
        "color": "white", "border": "none", "borderRadius": "4px",
        "cursor": "pointer", "fontSize": "16px", "marginBottom": "8px",
    }),

    html.Button("Export Results", id="export-btn", n_clicks=0, style={
        "width": "100%", "padding": "10px", "backgroundColor": "#2196F3",
        "color": "white", "border": "none", "borderRadius": "4px",
        "cursor": "pointer", "fontSize": "16px",
    }),

    dcc.Download(id="download-npy"),
    dcc.Download(id="download-svg"),

    dcc.Loading(
        id="loading-indicator",
        children=html.Div(id="computation-status"),
        type="circle",
    ),
], style={
    "padding": "20px",
    "backgroundColor": "#f8f9fa",
    "borderRadius": "8px",
    "height": "100%",
})
