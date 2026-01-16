import dash
from dash import dcc, html, Output, Input
import dash_bootstrap_components as dbc
import plotly.express as px
import pandas as pd
import numpy as np

# --- 1. CONFIGURACIÓN Y DATOS ---

# Inicializamos la app con un tema Bootstrap (para que sea responsivo y bonito)
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.FLATLY],
                meta_tags=[{'name': 'viewport',
                            'content': 'width=device-width, initial_scale=1.0'}])

server = app.server # Necesario para el despliegue en Render

# Generación de Datos Ficticios (Igual que el ejemplo anterior)
np.random.seed(42)
df = pd.DataFrame({
    "Región": np.random.choice(["Norte", "Sur", "Este", "Oeste"], 100),
    "Ventas": np.random.randint(100, 1000, 100),
    "Producto": np.random.choice(["Laptop", "Mouse", "Teclado", "Monitor"], 100),
    "Margen": np.random.uniform(0.1, 0.4, 100)
})

# --- 2. DISEÑO VISUAL (LAYOUT) ---
# Usamos el sistema de filas (Rows) y columnas (Cols) de Bootstrap para la responsividad

app.layout = dbc.Container([
    # Encabezado
    dbc.Row([
        dbc.Col(html.H1("Monitor de Ventas", className="text-center text-primary mb-4"), width=12)
    ]),

    # Selector (Filtro)
    dbc.Row([
        dbc.Col([
            html.Label("Selecciona Región:"),
            dcc.Dropdown(
                id='region-dropdown',
                options=[{'label': i, 'value': i} for i in df['Región'].unique()],
                value='Norte', # Valor por defecto
                clearable=False
            ),
        ], width={"size": 6, "offset": 3}, className="mb-4") # Centrado en pantallas grandes
    ]),

    # Tarjetas de KPIs (Metrics)
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("Ventas Totales", className="card-title"),
                    html.H2(id="kpi-ventas", className="text-success")
                ])
            ], className="text-center mb-2")
        ], width=12, md=6), # width=12 en móvil, md=6 en escritorio (50% ancho)
        
        dbc.Col([
             dbc.Card([
                dbc.CardBody([
                    html.H4("Ticket Promedio", className="card-title"),
                    html.H2(id="kpi-promedio", className="text-info")
                ])
            ], className="text-center mb-2")
        ], width=12, md=6),
    ], className="mb-4"),

    # Gráfico
    dbc.Row([
        dbc.Col([
            dcc.Graph(id='grafico-productos', config={'displayModeBar': False})
        ], width=12)
    ])

], fluid=True) # fluid=True usa todo el ancho disponible

# --- 3. LÓGICA DE INTERACCIÓN (CALLBACKS) ---
@app.callback(
    [Output('kpi-ventas', 'children'),
     Output('kpi-promedio', 'children'),
     Output('grafico-productos', 'figure')],
    [Input('region-dropdown', 'value')]
)
def update_dashboard(selected_region):
    # Filtrar datos
    filtered_df = df[df['Región'] == selected_region]
    
    # Calcular KPIs
    total_sales = f"${filtered_df['Ventas'].sum():,}"
    avg_ticket = f"${int(filtered_df['Ventas'].mean())}"
    
    # Crear Gráfico (Storytelling: Barras simples para comparar categorías)
    fig = px.bar(
        filtered_df, 
        x="Producto", 
        y="Ventas", 
        color="Producto",
        title=f"Ventas por Producto en {selected_region}",
        template="plotly_white"
    )
    fig.update_layout(showlegend=False, margin=dict(l=20, r=20, t=40, b=20))
    
    return total_sales, avg_ticket, fig

# --- 4. EJECUCIÓN LOCAL ---
if __name__ == '__main__':
    app.run_server(debug=True)
