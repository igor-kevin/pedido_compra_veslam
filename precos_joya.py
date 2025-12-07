import pandas as pd
import pdfplumber
from werkzeug.datastructures import FileStorage


def to_final_df_joya(tabela_pdf: FileStorage) -> pd.DataFrame:
    '''
    Extrai tabelas de um arquivo PDF e retorna um DataFrame tratado.
    Usa a biblioteca pdfplumber para extrair tabelas de todas as páginas do PDF.

    Args:
        tabela_pdf (FileStorage): O arquivo PDF enviado via Flask.

    Returns:
        pd.DataFrame: O DataFrame final com os dados extraídos e tratados.
    '''
    
    full_data = []
    try:
        with pdfplumber.open(tabela_pdf) as pdf:
            print('Lendo arquivo joya pdf')
            for page in pdf.pages:
                x0 = page.bbox[0]
                x1 = page.bbox[2]

                # COORDENADAS AJUSTADAS E PRECISAS:
                linhas_verticais = [
                    0,
                    50,      # Fim da coluna "Grupo"
                    90,     # Fim da coluna "Codigo"
                    340,     # Fim da coluna "Produto"
                    490,     # Fim da coluna "Preco Atacado"
                    x1     # Fim da coluna "Preco Atacado"
                ]

                table_settings = {
                    "vertical_strategy": "explicit",
                    "explicit_vertical_lines": linhas_verticais,
                    "horizontal_strategy": "text",
                }

                table = page.extract_table(table_settings)
                if table:
                    full_data.extend(table)

    except Exception as e:
        print(f"Ocorreu um erro: {e}")

    df = pd.DataFrame(full_data, columns=['categoria', 'codigo',
                                          'descricao', 'preco'])
    print('testando joya xd')
    print(df)
    # Limpa os códigos que são inválidos
    df_deletar = df.loc[df['codigo'] == '']
    df.drop(df_deletar.index, inplace=True)
    df = arruma_colunas_joya(df)
    print('Após arrumar o df fica assim:')
    print(df)

    return df


def arruma_colunas_joya(df: pd.DataFrame) -> pd.DataFrame:
    '''
    Limpa e converte as colunas de preço de string para numérico (float).

    Remove caracteres indesejados (*, ., ,) e converte as colunas 'preco' e 'codigo'
    para o tipo float e int respectivamente.

    Args:
        df (pd.DataFrame): O DataFrame de entrada contendo as colunas
        de preço como strings.

    Returns:
        pd.DataFrame:   O DataFrame com as colunas de preço convertidas para números.
    '''
    print('Entrei nas correções')
    df['preco'] = df['preco'].str.replace(' ', '', regex=False)
    print('Checkpoint 1')
    df['preco'] = df['preco'].str.replace(',', '.', regex=False)
    print('Checkpoint 2')
    df['preco'] = pd.to_numeric(df['preco'], errors='coerce')
    print('Checkpoint 3')
    df['codigo'] = df['codigo'].str.replace(' ', '', regex=False)
    print('Checkpoint 4')
    df['codigo'] = pd.to_numeric(df['codigo'], errors='coerce')
    print('Checkpoint 5')

    return df
