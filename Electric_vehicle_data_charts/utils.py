import pandas as pd
import numpy as np
import plotly.express as px


# -------- Plot 1 --------
def plot_1(data):
    fig = px.ecdf(
        data,
        x="Electric Range",
        color="Electric Vehicle Type",
        title="Cumulative Distribution of Electric Range by Vehicle Type"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white"),
        height=520
    )

    return fig


# -------- Plot 2 --------
def plot_2(data):
    top_makes = data["Make"].value_counts().head(15).index
    filtered = data[data["Make"].isin(top_makes)]

    area_df = (
        filtered
        .groupby(["Model Year", "Make"])
        .size()
        .reset_index(name="count")
    )

    fig = px.area(
        area_df,
        x="Model Year",
        y="count",
        color="Make",
        title="Top 15 Manufacturers Market Share Over Time"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white"),
        height=520
    )

    return fig


# -------- Plot 3 --------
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
        "Total Range Capacity: " + agg["total_range"].map("{:,.0f}".format) + " miles<br>"
        "BEV Share: " + agg["bev_percent"].map("{:.2f}".format) + "%<br>"
        "Avg Range: " + agg["avg_range"].map("{:.0f}".format) + " miles"
    )

    fig = px.choropleth(
        agg,
        locations="State",
        locationmode="USA-states",
        color="vehicle_count",
        scope="usa",
        color_continuous_scale="Greens",
        title="Electric Vehicle Adoption by State",
    )

    fig.update_traces(hovertemplate=agg["hover"])
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white"),
        height=520
    )

    return fig


# -------- Plot 4 --------
def plot_4(data):
    fig = px.sunburst(
        data,
        path=["Electric Vehicle Type", "Make"],
        title="EV Composition by Type and Manufacturer"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white"),
        height=520
    )

    return fig


# -------- Plot 5 --------
def plot_5(data):
    agg = data.groupby(["Make", "Electric Vehicle Type"]).size().reset_index(name="count")

    fig = px.bar(
        agg,
        x="Make",
        y="count",
        color="Electric Vehicle Type",
        title="EV Type Distribution by Manufacturer"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white"),
        height=520
    )

    return fig


# -------- Plot 6 --------
def plot_6(data):
    fig = px.scatter(
        data,
        x="Model Year",
        y="Electric Range",
        color="Electric Vehicle Type",
        hover_data=["Make", "Model"],
        title="Electric Range vs Model Year by Vehicle Type"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.1)", color="white"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.1)", color="white"),
        height=520
    )

    return fig


# -------- Plot 7 --------
def transform(x):
    if type(x) is np.ndarray:
        return 'Mixed'
    elif x == 'Eligibility unknown as battery range has not been researched':
        return 'Unknown'
    elif x == 'Clean Alternative Fuel Vehicle Eligible':
        return 'Eligible'
    else:
        return 'Not Eligible'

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

    fig = px.scatter_mapbox(
        cafv,
        lat="Latitude",
        lon="Longitude",
        color="CAFV",
        hover_name="CAFV",
        height=600,
        title="CAFV Eligibility by Vehicle Location",
        color_discrete_map={
            "Eligible": "green",
            "Not Eligible": "red",
            "Unknown": "black",
            "Mixed": "orange"
        }
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white"),
        height=520
    )

    return fig


# -------- Plot 8 --------
def plot_8(data):
    heatmap_df = (
        data
        .groupby(["Model Year", "Electric Vehicle Type"])
        .size()
        .reset_index(name="count")
    )

    fig = px.density_heatmap(
        heatmap_df,
        x="Model Year",
        y="Electric Vehicle Type",
        z="count",
        color_continuous_scale="Viridis",
        title="EV Adoption Intensity by Vehicle Type and Model Year"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font=dict(color="white"),
        height=520
    )

    return fig

