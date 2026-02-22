from dash import Dash, html, dcc, Input, Output
from utils import plot_map_by_range, plot_monthly_loan_count_by_grade, plot_sunburst_grade_subgrade, plot_grade_or_subgrade_bar, plot_horizontal_category_count
from utils import APP_BG_COLOR, CARD_STYLE, ROW_STYLE, CONTROLS_STYLE, GRADE_ORDER
import pandas as pd


df = pd.read_excel("portfolio.xlsx")


def create_layout():
    return html.Div(
        style={"backgroundColor": APP_BG_COLOR, "minHeight": "100vh", "padding": "18px"},
        children=[
            html.H1("Loan Portfolio Dashboard",
                    style={"textAlign": "center", "color": "white", "fontSize": 40, "marginBottom": 18}),

            # Row 1
            html.Div(style=ROW_STYLE, children=[
                html.Div(style=CARD_STYLE, children=[
                    html.Div(style=CONTROLS_STYLE, children=[
                        dcc.Dropdown(
                            id="grades_dropdown",
                            options=[{"label": g, "value": g} for g in GRADE_ORDER],
                            value=["A", "B", "C", "D", "E"],
                            multi=True,
                            style={"width": "340px"},
                        ),
                        dcc.DatePickerRange(
                            id="date_picker_1",
                            start_date="2021-07-01",
                            end_date="2021-12-31",
                            display_format="YYYY-MM-DD",
                        ),
                    ]),
                    dcc.Graph(id="chart_1", style={"height": "520px"}),
                ]),

                html.Div(style=CARD_STYLE, children=[
                    html.Div(style=CONTROLS_STYLE, children=[
                        dcc.DatePickerRange(
                            id="date_picker_2",
                            start_date="2021-07-01",
                            end_date="2021-12-31",
                            display_format="YYYY-MM-DD",
                        ),
                    ]),
                    dcc.Graph(id="chart_2", style={"height": "520px"}),
                ]),
            ]),

            # Row 2
            html.Div(
                style={**CARD_STYLE, "minWidth": "unset"},
                children=[
                    html.Div(style=CONTROLS_STYLE, children=[
                        dcc.DatePickerRange(
                            id="date_picker_3",
                            start_date="2021-01-01",
                            end_date="2021-12-31",
                            display_format="YYYY-MM-DD",
                        ),
                        dcc.Checklist(
                            id="subgrade_toggle",
                            options=[{"label": " Subgrade Mode", "value": "on"}],
                            value=[],
                            style={"color": "white"},
                        ),
                        dcc.Dropdown(
                            id="grade_for_subgrade",
                            options=[{"label": g, "value": g} for g in GRADE_ORDER],
                            value="A",
                            clearable=False,
                            disabled=True,  # enabled via callback
                            style={"width": "160px"},
                        )
                    ]),
                    dcc.Graph(id="chart_3", style={"height": "520px"}),
                ],
            ),

            html.Div(style={"height": "12px"}),

            # Row 3
            html.Div(style=ROW_STYLE, children=[
                html.Div(style=CARD_STYLE, children=[
                    html.Div(style=CONTROLS_STYLE, children=[
                        dcc.DatePickerRange(
                            id="date_picker_4",
                            start_date="2021-01-01",
                            end_date="2021-12-31",
                            display_format="YYYY-MM-DD",
                        ),
                    ]),
                    dcc.Graph(id="chart_4", style={"height": "520px"}),
                ]),

                html.Div(style=CARD_STYLE, children=[
                    html.Div(style=CONTROLS_STYLE, children=[
                        dcc.DatePickerRange(
                            id="date_picker_5",
                            start_date="2021-01-01",
                            end_date="2021-12-31",
                            display_format="YYYY-MM-DD",
                        ),
                        dcc.Dropdown(
                            id="var_dropdown",
                            options=[
                                {"label": "purpose", "value": "purpose"},
                                {"label": "home_ownership", "value": "home_ownership"},
                                {"label": "emp_length", "value": "emp_length"},
                            ],
                            value="purpose",
                            clearable=False,
                            style={"width": "220px"},
                        ),
                    ]),
                    dcc.Graph(id="chart_5", style={"height": "520px"}),
                ]),
            ]),
        ],
    )


app = Dash(__name__)
app.layout = create_layout()

@app.callback(
    Output("chart_1", "figure"),
    Input("grades_dropdown", "value"),
    Input("date_picker_1", "start_date"),
    Input("date_picker_1", "end_date"),
)
def update_chart_1(grades, start_date, end_date):
    return plot_monthly_loan_count_by_grade(df, grades, start_date, end_date)


@app.callback(
    Output("chart_2", "figure"),
    Input("date_picker_2", "start_date"),
    Input("date_picker_2", "end_date"),
)
def update_chart_2(start_date, end_date):
    return plot_map_by_range(df, start_date, end_date)


@app.callback(
    Output("grade_for_subgrade", "disabled"),
    Input("subgrade_toggle", "value"),
)
def toggle_grade_dropdown(toggle_value):
    return not ("on" in (toggle_value or []))


@app.callback(
    Output("chart_3", "figure"),
    Input("date_picker_3", "start_date"),
    Input("date_picker_3", "end_date"),
    Input("subgrade_toggle", "value"),
    Input("grade_for_subgrade", "value"),
)
def update_chart_3(start_date, end_date, toggle_value, grade_value):
    subgrade_mode = "on" in (toggle_value or [])
    return plot_grade_or_subgrade_bar(df, start_date, end_date, subgrade_mode=subgrade_mode, selected_grade=grade_value)


@app.callback(
    Output("chart_4", "figure"),
    Input("date_picker_4", "start_date"),
    Input("date_picker_4", "end_date"),
)
def update_chart_4(start_date, end_date):
    return plot_sunburst_grade_subgrade(df, start_date, end_date)


@app.callback(
    Output("chart_5", "figure"),
    Input("date_picker_5", "start_date"),
    Input("date_picker_5", "end_date"),
    Input("var_dropdown", "value"),
)
def update_chart_5(start_date, end_date, variable):
    return plot_horizontal_category_count(df, start_date, end_date, variable=variable, top_n=20)
