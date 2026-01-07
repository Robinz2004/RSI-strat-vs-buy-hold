import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Récupérer les données de BTC-USD
def get_btc_recent_data():
    btc = yf.Ticker('BTC-USD')
    df = btc.history(period='2y', interval='1d')  # Dernières 2 années, intervalle de 1 jour
    # Calculer les moyennes mobiles (EMA)
    df['EMA_10'] = df['Close'].ewm(span=10, adjust=False).mean()
    df['EMA_20'] = df['Close'].ewm(span=20, adjust=False).mean()
    
    # Calcul du RSI
    delta = df['Close'].diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(window=14).mean()
    avg_loss = loss.rolling(window=14).mean()
    rs = avg_gain / avg_loss
    df['RSI'] = 100 - (100 / (1 + rs))

    return df

# Fonction pour calculer la performance de la stratégie Buy and Hold
def buy_and_hold(df, initial_investment=100):
    # Acheter BTC au début et ne plus rien toucher
    performance = initial_investment * (df['Close'] / df['Close'].iloc[0])
    return performance

# Fonction pour calculer la performance de la stratégie RSI
def rsi_strategy(df, initial_investment=100):
    cash = initial_investment  # Montant initial en cash
    btc_owned = 0  # Au départ, pas de BTC acheté
    performance = []
    invested = False  # Si un investissement a été effectué

    for i in range(1, len(df)):
        # Acheter lorsque RSI < 30
        if df['RSI'][i] < 30 and not invested:
            btc_owned = cash / df['Close'][i]  # Acheter du BTC avec l'argent disponible
            cash = 0  # Vider la caisse
            invested = True  # Marquer comme investi
        # Vendre lorsque RSI > 70
        elif df['RSI'][i] > 70 and invested:
            cash = btc_owned * df['Close'][i]  # Vendre le BTC pour de l'USD
            btc_owned = 0  # Ne plus posséder de BTC
            invested = False  # Marquer comme non investi
        # Mettre à jour la performance
        performance.append(btc_owned * df['Close'][i] + cash)
    
    # Assurer que la dernière ligne a la performance finale
    if invested:
        performance.append(btc_owned * df['Close'].iloc[-1] + cash)  # Si on a encore du BTC à la fin

    return performance

# Visualisation interactive avec RSI et comparaisons des performances
def visualize_comparison(df, buy_and_hold_performance, rsi_performance, title="BTC-USD Candlestick Chart with RSI"):
    # Créer les subplots : 3 lignes, 1 colonne
    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.1,
        subplot_titles=('BTC-USD Price with Moving Averages', 'RSI (14)', 'Performance Comparison'),
        row_width=[0.7, 0.3, 0.4]  # Le graphique de prix prend 70%, RSI prend 30%, et performance 40%
    )
    
    # Ajouter le graphique en chandelier dans le premier subplot
    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df['Open'],
        high=df['High'],
        low=df['Low'],
        close=df['Close'],
        name='BTC-USD',
        increasing_line_color='green',  # Couleur des bougies haussières
        decreasing_line_color='red'  # Couleur des bougies baissières
    ), row=1, col=1)
    
    # Ajouter la ligne EMA 10
    fig.add_trace(go.Scatter(
        x=df.index,
        y=df['EMA_10'],
        mode='lines',
        name='EMA 10',
        line=dict(color='blue', width=2)
    ), row=1, col=1)
    
    # Ajouter la ligne EMA 20
    fig.add_trace(go.Scatter(
        x=df.index,
        y=df['EMA_20'],
        mode='lines',
        name='EMA 20',
        line=dict(color='orange', width=2)
    ), row=1, col=1)
    
    # Ajouter le RSI dans le deuxième subplot
    fig.add_trace(go.Scatter(
        x=df.index,
        y=df['RSI'],
        mode='lines',
        name='RSI',
        line=dict(color='purple', width=2)
    ), row=2, col=1)
    
    # Ajouter les lignes de référence pour le RSI
    fig.add_hline(y=70, line_dash="dash", line_color="red", 
                  annotation_text="Overbought (70)", row=2, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="green", 
                  annotation_text="Oversold (30)", row=2, col=1)
    fig.add_hline(y=50, line_dash="dot", line_color="gray", 
                  annotation_text="Midline (50)", row=2, col=1)
    
    # Ajouter le graphique des performances dans le troisième subplot
    fig.add_trace(go.Scatter(
        x=df.index,
        y=buy_and_hold_performance,
        mode='lines',
        name='Buy and Hold',
        line=dict(color='blue', width=2)
    ), row=3, col=1)
    
    fig.add_trace(go.Scatter(
        x=df.index,
        y=rsi_performance,
        mode='lines',
        name='RSI Strategy',
        line=dict(color='orange', width=2)
    ), row=3, col=1)
    
    # Mettre à jour la disposition avec des améliorations visuelles
    fig.update_layout(
        title=title,
        xaxis_rangeslider_visible=False,  # Désactive la barre de défilement en bas
        height=1000,  # Ajuste la hauteur du graphique
        showlegend=True,  # Affiche la légende
        title_x=0.5,  # Centrer le titre
        font=dict(family="Arial, sans-serif", size=12, color="black"),
        xaxis=dict(showgrid=True, gridwidth=1, gridcolor='gray'),  # Ajoute les grilles
        yaxis=dict(showgrid=True, gridwidth=1, gridcolor='gray'),  # Ajoute les grilles
        plot_bgcolor='white',  # Fond blanc pour le graphique
    )
    
    # Mettre à jour les axes y pour le RSI et la performance
    fig.update_yaxes(title_text="Price", row=1, col=1)
    fig.update_yaxes(title_text="RSI", range=[0, 100], row=2, col=1)
    fig.update_yaxes(title_text="Performance (USD)", row=3, col=1)
    fig.update_xaxes(title_text="Date", row=3, col=1)
    
    # Ajout d'un outil de survol (hover tooltips) pour chaque point
    fig.update_traces(
        hoverinfo='x+y+name',  # Affiche date, valeur et nom de la courbe
        hoverlabel=dict(bgcolor="white", font_size=12, font_family="Rockwell")
    )

    fig.show()

# Exécution du code
df = get_btc_recent_data()

# Calculer la performance des stratégies
buy_and_hold_performance = buy_and_hold(df)
rsi_performance = rsi_strategy(df)

# Visualiser la comparaison des stratégies
visualize_comparison(df, buy_and_hold_performance, rsi_performance, title="BTC-USD Comparison: Buy & Hold vs RSI Strategy")

# Afficher les performances en pourcentage
print(f"Performance Buy and Hold: ${buy_and_hold_performance[-1]:.2f}")
print(f"Performance RSI Strategy: ${rsi_performance[-1]:.2f}")
print(f"Performance Difference: {((rsi_performance[-1] - buy_and_hold_performance[-1]) / buy_and_hold_performance[-1]) * 100:.2f}%")
