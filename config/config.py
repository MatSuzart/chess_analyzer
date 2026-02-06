# chess_analyzer/config/config.py

# ====================================================================
# CONFIGURAÇÃO DO JOGADOR E PERÍODO DE ANÁLISE
# ====================================================================

# Nome completo do jogador (usado para scraping da FIDE)
PLAYER_NAME = "Carlsen, Magnus"

# ID FIDE do jogador (opcional, mas recomendado para maior precisão)
FIDE_ID = "1503014"

# Ano para análise (ex: 2023)
ANALYSIS_YEAR = 2023

# ====================================================================
# CONFIGURAÇÃO DE FONTES DE DADOS ONLINE
# ====================================================================

# Username do Lichess (usado para coleta de partidas)
LICHESS_USERNAME = "DrNykterstein"

# Username do Chess.com (usado para coleta de partidas)
# Exemplo: "magnuscarlsen"
# Deixe como None ou "" se não quiser coletar do Chess.com
CHESSCOM_USERNAME = None 

# ====================================================================
# CONFIGURAÇÃO DE SAÍDA
# ====================================================================

# Nome do arquivo CSV de saída
OUTPUT_CSV_NAME = f"{PLAYER_NAME.replace(', ', '_').replace(' ', '_')}_{ANALYSIS_YEAR}_games.csv"
