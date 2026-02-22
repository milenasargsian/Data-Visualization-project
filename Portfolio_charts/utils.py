import pandas as pd
import plotly.graph_objects as go


APP_BG_COLOR = "#2B2B2B"
DIV_BG_COLOR = "#3C3F41"

GRADE_ORDER = ["A", "B", "C", "D", "E", "F", "G"]

CARD_STYLE = {
    "backgroundColor": DIV_BG_COLOR,
    "borderRadius": "12px",
    "padding": "12px",
    "flex": "1 1 0",
    "minWidth": "520px",
}

ROW_STYLE = {
    "display": "flex",
    "gap": "12px",
    "justifyContent": "center",
    "alignItems": "stretch",
    "flexWrap": "wrap",
    "marginBottom": "12px",
}

CONTROLS_STYLE = {
    "display": "flex",
    "gap": "12px",
    "justifyContent": "center",
    "alignItems": "center",
    "flexWrap": "wrap",
    "marginBottom": "10px",
}


def _ensure_datetime(dfx: pd.DataFrame, col: str) -> pd.DataFrame:
    out = dfx.copy()
    out[col] = pd.to_datetime(out[col], errors="coerce")

    return out


def _filter_by_date(dfx: pd.DataFrame, start_date, end_date) -> pd.DataFrame:
    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)

    return dfx[(dfx["issue_date"] >= start) & (dfx["issue_date"] <= end)]


def _empty_figure(title="No data"):
    fig = go.Figure()
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=DIV_BG_COLOR,
        plot_bgcolor=DIV_BG_COLOR,
        height=520,
        title={"text": title, "x": 0.5, "font": {"color": "white"}},
        font=dict(color="white"),
    )
    fig.add_annotation(
        text="No data for selected filters.",
        x=0.5, y=0.5, xref="paper", yref="paper",
        showarrow=False, font=dict(color="white", size=16)
    )

    return fig


# Chart 1
def plot_monthly_loan_count_by_grade(dfx, grades, start_date, end_date):
    dfx = _ensure_datetime(dfx, "issue_date")
    dfx = _filter_by_date(dfx, start_date, end_date)

    if dfx.empty:
        return _empty_figure("Monthly Loan Count by Grade")

    if not grades:
        grades = GRADE_ORDER

    monthly = (
        dfx[dfx["grade"].isin(grades)]
        .groupby([pd.Grouper(key="issue_date", freq="ME"), "grade"])["id"]
        .count()
        .reset_index(name="loan_count")
    )

    fig = go.Figure()
    for g in grades:
        sub = monthly[monthly["grade"] == g]
        if sub.empty:
            continue
        fig.add_trace(go.Scatter(
            x=sub["issue_date"],
            y=sub["loan_count"],
            mode="lines+markers",
            name=f"Grade {g}",
            hovertemplate=(
                "<b>Grade: %{customdata}</b><br>"
                "Month: %{x|%Y-%m}<br>"
                "Loans issued: %{y:,}<extra></extra>"
            ),
            customdata=sub["grade"],
        ))

    fig.update_layout(
        title={"text": "Monthly Loan Count by Grade", "x": 0.5, "font": {"color": "white"}},
        template="plotly_dark",
        paper_bgcolor=DIV_BG_COLOR,
        plot_bgcolor=DIV_BG_COLOR,
        height=520,
        legend=dict(orientation="h", y=1.05, x=0.5, xanchor="center"),
        xaxis=dict(tickformat="%Y-%m", color="white", showgrid=False),
        yaxis=dict(color="white", gridcolor="rgba(255,255,255,0.2)", zeroline=False),
        font=dict(color="white"),
    )

    return fig


# Chart 2
def plot_map_by_range(dfx, start_date, end_date):
    dfx = _ensure_datetime(dfx, "issue_date")
    dfx = _filter_by_date(dfx, start_date, end_date)

    if dfx.empty:
        return _empty_figure("Loan Portfolio Map")

    agg = (
        dfx.groupby("address_state")
        .agg(
            loan_count=("id", "count"),
            loan_amount=("loan_amount", "sum"),
            bad_count=("Good Or Bad Loan", lambda x: (x == "Bad").sum()),
            bad_amount=("loan_amount", lambda s: s[dfx.loc[s.index, "Good Or Bad Loan"].eq("Bad")].sum()),
            avg_income=("annual_income", "mean"),
        )
        .reset_index()
    )

    agg["bad_percent"] = (agg["bad_amount"] / agg["loan_amount"] * 100).replace([pd.NA, pd.NaT], 0).fillna(0).round(2)

    agg["hover"] = (
        "State: " + agg["address_state"].astype(str) + "<br>"
        "Loans: " + agg["loan_count"].map(lambda x: f"{x:,}") + "<br>"
        "Loan Amount: $" + agg["loan_amount"].map(lambda x: f"{x:,.0f}") + "<br>"
        "Bad Loans: " + agg["bad_count"].map(lambda x: f"{x:,}") + "<br>"
        "Bad Amount: $" + agg["bad_amount"].map(lambda x: f"{x:,.0f}") + "<br>"
        "Bad Loan %: " + agg["bad_percent"].map(lambda x: f"{x:.2f}") + "%<br>"
        "Avg Income: $" + agg["avg_income"].map(lambda x: f"{x:,.0f}")
    )

    fig = go.Figure(go.Choropleth(
        locations=agg["address_state"],
        z=agg["loan_amount"],
        locationmode="USA-states",
        colorscale="Greens",
        marker_line_color="white",
        marker_line_width=1,
        colorbar_title="Loan Amount",
        text=agg["hover"],
        hoverinfo="text",
    ))

    fig.update_layout(
        title={"text": "Loan Portfolio Map", "x": 0.5, "font": {"color": "white"}},
        template="plotly_dark",
        paper_bgcolor=DIV_BG_COLOR,
        plot_bgcolor=DIV_BG_COLOR,
        height=520,
        geo=dict(
            scope="usa",
            projection=go.layout.geo.Projection(type="albers usa"),
            bgcolor=DIV_BG_COLOR,
            lakecolor=DIV_BG_COLOR,
            landcolor=DIV_BG_COLOR,
            subunitcolor="rgba(255,255,255,0.2)",
            showlakes=True,
            showland=True,
        ),
        font=dict(color="white"),
    )

    return fig


