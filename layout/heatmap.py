from dash import html, dcc

heatmap_panel = html.Div([
    html.H4("Directed Connectivity Matrix"),
    dcc.Graph(id="gc-heatmap", style={"height": "500px"}),
], style={"marginBottom": "20px"})
