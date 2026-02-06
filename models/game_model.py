import chess.pgn
import pandas as pd
import io

# PLAYER_NAME = "Erigaisi,Arjun"
# PGN_FILE = "twic1622.pgn"
# OUTPUT_CSV = "erigaisi_games.csv"

def process_pgn_data(pgn_content, player_name):
    """
    Lê um arquivo PGN, filtra as partidas do jogador especificado e extrai dados.
    """
    games_data = []
    
    try:
        pgn = io.StringIO(pgn_content)
        while True:
                # Lê a próxima partida
                game = chess.pgn.read_game(pgn)
                if game is None:
                    break  # Fim do arquivo
                
                headers = game.headers
                white = headers.get("White", "")
                black = headers.get("Black", "")
                
                # Verifica se o jogador está na partida
                if player_name in white or player_name in black:
                    
                    # Extrai informações básicas
                    result_raw = headers.get("Result", "1/2-1/2")
                    eco = headers.get("ECO", "N/A")
                    opening_name = headers.get("Opening", "Desconhecida")
                    
                    # Determina a cor e o resultado do jogador
                    if player_name in white:
                        player_color = "White"
                        opponent = black
                        if result_raw == "1-0":
                            result = "Win"
                        elif result_raw == "0-1":
                            result = "Loss"
                        else:
                            result = "Draw"
                    else: # player_name in black
                        player_color = "Black"
                        opponent = white
                        if result_raw == "0-1":
                            result = "Win"
                        elif result_raw == "1-0":
                            result = "Loss"
                        else:
                            result = "Draw"
                            
                    # Adiciona os dados à lista
                    games_data.append({
                        "Event": headers.get("Event", "N/A"),
                        "Site": headers.get("Site", "N/A"),
                        "Date": headers.get("Date", "N/A"),
                        "Round": headers.get("Round", "N/A"),
                        "PlayerColor": player_color,
                        "Opponent": opponent,
                        "Result": result,
                        "ECO": eco,
                        "OpeningName": opening_name,
                        "FullPGN": str(game) # Salva o PGN completo para referência
                    })
                    
    except Exception as e:
        print(f"Ocorreu um erro durante o processamento do PGN: {e}")
        return None

    return games_data


