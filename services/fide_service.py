import requests
from bs4 import BeautifulSoup
import re

FIDE_SEARCH_URL = "https://ratings.fide.com/search_result.phtml"
FIDE_PROFILE_URL = "https://ratings.fide.com/profile/"

def get_fide_data(player_name=None, fide_id=None):
    """
    Obtém dados básicos do jogador (nome, federação, ratings) via scraping da FIDE.
    Tenta buscar por ID FIDE primeiro, ou por nome se o ID não for fornecido.
    """
    if fide_id:
        data = _scrape_fide_profile(fide_id, player_name)
        if data:
            return data
    
    if player_name:
        fide_id = _search_fide_id_by_name(player_name)
        if fide_id:
            return _scrape_fide_profile(fide_id, player_name)
            
    return None

def _search_fide_id_by_name(player_name):
    """
    Busca o ID FIDE de um jogador pelo nome.
    """
    print(f"  -> Buscando ID FIDE para o nome: {player_name}... (Iniciando requisição POST)")
    
    try:
        response = requests.post(FIDE_SEARCH_URL, data={'search': player_name}, timeout=15)
        print(f"  -> Requisição POST para FIDE concluída. Status: {response.status_code}")
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # A busca retorna uma tabela de resultados. Procuramos pelo link do perfil.
        profile_link = soup.find('a', href=re.compile(r'profile/\d+'))
        
        if profile_link:
            # O link é algo como 'profile/1503014'
            match = re.search(r'profile/(\d+)', profile_link['href'])
            if match:
                fide_id = match.group(1)
                print(f"  -> ID FIDE encontrado: {fide_id}")
                return fide_id
        
        print(f"  -> Aviso: Nenhuma correspondência exata encontrada para '{player_name}'.")
        return None
        
    except requests.exceptions.RequestException as e:
        print(f"  -> Erro de conexão ao buscar ID FIDE: {e}")
    except Exception as e:
        print(f"  -> Erro inesperado ao processar busca da FIDE: {e}")
        
    return None

def _scrape_fide_profile(fide_id, player_name="Nome Desconhecido"):
    """
    Faz scraping da página de perfil da FIDE para obter dados detalhados.
    """
    url = f"{FIDE_PROFILE_URL}{fide_id}"
    print(f"  -> Buscando dados da FIDE para ID: {fide_id}... (Iniciando requisição GET)")
    
    try:
        response = requests.get(url, timeout=15)
        print(f"  -> Requisição GET para FIDE concluída. Status: {response.status_code}")
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extrai o nome do jogador
        name_tag = soup.find('div', class_='profile-name')
        player_name = name_tag.text.strip() if name_tag else player_name
        
        # Extrai a federação e ano de nascimento
        fed = ""
        birth_year = ""
        
        # Tenta encontrar a Federação e o Ano de Nascimento
        details_list = soup.find_all('div', class_='profile-details-list-item')
        for item in details_list:
            label = item.find('div', class_='profile-details-list-item-label')
            value = item.find('div', class_='profile-details-list-item-value')
            if label and value:
                if 'Federation' in label.text:
                    fed = value.text.strip()
                elif 'Born' in label.text:
                    birth_year = value.text.strip()
                    match = re.search(r'(\d{4})', birth_year)
                    if match:
                        birth_year = match.group(1)
        
        # Extrai os ratings
        ratings = {
            'rating_std': 'N/A',
            'rating_rpd': 'N/A',
            'rating_blz': 'N/A'
        }
        rating_blocks = soup.find_all('div', class_='profile-rating-block')
        
        for block in rating_blocks:
            rating_type_element = block.find('div', class_='profile-rating-type')
            rating_value_element = block.find('div', class_='profile-rating-value')
            
            if rating_type_element and rating_value_element:
                rating_type = rating_type_element.text.strip().lower()
                rating_value = rating_value_element.text.strip()
                
                if 'standard' in rating_type:
                    ratings['rating_std'] = rating_value
                elif 'rapid' in rating_type:
                    ratings['rating_rpd'] = rating_value
                elif 'blitz' in rating_type:
                    ratings['rating_blz'] = rating_value
        
        return {
            'fide_id': fide_id,
            'name': player_name,
            'fed': fed,
            'birth_year': birth_year,
            **ratings,
            'chesscom_username': None,
            'lichess_username': None
        }
        
    except requests.exceptions.RequestException as e:
        print(f"  -> Erro de conexão ao buscar perfil da FIDE: {e}")
    except Exception as e:
        print(f"  -> Erro inesperado ao processar perfil da FIDE: {e}")
        
    return None


