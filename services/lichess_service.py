import requests
import time
from datetime import datetime

LICHESS_API_URL = "https://lichess.org/api/games/user/"

def get_lichess_games(username, year):
    """
    Obtém todas as partidas de um jogador do Lichess para um ano específico.
    Retorna uma lista de strings PGN.
    
    A API do Lichess permite filtrar por data usando 'since' e 'until' em milissegundos.
    """
    all_pgns = []
    
    # Define o início e o fim do ano em milissegundos
    start_of_year = datetime(year, 1, 1, 0, 0, 0)
    end_of_year = datetime(year + 1, 1, 1, 0, 0, 0)
    
    # Converte para milissegundos (timestamp * 1000)
    since_ms = int(start_of_year.timestamp() * 1000)
    until_ms = int(end_of_year.timestamp() * 1000)
    
    url = f"{LICHESS_API_URL}{username}"
    
    params = {
        "since": since_ms,
        "until": until_ms,
        "perfType": "blitz,rapid,classical", # Tipos de partidas mais comuns
        "pgnInHeader": "true", # Inclui PGN completo
        "clocks": "false",
        "opening": "true",
        "moves": "true",
        "literate": "false"
    }
    
    print(f"  -> Buscando partidas do Lichess para {username} em {year}...")
    print(f"  -> URL Lichess: {url}")
    print(f"  -> Parâmetros Lichess: {params}")
    
    try:
        # A API do Lichess retorna um stream de PGNs
        response = requests.get(url, params=params, stream=True, timeout=60)
        print(f"  -> Status da resposta Lichess: {response.status_code}")
        response.raise_for_status()
        
        # O conteúdo é um stream de PGNs separados por duas quebras de linha
        pgn_stream = response.text
        
        # Divide o stream em PGNs individuais
        # O Lichess usa \n\n para separar PGNs
        raw_pgns = pgn_stream.strip().split('\n\n\n')
        
        for raw_pgn in raw_pgns:
            if raw_pgn.strip():
                all_pgns.append(raw_pgn.strip())
        
    except requests.exceptions.RequestException as e:
        print(f"  -> Erro de conexão ao buscar partidas do Lichess: {e}")
    except Exception as e:
        print(f"  -> Erro inesperado ao processar dados do Lichess: {e}")
        
    print(f"  -> Total de partidas Lichess encontradas para {year}: {len(all_pgns)}")
    return all_pgns


