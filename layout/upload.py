from dash import html, dcc

upload_component = html.Div([
    dcc.Upload(
        id="upload-data",
        children=html.Div(["Drag & drop or ", html.A("select a file")]),
        style={
            "width": "100%",
            "height": "80px",
            "lineHeight": "80px",
            "borderWidth": "2px",
            "borderStyle": "dashed",
            "borderRadius": "8px",
            "textAlign": "center",
            "marginBottom": "12px",
        },
    ),
    html.Div([
        html.Label("Or enter file path:"),
        dcc.Input(
            id="file-path-input",
            type="text",
            placeholder="/path/to/spikes.dat",
            style={"width": "100%", "marginBottom": "8px"},
        ),
        html.Button("Load from path", id="load-path-btn", n_clicks=0),
    ]),
    html.Div(id="upload-status", style={"marginTop": "12px", "color": "#555"}),
])
