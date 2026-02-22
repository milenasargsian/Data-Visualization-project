import plotly.graph_objects as go
import pandas as pd
import numpy as np
# import plotly.express as px


# Cumulative Distribution of Electric Range
# compares how electric driving range is distributed across different Electric Vehicle Types
# Shows what percentage of vehicles have an electric range below a given value
def plot_1(data):
    fig = go.Figure()

    for ev_type in data["Electric Vehicle Type"].unique():
        sub = data[data["Electric Vehicle Type"] == ev_type]
        ranges = np.sort(sub["Electric Range"].dropna())
        y = np.arange(1, len(ranges) + 1) / len(ranges)

        fig.add_trace(
            go.Scatter(
                x=ranges,
                y=y,
                mode="lines",
                name=ev_type,
                line=dict(width=3)
            )
        )

    fig.update_layout(
        title="Cumulative Distribution of Electric Range by Vehicle Type",
        xaxis_title="Electric Range (miles)",
        yaxis_title="Cumulative Proportion",
        template="plotly_dark",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white"),
        height=520
    )

    return fig


# Top 15 Manufacturers Market Share Over Time
# Shows how the top 15 manufacturers evolved over model years
# It highlights: Growth trends, Dominant manufacturers, Market competition over time
def plot_2(data):
    top_makes = data["Make"].value_counts().head(15).index
    filtered = data[data["Make"].isin(top_makes)]

    area_df = (
        filtered
        .groupby(["Model Year", "Make"])
        .size()
        .reset_index(name="count")
    )

    fig = go.Figure()

    for make in area_df["Make"].unique():
        sub = area_df[area_df["Make"] == make]
        fig.add_trace(
            go.Scatter(
                x=sub["Model Year"],
                y=sub["count"],
                stackgroup="one",  # show cumulative market presence
                mode="lines",
                name=make
            )
        )

    fig.update_layout(
        title="Top 15 Manufacturers Market Share Over Time",
        xaxis_title="Model Year",
        yaxis_title="Count",
        template="plotly_dark",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white")
    )

    return fig


# Electric Vehicle Adoption by State
# Shows U.S. choropleth map colored by EV count per state
# Reveals Regional EV adoption patterns, States leading or lagging in EV adoption
def plot_3(data):
    agg = (
        data.groupby("State")
        .agg(
            vehicle_count=("VIN (1-10)", "count"),
            total_range=("Electric Range", "sum"),
            bev_count=("Electric Vehicle Type", lambda x: (x == "Battery Electric Vehicle (BEV)").sum()),
            avg_range=("Electric Range", "mean"),
        )
        .reset_index()
    )
    agg["bev_percent"] = (agg["bev_count"] / agg["vehicle_count"] * 100).round(2)
    agg["hover"] = (
            "State: " + agg["State"] + "<br>"
            "EV Count: " + agg["vehicle_count"].map("{:,}".format) + "<br>"
            # "Total Range Capacity: " + agg["total_range"].map("{:,.0f}".format) + " miles<br>"
            "BEV Share: " + agg["bev_percent"].map("{:.2f}".format) + "%<br>"
            "Avg Range: " + agg["avg_range"].map("{:.0f}".format) + " miles"
    )

    fig = go.Figure(
        go.Choropleth(
            locations=agg["State"],
            locationmode="USA-states",
            z=agg["vehicle_count"],
            colorscale="Greens",
            text=agg["vehicle_count"],
            # colorbar_title="EV Count"
        )
    )
    fig.update_traces(
        hovertemplate=agg["hover"]
    )

    fig.update_layout(
        title="Electric Vehicle Adoption by State",
        geo_scope="usa",
        template="plotly_dark",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white"),
        height=520
    )

    return fig


# EV Composition by Type and Manufacturer
# Shows a two-level hierarchy
# Each size represents the number of vehicles, allowing to see
# Which EV types dominate the dataset
# Which manufacturers contribute most within each EV type
def plot_4(data):
    sunburst_df = (
        data
        .groupby(["Electric Vehicle Type", "Make"])
        .size()
        .reset_index(name="count")
    )

    labels, parents, values, ids = [], [], [], []

    for ev_type in sunburst_df["Electric Vehicle Type"].unique():
        labels.append(ev_type)
        parents.append("")
        values.append(0)
        ids.append(ev_type)

    for _, row in sunburst_df.iterrows():
        labels.append(row["Make"])
        parents.append(row["Electric Vehicle Type"])
        values.append(row["count"])

        ids.append(f"{row['Electric Vehicle Type']}|{row['Make']}")

    fig = go.Figure(
        go.Sunburst(
            labels=labels,
            parents=parents,
            values=values,
            ids=ids,
            branchvalues="remainder",
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Count: %{value}<br>"
                "Percent of parent: %{percentParent:.1%}<br>"
                "Percent of total: %{percentRoot:.1%}"
                "<extra></extra>"
            )
        )
    )

    fig.update_layout(
        title="EV Composition by Type and Manufacturer",
        template="plotly_dark",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white"),
        height=520
    )

    return fig


