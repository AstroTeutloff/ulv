"""
Configuration functions of the application.

@author: Felix Teutloff
@date: 04-2026
@version: 0.1
"""

from pandas import DataFrame
from dash import Dash, html, dcc, callback, Output, Input
import plotly.express as px
import numpy as np


# App layout
def create_app(df: DataFrame, id_column: str) -> Dash:
    """
    Creates the visualisation Dash application.

    Parameters:
    -----------

        df: DataFrame; Dataframe of to-visualise data.
        id_column: str; Column name which will be used for the identifiers and
            to-clipboard area.

    Returns:
    --------

        Dash; The created app.
    """

    # Do this to prevent weird crashes due to non-numeric columns.
    # numeric_df = df.select_dtypes(include="number")

    numeric_df = df

    app = Dash()
    app.layout = __prepare_app_layout(
        [col for col in numeric_df.columns], id_column)
    __create_click_callback(app, df[id_column].name)
    __create_fig_update_callback(df, id_column)

    return app


def __prepare_app_layout(columnlist: list[str], id_column: str) -> html.Div:
    """
    Creates the application layout. Top input area, center figure area and
    bottom to-clipboard area.

    Parameters:
    -----------

        columnlist: list[str]; List of available column names available for
            visualisation.
        id_column: str; Column name which will be used for the identifiers and
            to-clipboard area.

    Returns:
    --------

        html.Div; A html website layout
    """
    return html.Div(
        [
            html.Div(
                [
                    # X-Axis controls
                    html.Div(
                        __create_axis_control_widget(
                            "X-Axis", "xaxis-column", "xaxis-log-invert", columnlist
                        ),
                        style={"width": "30%", "display": "inline-block"},
                    ),
                    # Y-Axis controls
                    html.Div(
                        __create_axis_control_widget(
                            "Y-Axis", "yaxis-column", "yaxis-log-invert", columnlist
                        ),
                        style={
                            "width": "30%",
                            "float": "center",
                            "display": "inline-block",
                        },
                    ),
                    # Colorbar controls
                    html.Div(
                        __create_axis_control_widget(
                            "Colour-Axis",
                            "coloraxis-column",
                            "coloraxis-log-invert",
                            columnlist,
                        ),
                        style={
                            "width": "30%",
                            "float": "right",
                            "display": "inline-block",
                        },
                    ),
                ]
            ),
            # Figure
            dcc.Graph(
                id="figure-graphic",
                figure={
                    "layout": {
                        "autosize": True,
                    }
                },
                style={"width": "100vw", "height": "75vh"},
            ),
            # Copyable field for IDs.
            html.Div(
                [html.H4("Click on a point to reveal its ID.")],
                id="copyable-idfield",
                style={
                    "float": "center",
                    "display": "flex",
                    "flexDirection": "row",
                },
            ),
        ]
    )


def __create_axis_control_widget(
    title: str, axis_id: str, axis_log_invert_id: str, columns: list[str]
) -> list:
    """
    Helper function to create the column select widget.

    Parameters:
    -----------

        title: str; H4 style title above the widget
        axis_id: str; identifier in which the column choice is stored
        axis_log_invert_id: str; identifier in which the axis options are
            stored
        columns: list[str] list of columns to be available for selcting in
            dropdown menu

    Returns:
    --------

        list[htmlcomponents]; List of html components that make up the widget
    """
    return [
        html.H4(title),
        dcc.Dropdown(
            columns,
            id=axis_id,
        ),
        dcc.Checklist(
            options=[
                {"label": "log", "value": "logscale"},
                {"label": "invert", "value": "invert"},
            ],
            value=[],
            id=axis_log_invert_id,
            inline=True,
        ),
    ]


def __create_click_callback(app: Dash, copyfield_name: str) -> None:
    """
    Adds the application callback for clicking on a datapoint to make its' id
    copyable.

    Parameters:
    -----------

        app: Dash; the dash app
        copyfield_name: str; Name that is written before the ID for the copy-field.
    """

    @app.callback(
        Output("copyable-idfield", "children"),
        Input("figure-graphic", "clickData"),
        prevent_initial_call=True,
    )
    def move_clicked_point(clickData, copyfield_name=copyfield_name):
        clicked_id = clickData["points"][0]["hovertext"]
        print(clicked_id)
        # clicked_id = idlist[click_id].astype(str)
        return [
            html.Div(
                [
                    html.H4(copyfield_name + ":"),
                    html.H4(clicked_id, id="copy-id"),
                    dcc.Clipboard(
                        target_id="copy-id",
                    ),
                ],
                style={
                    "float": "left",
                    "display": "flex",
                    "overflow": "hidden",
                    "inline": True,
                },
            ),
        ]
        # return clicked_id


def __create_fig_update_callback(df: DataFrame, id_column: str) -> None:
    """
    Adds the callback for changing the figure when changing the selected column.

    Parameters:
    -----------

        df: DataFrame; The dataframe that is to be visualised.
        id_column: str; The column in which the Ids are stored.
    """

    @callback(
        Output("figure-graphic", "figure"),
        Input("xaxis-column", "value"),
        Input("yaxis-column", "value"),
        Input("coloraxis-column", "value"),
        Input("xaxis-log-invert", "value"),
        Input("yaxis-log-invert", "value"),
        Input("coloraxis-log-invert", "value"),
    )
    def update_graph(
        xaxis_column_name,
        yaxis_column_name,
        coloraxis_column_name,
        xaxis_type,
        yaxis_type,
        coloraxis_log_invert,
        idlist=df[id_column],
    ):
        if xaxis_column_name is None and yaxis_column_name is None:
            return

        # Because you can't just give the colormapping a logscale apparently.
        if "logscale" in coloraxis_log_invert:
            colormapfunc = np.log10
        else:

            def colormapfunc(x):
                return x  # This is the identity funcion.

        color = (
            df[coloraxis_column_name].map(colormapfunc)
            if coloraxis_column_name is not None
            else None
        )

        fig = None

        if xaxis_column_name is None:
            y = df[yaxis_column_name]
            fig = px.histogram(df, y=yaxis_column_name,
                               orientation="h", color=color)
        elif yaxis_column_name is None:
            fig = px.histogram(df, x=xaxis_column_name, color=color)
        else:
            x = df[xaxis_column_name]
            y = df[yaxis_column_name]

            fig = px.scatter(
                x=x,
                y=y,
                color=color,
                hover_name=idlist.astype(str),
            )

        fig.update_xaxes(
            title=xaxis_column_name,
            type="log" if "logscale" in xaxis_type else "linear",
            autorange="reversed" if "invert" in xaxis_type else True,
        )

        fig.update_yaxes(
            title=yaxis_column_name,
            type="log" if "logscale" in yaxis_type else "linear",
            autorange="reversed" if "invert" in yaxis_type else True,
        )

        fig.update_coloraxes(
            reversescale=True if "invert" in coloraxis_log_invert != [] else False,
            colorbar_title_text=coloraxis_column_name,
        )

        fig.layout.autosize = True
        return fig
