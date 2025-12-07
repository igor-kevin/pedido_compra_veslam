import pandas as pd
import pdfplumber
from werkzeug.datastructures import FileStorage


def to_final_df_tim(tabela_pdf: FileStorage) -> pd.DataFrame:
    '''
    Extrai tabelas de um arquivo PDF e retorna um DataFrame tratado.
    Usa a biblioteca pdfplumber para extrair tabelas de todas as páginas do PDF.

    Args:
        tabela_pdf (FileStorage): O arquivo PDF enviado via Flask.

    Returns:
        pd.DataFrame: O DataFrame final com os dados extraídos e tratados.
    '''
    print('testano tim xd')
    full_data = []
    try:
        with pdfplumber.open(tabela_pdf) as pdf:
            for page in pdf.pages:
                table = page.extract_table()
                if table:
                    full_data.extend(table)

    except Exception as e:
        print(f"Ocorreu um erro: {e}")

    df = pd.DataFrame(full_data[1:], columns=['codigo', 'descricao',
                                              'referencia', 'preco'])
    df = arruma_colunas_tim(df)
    print('kbo to final df tim')
    return df


def arruma_colunas_tim(df: pd.DataFrame) -> pd.DataFrame:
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
    df['preco'] = df['preco'].str.replace(' ', '', regex=False)
    df['preco'] = df['preco'].str.replace(',', '.', regex=False)
    df['preco'] = pd.to_numeric(df['preco'], errors='coerce')
    df['codigo'] = df['codigo'].str.replace(' ', '', regex=False)
    df['codigo'] = pd.to_numeric(df['codigo'], errors='coerce')
    return df