# EV Type Distribution by Manufacturer
# Compares how manufacturers split their production across EV types
# Highlights Manufacturer specialization, Diversity of EV offerings
def plot_5(data):
    agg = data.groupby(["Make", "Electric Vehicle Type"]).size().reset_index(name="count")

    fig = go.Figure()

    for ev_type in agg["Electric Vehicle Type"].unique():
        sub = agg[agg["Electric Vehicle Type"] == ev_type]
        fig.add_trace(
            go.Bar(
                x=sub["Make"],
                y=sub["count"],
                name=ev_type
            )
        )

    fig.update_layout(
        title="EV Type Distribution by Manufacturer",
        barmode="stack",
        template="plotly_dark",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white"),
        height=520
    )

    return fig


# Electric Range vs Model Year
# Shows electric range against model year, colored by EV type
# It demonstrates: Technological improvements over time
#                  Differences in range progression between EV types
def plot_6(data):
    fig = go.Figure()

    for ev_type in data["Electric Vehicle Type"].unique():
        sub = data[data["Electric Vehicle Type"] == ev_type]
        fig.add_trace(
            go.Scatter(
                x=sub["Model Year"],
                y=sub["Electric Range"],
                mode="markers",
                name=ev_type,
                text=sub["Make"]
            )
        )

    fig.update_layout(
        title="Electric Range vs Model Year by Vehicle Type",
        xaxis_title="Model Year",
        yaxis_title="Electric Range",
        template="plotly_dark",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white"),
        height=520
    )

    return fig

# Standardizes CAFV eligibility labels into four categories
def transform(x):
    if type(x) is np.ndarray:
        return 'Mixed'
    elif x == 'Eligibility unknown as battery range has not been researched':
        return 'Unknown'
    elif x == 'Clean Alternative Fuel Vehicle Eligible':
        return 'Eligible'
    else:
        return 'Not Eligible'

# CAFV Eligibility by Vehicle Location (Map)
# It spatially visualizes policy eligibility, helping identify geographic patterns
def plot_7(data):
    cafv = (
        data
        .groupby(['Vehicle Location'])['Clean Alternative Fuel Vehicle (CAFV) Eligibility']
        .aggregate(pd.Series.mode)
        .reset_index()
    )

    cafv['Coordinates'] = cafv['Vehicle Location'].apply(lambda x: x[7:-1])
    cafv['Latitude'] = cafv['Coordinates'].apply(lambda x: float(x.split()[1]))
    cafv['Longitude'] = cafv['Coordinates'].apply(lambda x: float(x.split()[0]))
    cafv['CAFV'] = cafv['Clean Alternative Fuel Vehicle (CAFV) Eligibility'].apply(transform)

    fig = go.Figure(
        go.Scattermapbox(
            lat=cafv["Latitude"],
            lon=cafv["Longitude"],
            mode="markers",
            marker=dict(
                size=9,
                color=cafv["CAFV"].map({
                    "Eligible": "green",
                    "Not Eligible": "red",
                    "Unknown": "black",
                    "Mixed": "orange"
                })
            ),
            text=cafv["CAFV"]
        )
    )

    fig.update_layout(
        title="CAFV Eligibility by Vehicle Location",
        mapbox_style="open-street-map",
        template="plotly_dark",
        paper_bgcolor="black",
        font=dict(color="white"),
        height=600,
        margin=dict(l=0, r=0, t=40, b=0)
    )

    return fig

# EV Adoption Intensity Heatmap
# It clearly shows Adoption peaks, Which EV types dominate specific years
def plot_8(data):
    heatmap_df = (
        data
        .groupby(["Model Year", "Electric Vehicle Type"])
        .size()
        .reset_index(name="count")
    )

    fig = go.Figure(
        go.Heatmap(
            x=heatmap_df["Model Year"],
            y=heatmap_df["Electric Vehicle Type"],
            z=heatmap_df["count"],
            colorscale="Viridis",
            hovertemplate=(
                "Year: %{x}<br>"
                "EV Type: %{y}<br>"
                "Count: %{z}<extra></extra>"
            )
        )
    )

    fig.update_layout(
        title="EV Adoption Intensity by Vehicle Type and Model Year",
        xaxis_title="Model Year",
        yaxis_title="Electric Vehicle Type",
        template="plotly_dark",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white"),
        height=520
    )

    return fig