# Chart 3
def plot_grade_or_subgrade_bar(dfx, start_date, end_date, subgrade_mode=False, selected_grade="A"):
    dfx = _ensure_datetime(dfx, "issue_date")
    dfx = _filter_by_date(dfx, start_date, end_date)

    if dfx.empty:
        return _empty_figure("Loan Amount by Grade / Subgrade")

    if not subgrade_mode:
        agg = (
            dfx.groupby("grade")["loan_amount"]
            .sum()
            .reindex(GRADE_ORDER)
            .dropna()
            .reset_index(name="loan_amount")
        )
        title = "Loan Amount by Grade"
        x = agg["grade"]
    else:
        dfx2 = dfx[dfx["grade"] == selected_grade]
        if dfx2.empty:
            return _empty_figure(f"No data for grade {selected_grade}")
        agg = (
            dfx2.groupby("sub_grade")["loan_amount"]
            .sum()
            .sort_index()
            .reset_index(name="loan_amount")
        )
        title = f"Loan Amount by Subgrade (Grade {selected_grade})"
        x = agg["sub_grade"]

    fig = go.Figure(go.Bar(
        x=x,
        y=agg["loan_amount"],
        text=agg["loan_amount"].map(lambda v: f"{v:,.0f}"),
        textposition="outside",
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Loan Amount: %{y:,.0f}<extra></extra>"
        ),
    ))

    fig.update_layout(
        title={"text": title, "x": 0.5, "font": {"color": "white"}},
        template="plotly_dark",
        paper_bgcolor=DIV_BG_COLOR,
        plot_bgcolor=DIV_BG_COLOR,
        height=520,
        xaxis=dict(color="white"),
        yaxis=dict(color="white", gridcolor="rgba(255,255,255,0.2)"),
        font=dict(color="white"),
        margin=dict(l=40, r=20, t=70, b=50),
    )

    return fig


# Chart 4
def plot_sunburst_grade_subgrade(dfx, start_date, end_date):
    dfx = _ensure_datetime(dfx, "issue_date")
    dfx = _filter_by_date(dfx, start_date, end_date)

    if dfx.empty:
        return _empty_figure("Loan Amount by Grade and Subgrade")

    agg = (
        dfx.groupby(["grade", "sub_grade"])["loan_amount"]
        .sum()
        .reset_index()
    )

    labels, parents, values = [], [], []

    grade_totals = agg.groupby("grade")["loan_amount"].sum().reindex(GRADE_ORDER).dropna()
    for g, v in grade_totals.items():
        labels.append(g)
        parents.append("")
        values.append(v)

    for _, r in agg.iterrows():
        labels.append(r["sub_grade"])
        parents.append(r["grade"])
        values.append(r["loan_amount"])

    fig = go.Figure(go.Sunburst(
        labels=labels,
        parents=parents,
        values=values,
        branchvalues="total",
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Loan Amount: %{value:,.0f}<br>"
            "Percent of parent: %{percentParent:.1%}<br>"
            "Percent of total: %{percentRoot:.1%}<extra></extra>"
        ),
    ))

    fig.update_layout(
        title={"text": "Loan Amount by Grade and Subgrade", "x": 0.5, "font": {"color": "white"}},
        template="plotly_dark",
        paper_bgcolor=DIV_BG_COLOR,
        plot_bgcolor=DIV_BG_COLOR,
        height=520,
        margin=dict(l=20, r=20, t=70, b=20),
        font=dict(color="white"),
    )

    return fig


# Chart 5
def plot_horizontal_category_count(dfx, start_date, end_date, variable="purpose", top_n=20):
    if variable not in ["purpose", "home_ownership", "emp_length"]:
        return _empty_figure("Invalid variable")

    dfx = _ensure_datetime(dfx, "issue_date")
    dfx = _filter_by_date(dfx, start_date, end_date)

    if dfx.empty:
        return _empty_figure("Count by Category")

    s = dfx[variable].fillna("Unknown").astype(str)

    agg = (
        s.value_counts()
        .head(top_n)
        .sort_values(ascending=True)
        .reset_index()
    )
    agg.columns = [variable, "count"]

    title_map = {
        "purpose": "Count by Purpose",
        "home_ownership": "Count by Home Ownership",
        "emp_length": "Count by Employment Length",
    }

    fig = go.Figure(go.Bar(
        x=agg["count"],
        y=agg[variable],
        orientation="h",
        text=agg["count"].map(lambda v: f"{v:,}"),
        textposition="inside",
        hovertemplate="<b>%{y}</b><br>Count: %{x:,}<extra></extra>",
    ))

    fig.update_layout(
        title={"text": title_map[variable], "x": 0.5, "font": {"color": "white"}},
        template="plotly_dark",
        paper_bgcolor=DIV_BG_COLOR,
        plot_bgcolor=DIV_BG_COLOR,
        height=520,
        margin=dict(l=140, r=20, t=70, b=40),
        xaxis=dict(color="white", gridcolor="rgba(255,255,255,0.2)"),
        yaxis=dict(color="white"),
        font=dict(color="white"),
    )

    return fig
