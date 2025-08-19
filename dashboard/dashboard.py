from dash import Dash, html, dcc
import plotly.express as px
import pandas as pd

def mount_dash(server, data_provider):
    app = Dash(__name__, server=server, url_base_pathname='/admin/dashboard/')
    df_users, df_events, df_bookings = data_provider()
    kpi = html.Div([
        html.Div([html.H3('Utilisateurs'), html.H1(len(df_users))], style={'padding':'1rem','border':'1px solid #eee','borderRadius':'16px'}),
        html.Div([html.H3('Événements'), html.H1(len(df_events))], style={'padding':'1rem','border':'1px solid #eee','borderRadius':'16px'}),
        html.Div([html.H3('Réservations'), html.H1(len(df_bookings))], style={'padding':'1rem','border':'1px solid #eee','borderRadius':'16px'}),
    ], style={'display':'grid','gridTemplateColumns':'repeat(3,1fr)','gap':'1rem'})
    fig_events = px.histogram(df_events, x='startsAt', nbins=20, title='Calendrier des événements')
    fig_book = px.histogram(df_bookings, x='createdAt', nbins=20, title='Réservations dans le temps')
    app.layout = html.Div([
        html.H1('Dashboard CultureRadar'),
        kpi,
        dcc.Graph(figure=fig_events),
        dcc.Graph(figure=fig_book),
    ], style={'maxWidth':'1100px','margin':'1rem auto'})
    return app.server
