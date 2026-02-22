from dash import Dash, html, dcc, Input, Output
# from utils import *
from utils_go import *  # mainly consider utils_go's functions


df = pd.read_csv("Electric_Vehicle_Population_Data.csv")
df = df.drop(columns=['2020 Census Tract', 'Postal Code', 'Legislative District', 'DOL Vehicle ID', 'Electric Utility'],axis=1)

def create_layout():
    return html.Div(
        style={"backgroundColor": "black", "minHeight": "100vh", "padding": "18px"},
            children=[
    html.H1("Electric Vehicle Dashboard", style={"textAlign": "center", "color": "white", "fontSize": 40, "marginBottom": 18}),

    html.Div(
        children=[
            html.Div(
                children=[
                    html.Label("Electric Vehicle Type", style={"color": "white"}),
                    dcc.Dropdown(
                        id="ev_type_dropdown",
                        options=[{"label": v, "value": v} for v in df["Electric Vehicle Type"].unique()],
                        value=df["Electric Vehicle Type"].unique().tolist(),
                        multi=True
                    ),
                ],
                style={"width": "48%"}
            ),

            html.Div(
                children=[
                    html.Label("Model Year Range", style={"color": "white"}),
                    dcc.RangeSlider(
                        id="year_range",
                        min=df["Model Year"].min(),
                        max=df["Model Year"].max(),
                        value=[df["Model Year"].min(), df["Model Year"].max()],
                        marks={y: str(y) for y in range(df["Model Year"].min(), df["Model Year"].max()+1, 2)}
                    ),
                ],
                style={"width": "48%"}
            ),
        ],
        style={
            "display": "flex",
            "justifyContent": "space-between",
            "marginBottom": "20px"
        }
    ),

    # html.Div([
    #     dcc.Graph(id="plot1", style={"width": "50%"}),
    #     dcc.Graph(id="plot8", style={"width": "50%"})
    # ], style={"display": "flex"}),
    dcc.Graph(id="plot1"),
    dcc.Graph(id="plot2"),
    dcc.Graph(id="plot3"),

    html.Div([
        dcc.Graph(id="plot4", style={"width": "40%"}),
        dcc.Graph(id="plot5", style={"width": "60%"})
    ], style={"display": "flex"}),

    dcc.Graph(id="plot6"),
    dcc.Graph(id="plot8"),
    dcc.Graph(id="plot7"),
            ]

)


app = Dash(__name__)
app.layout = create_layout()


def filter_df(ev_types, years):
    return df[
        (df["Electric Vehicle Type"].isin(ev_types)) &
        (df["Model Year"] >= years[0]) &
        (df["Model Year"] <= years[1])
    ]


@app.callback(
    Output("plot1", "figure"),
    Input("ev_type_dropdown", "value"),
    Input("year_range", "value")
)
def update_1(ev, yr):
    return plot_1(filter_df(ev, yr))

@app.callback(
    Output("plot2", "figure"),
    Input("ev_type_dropdown", "value"),
    Input("year_range", "value")
)
def update_2(ev, yr):
    return plot_2(filter_df(ev, yr))

@app.callback(
    Output("plot3", "figure"),
    Input("ev_type_dropdown", "value"),
    Input("year_range", "value")
)
def update_3(ev, yr):
    return plot_3(filter_df(ev, yr))

@app.callback(
    Output("plot4", "figure"),
    Input("ev_type_dropdown", "value"),
    Input("year_range", "value")
)
def update_4(ev, yr):
    return plot_4(filter_df(ev, yr))

@app.callback(
    Output("plot5", "figure"),
    Input("ev_type_dropdown", "value"),
    Input("year_range", "value")
)
def update_5(ev, yr):
    return plot_5(filter_df(ev, yr))

@app.callback(
    Output("plot6", "figure"),
    Input("ev_type_dropdown", "value"),
    Input("year_range", "value")
)
def update_6(ev, yr):
    return plot_6(filter_df(ev, yr))

@app.callback(
    Output("plot7", "figure"),
    Input("ev_type_dropdown", "value"),
    Input("year_range", "value")
)
def update_7(ev, yr):
    return plot_7(filter_df(ev, yr))

@app.callback(
    Output("plot8", "figure"),
    Input("ev_type_dropdown", "value"),
    Input("year_range", "value")
)
def update_8(ev, yr):
    return plot_8(filter_df(ev, yr))