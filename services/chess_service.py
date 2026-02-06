# chess_analyzer/services/chess_service.py

import requests
import time
from datetime import datetime

CHESSCOM_API_URL = "https://api.chess.com/pub/player/"

def get_chesscom_games(username, year):
    """
    Obtém partidas (PGN) de um jogador do Chess.com para um ano específico
    usando a API de Arquivos de Jogos de Jogadores.
    
    Retorna uma lista de strings PGN.
    """
    all_pgns = []
    
    # A API de Arquivos de Jogos usa o formato /pub/player/{username}/games/{YYYY}/{MM}
    # Precisamos iterar por todos os meses do ano.
    
    print(f"  -> Buscando arquivos de jogos do Chess.com para {username} em {year}...")
    
    # 1. Obter a lista de arquivos de jogos disponíveis
    archives_url = f"{CHESSCOM_API_URL}{username}/games/archives"
    
    try:
        response = requests.get(archives_url, timeout=15)
        response.raise_for_status()
        archives = response.json().get('archives', [])
    except requests.exceptions.RequestException as e:
        print(f"  -> Erro ao obter lista de arquivos do Chess.com: {e}")
        return []

    # 2. Filtrar arquivos pelo ano
    target_archives = [
        url for url in archives if f"/{year}/" in url
    ]
    
    if not target_archives:
        print(f"  -> Aviso: Nenhum arquivo de jogos encontrado para {username} em {year}.")
        return []

    # 3. Baixar e processar cada arquivo
    for archive_url in target_archives:
        print(f"  -> Baixando arquivo: {archive_url.split('/')[-2:]}...")
        
        try:
            # A API retorna um JSON com uma lista de partidas (games)
            response = requests.get(archive_url, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            for game in data.get('games', []):
                # A API retorna o PGN completo no campo 'pgn'
                pgn = game.get('pgn')
                if pgn:
                    all_pgns.append(pgn)
            
            # Pausa para evitar exceder o limite de taxa da API
            time.sleep(1) 
            
        except requests.exceptions.RequestException as e:
            print(f"  -> Erro ao baixar arquivo {archive_url}: {e}")
        except Exception as e:
            print(f"  -> Erro inesperado ao processar dados do Chess.com: {e}")
            
    print(f"  -> Total de partidas Chess.com encontradas: {len(all_pgns)}")
    return all_pgns

if __name__ == "__main__":
    # Exemplo de uso com um jogador de teste
    test_username = "erik" # Erik é um username de teste comum
    test_year = 2023
    
    print(f"Iniciando teste para o Chess.com: {test_username} em {test_year}")
    pgns = get_chesscom_games(test_username, test_year)
    
    if pgns:
        print(f"\nPrimeiro PGN encontrado (exemplo):\n{pgns[0][:500]}...")
    else:
        print("\nNenhuma partida encontrada no teste.")
