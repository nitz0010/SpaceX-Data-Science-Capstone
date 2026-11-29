"""SpaceX Falcon 9 launch dashboard (Plotly Dash).

Run with:
    python spacex_dash_app.py
then open http://127.0.0.1:8050

Controls
    * Launch-site dropdown - "All sites" or a single site.
    * Payload range slider - restricts both charts to launches in that mass range.

Charts
    * Pie: successful landings per site (all sites) or landed vs. not landed (one site).
    * Scatter: payload mass vs. landing result, coloured by orbit.
"""
from __future__ import annotations

from math import ceil

import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

from spacex_data import load_launches

ALL_SITES = "ALL"
RESULT_COLORS = {"Landed": "#2a9d8f", "Not landed": "#e76f51"}

# --------------------------------------------------------------------------- #
# Data
# --------------------------------------------------------------------------- #
df = load_launches()
df["Result"] = df["Class"].map({1: "Landed", 0: "Not landed"})

site_names = sorted(df["LaunchSite"].dropna().unique())
payload_max = int(ceil(df["PayloadMass"].max() / 1000) * 1000)

# --------------------------------------------------------------------------- #
# Layout
# --------------------------------------------------------------------------- #
app = Dash(__name__)
server = app.server  # exposes the Flask server for deployment (e.g. gunicorn)

app.layout = html.Div(
    style={"maxWidth": "1100px", "margin": "0 auto", "padding": "0 16px", "fontFamily": "sans-serif"},
    children=[
        html.H1(
            "SpaceX Falcon 9 Launch Records",
            style={"textAlign": "center", "color": "#503D36", "fontSize": 36},
        ),
        dcc.Dropdown(
            id="site-dropdown",
            options=[{"label": "All sites", "value": ALL_SITES}]
            + [{"label": site, "value": site} for site in site_names],
            value=ALL_SITES,
            clearable=False,
            searchable=True,
        ),
        html.Br(),
        dcc.Graph(id="success-pie-chart"),
        html.P("Payload range (kg):", style={"fontWeight": "bold"}),
        dcc.RangeSlider(
            id="payload-slider",
            min=0,
            max=payload_max,
            step=500,
            marks={v: f"{v:,}" for v in range(0, payload_max + 1, 2500)},
            value=[0, payload_max],
            tooltip={"placement": "bottom"},
        ),
        dcc.Graph(id="success-payload-scatter-chart"),
    ],
)


# --------------------------------------------------------------------------- #
# Callbacks
# --------------------------------------------------------------------------- #
def empty_figure(message: str) -> go.Figure:
    """A blank figure with a message, shown when a filter matches no launches."""
    fig = go.Figure()
    fig.update_layout(
        title=message,
        xaxis={"visible": False},
        yaxis={"visible": False},
    )
    return fig


@app.callback(
    Output("success-pie-chart", "figure"),
    Output("success-payload-scatter-chart", "figure"),
    Input("site-dropdown", "value"),
    Input("payload-slider", "value"),
)
def update_graphs(selected_site: str, payload_range: list[int]):
    low, high = payload_range
    in_range = df[df["PayloadMass"].between(low, high)]
    subset = in_range if selected_site == ALL_SITES else in_range[in_range["LaunchSite"] == selected_site]

    if subset.empty:
        message = "No launches match the selected filters"
        return empty_figure(message), empty_figure(message)

    # Pie chart
    if selected_site == ALL_SITES:
        landed_by_site = subset.groupby("LaunchSite", as_index=False)["Class"].sum()
        if landed_by_site["Class"].sum() == 0:
            pie = empty_figure("No successful landings in this payload range")
        else:
            pie = px.pie(
                landed_by_site, values="Class", names="LaunchSite",
                title="Successful landings by launch site",
            )
    else:
        outcome_counts = subset.groupby("Result", as_index=False).size()
        pie = px.pie(
            outcome_counts, values="size", names="Result", color="Result",
            color_discrete_map=RESULT_COLORS,
            title=f"Landing outcomes at {selected_site}",
        )

    # Scatter chart
    scatter = px.scatter(
        subset, x="PayloadMass", y="Result", color="Orbit", opacity=0.8,
        category_orders={"Result": ["Not landed", "Landed"]},
        labels={"PayloadMass": "Payload mass (kg)", "Result": "Landing result"},
        hover_data=["FlightNumber", "LaunchSite"],
        title="Payload mass vs. landing result"
        + ("" if selected_site == ALL_SITES else f" - {selected_site}"),
    )
    scatter.update_traces(marker={"size": 11})

    return pie, scatter


if __name__ == "__main__":
    app.run(debug=True)
