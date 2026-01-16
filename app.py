import dash
from dash import dcc, html, Output, Input
import dash_bootstrap_components as dbc
import plotly.express as px
import pandas as pd

# --- 1. CONFIGURACIÓN Y ESTILO ---
# Usamos el tema 'LITERA' para un look limpio y corporativo, y Font Awesome para íconos si quisieras
external_stylesheets = [
    dbc.themes.LITERA, 
    "https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;700&display=swap"
]

app = dash.Dash(__name__, external_stylesheets=external_stylesheets,
                meta_tags=[{'name': 'viewport', 'content': 'width=device-width, initial_scale=1.0'}])

server = app.server

# --- 2. CONEXIÓN A GOOGLE SHEETS ---
# Pega aquí el enlace CSV que obtuviste de Google Sheets
# Este es un enlace de ejemplo, REEMPLÁZALO con el tuyo:
# SHEET_ID = '12LdC9uG-jQ2D2a8yA0y1XzE7jM4vK4xXzY5aB6cD7eF' # ID Ficticio
# SHEET_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vR3.../pub?output=csv" 

# Si no tienes uno a mano, descomenta la linea de abajo para usar datos de prueba online:
DATA_URL = "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/tips.csv"

def load_data():
    try:
        # Leemos directo de la URL
        df = pd.read_csv(DATA_URL) 
        
        # --- LIMPIEZA DE DATOS (ADAPTA ESTO A TUS COLUMNAS REALES) ---
        # Simularemos que 'total_bill' son Ventas y 'day' es Región para el ejemplo
        df = df.rename(columns={'total_bill': 'Ventas', 'day': 'Región', 'sex': 'Producto'})
        return df
    except Exception as e:
        print(f"Error al cargar datos: {e}")
        return pd.DataFrame()

# --- 3. COMPONENTES DE DISEÑO (TARJETAS) ---
def create_card(title, value, color_class="text-primary"):
    return dbc.Card(
        dbc.CardBody([
            html.H6(title, className="card-subtitle text-muted mb-2 text-uppercase font-weight-bold"),
            html.H2(value, className=f"card-title {color_class}")
        ]),
        className="shadow-sm border-0 mb-4", # shadow-sm da el efecto de elevación elegante
    )

# --- 4. LAYOUT (DISEÑO) ---
app.layout = dbc.Container([
    
    # Encabezado con estilo
    dbc.Row([
        dbc.Col([
            html.H1("Dashboard Comercial", className="display-5 fw-bold"),
            html.P("Reporte de rendimiento en tiempo real conectado a Google Sheets", className="lead text-muted"),
            html.Xr()
        ], width=12, className="my-4")
    ]),

    # Contenedor principal de filtros y KPIs
    dbc.Row([
        # Columna Izquierda: Filtros
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Filtros", className="card-title mb-3"),
                    html.Label("Seleccionar Región"),
                    dcc.Dropdown(
                        id='region-filter',
                        clearable=False,
                        className="mb-3"
                    ),
                    html.Label("Tipo de Producto"),
                     dcc.Dropdown(
                        id='product-filter',
                        multi=True,
                        className="mb-3"
                    ),
                ])
            ], className="shadow-sm border-0 bg-light") # Fondo gris claro para diferenciar
        ], width=12, md=3),

        # Columna Derecha: Gráficos y KPIs
        dbc.Col([
            # Fila de KPIs
            dbc.Row([
                dbc.Col(id='kpi-1-container', width=12, sm=4),
                dbc.Col(id='kpi-2-container', width=12, sm=4),
                dbc.Col(id='kpi-3-container', width=12, sm=4),
            ]),
            
            # Gráfico Principal
            dbc.Card([
                dbc.CardBody([
                    html.H5("Tendencia de Ventas", className="card-title"),
                    dcc.Graph(id='main-chart', config={'displayModeBar': False})
                ])
            ], className="shadow-sm border-0")
            
        ], width=12, md=9)
    ])

], fluid=True, className="bg-light vh-100 p-4") # Fondo general gris muy suave

# --- 5. CALLBACKS ---
@app.callback(
    [Output('region-filter', 'options'),
     Output('region-filter', 'value'),
     Output('product-filter', 'options'),
     Output('product-filter', 'value')],
    [Input('main-chart', 'figure')] # Dummy input para cargar al inicio
)
def init_filters(_):
    df = load_data()
    regions = [{'label': i, 'value': i} for i in df['Región'].unique()]
    products = [{'label': i, 'value': i} for i in df['Producto'].unique()]
    return regions, regions[0]['value'], products, [p['value'] for p in products]

@app.callback(
    [Output('kpi-1-container', 'children'),
     Output('kpi-2-container', 'children'),
     Output('kpi-3-container', 'children'),
     Output('main-chart', 'figure')],
    [Input('region-filter', 'value'),
     Input('product-filter', 'value')]
)
def update_metrics(selected_region, selected_products):
    df = load_data()
    
    # Filtrado
    if not selected_products: # Si no hay selección, mostrar todo
        filtered_df = df[df['Región'] == selected_region]
    else:
        filtered_df = df[
            (df['Región'] == selected_region) & 
            (df['Producto'].isin(selected_products))
        ]

    # Cálculos
    sales = filtered_df['Ventas'].sum()
    count = filtered_df['Ventas'].count()
    avg = filtered_df['Ventas'].mean()

    # Creación de Tarjetas
    card1 = create_card("Ventas Totales", f"${sales:,.0f}", "text-primary")
    card2 = create_card("Transacciones", f"{count}", "text-dark")
    card3 = create_card("Promedio / Venta", f"${avg:.2f}", "text-success")

    # Gráfico (Diseño limpio)
    fig = px.bar(
        filtered_df, x="Producto", y="Ventas", color="Producto",
        template="simple_white", # Tema minimalista de Plotly
        color_discrete_sequence=px.colors.qualitative.Prism
    )
    fig.update_layout(
        margin=dict(l=0, r=0, t=20, b=0),
        paper_bgcolor='rgba(0,0,0,0)', # Transparente
        plot_bgcolor='rgba(0,0,0,0)'
    )

    return card1, card2, card3, fig

if __name__ == '__main__':
    app.run_server(debug=True)
