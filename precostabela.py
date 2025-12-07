import pandas as pd
import pdfplumber
from werkzeug.datastructures import FileStorage


def pdf_to_final_df(tabela_veslam: FileStorage) -> pd.DataFrame:
    '''
    Extrai tabelas de um arquivo PDF e retorna um DataFrame tratado.
    Usa a biblioteca pdfplumber para extrair tabelas de todas as páginas do PDF.

    Args:
        tabela_veslam (FileStorage): O arquivo PDF enviado via Flask.

    Returns:
        pd.DataFrame: O DataFrame final com os dados extraídos e tratados.
    '''

    df_completo = pd.DataFrame()
    try:
        with pdfplumber.open(tabela_veslam) as pdf:
            for page in pdf.pages:

                # Procura código para limitar o bbox de pesquisa
                header_finder = page.search("Código")
                if not header_finder:
                    raise ValueError("Cabeçalho 'Código' não encontrado na página.")

                table_top = header_finder[0]['top'] - 5
                footer_finder = page.search("Itens listados")

                if footer_finder:
                    table_bottom = footer_finder[0]['top'] - 5
                else:
                    table_bottom = page.height

                linhas_verticais = [
                    0,
                    55,
                    350,
                    430,
                    480,
                    545,
                    page.width
                ]

                textos_das_colunas = []
                # Itera sobre os pares de linhas verticais para definir cada coluna
                for i in range(len(linhas_verticais) - 1):
                    # Define as bordas esquerda (x0) e direita (x1) da coluna atual
                    x0 = linhas_verticais[i]
                    x1 = linhas_verticais[i+1]

                    # AQUI ESTÁ A CORREÇÃO PRINCIPAL:
                    # Criamos a "caixa" da coluna usando os limites da tabela (table_top, table_bottom)
                    bbox_coluna = (x0, table_top, x1, table_bottom)

                    # Cortamos a coluna DIRETAMENTE da página original
                    coluna_recortada = page.crop(bbox_coluna)

                    # Extraímos o texto da coluna já limpa (sem cabeçalho/rodapé de página)
                    texto = coluna_recortada.extract_text()
                    textos_das_colunas.append(texto.split('\n') if texto else [])

                # Unir as linhas para reconstruir a tabela
                tabela_reconstruida = list(zip(*textos_das_colunas))

                if tabela_reconstruida:
                    df = pd.DataFrame(tabela_reconstruida[1:], columns=tabela_reconstruida[0])
                    df.columns = ['codigo', 'descricao', 'preco1', 'preco2', 'preco3', 'preco4']
                    # print(df)
                    df_completo = pd.concat([df_completo, df], ignore_index=True)
                else:
                    print("Não foi possível reconstruir a tabela.")

    except Exception as e:
        print(f"Ocorreu um erro: {e}")

    df_completo = arruma_precos(df_completo)
    # print("DataFrame final extraído do PDF:")
    # print(df_completo[53:58])
    return df_completo


def arruma_precos(df_completo: pd.DataFrame) -> pd.DataFrame:
    '''
    Limpa e converte as colunas de preço de string para numérico (float).

    Remove caracteres indesejados (*, ., ,) e converte as colunas 'preco1',
    'preco2', 'preco3' e 'preco4' para o tipo float. Mantém apenas as linhas
    onde a conversão da coluna foi bem-sucedida.

    Args:
        df_completo (pd.DataFrame): O DataFrame de entrada contendo as colunas
                                    de preço como strings.

    Returns:
        pd.DataFrame:   O DataFrame com as colunas de preço convertidas para float.
    '''
    # print("Antes de arrumar os preços:")
    # print(df_completo[53:58])

    colunas_preco = ['preco1', 'preco2', 'preco3', 'preco4']

    # correção das colunas de preço (remoção de *, troca de , por . etc)
    for col in colunas_preco:
        if col in df_completo.columns:
            df_completo[col] = (df_completo[col]
                                .astype(str)
                                .str.replace('*', '', regex=False)
                                .str.replace('.', '', regex=False)
                                .str.replace(',', '.', regex=False)
                                .str.strip())

    # Filtragem dos preços inválidos
    df_completo = df_completo[pd.to_numeric(df_completo['preco2'], errors='coerce').notnull()]

    for col in colunas_preco:
        if col in df_completo.columns: 
            df_completo[col] = pd.to_numeric(df_completo[col])

    # print("Depois de filtrar os preços inválidos:")
    # print(df_completo[53:58])

    return df_completo
