# Chess Analyzer

Este projeto refatora um sistema de análise de performance de jogadores de xadrez, substituindo a dependência de planilhas manuais por um pipeline automatizado de coleta de dados via *scraping* e APIs, seguido por Análise Exploratória de Dados (EDA) e Machine Learning (ML).

## Funcionalidades

*   **Coleta de Dados da FIDE:** Obtém o ID FIDE e dados básicos do jogador (nome, federação, ratings) via *scraping* do site oficial da FIDE.
*   **Coleta de Partidas:** Utiliza as APIs públicas do Chess.com e Lichess para baixar todas as partidas (em formato PGN) de um jogador em um ano específico.
*   **Processamento de PGN:** Filtra as partidas e extrai metadados importantes (resultado, cor, abertura ECO, nome da abertura).
*   **Análise Exploratória de Dados (EDA):** Gera um resumo estatístico da performance do jogador (vitórias, derrotas, empates) e identifica as aberturas mais problemáticas.
*   **Análise de Machine Learning (ML):** Aplica um modelo de Regressão Logística para identificar as aberturas e cores que mais influenciam a probabilidade de derrota do jogador.

## Configuração e Instalação

O projeto requer Python 3.x e as seguintes bibliotecas:

```bash
# Instalação das dependências
sudo pip3 install pandas scikit-learn requests beautifulsoup4 python-chess matplotlib seaborn
```

## Uso

O script principal (`main.py`) é executado via linha de comando, aceitando o nome do jogador, o ID FIDE (opcional) e o ano de análise.

**Observação Importante:** O *scraping* da FIDE por nome é sensível a formatação ("Sobrenome, Nome"). Além disso, o script **assume** que os usernames do Chess.com e Lichess são fornecidos ou conhecidos (no exemplo, usamos `magnuscarlsen` e `DrNykterstein`). Para um jogador diferente, você precisará editar as variáveis `chesscom_username` e `lichess_username` dentro de `main.py`.

### Exemplo de Execução

Para analisar as partidas de Magnus Carlsen no ano de 2023:

```bash
python3 chess_analyzer/main.py --player_name "Carlsen, Magnus" --fide_id 1503014 --year 2023
```
