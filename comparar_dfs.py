import pandas as pd

def comparador_codigo(excel_pedido: pd.DataFrame, tabela_precos: pd.DataFrame) -> pd.DataFrame:
    '''
    Compara dois DataFrames com base em uma chave comum (codigo) e retorna um DataFrame
    que é o resultado do inner join entre os dois.

    Args:
        excel_pedido (pd.DataFrame): O primeiro DataFrame a ser comparado. (Excel )
        tabela_precos (pd.DataFrame): O segundo DataFrame a ser comparado.

    Returns:
        pd.DataFrame: Um DataFrame formado a partir dos dois dataframes de entrada.
    '''
    # Verifica se a coluna 'codigo' existe em ambos os DataFrames
    if 'codigo' not in excel_pedido.columns or 'codigo' not in tabela_precos.columns:
        raise ValueError("A coluna 'codigo' deve estar presente em ambos os DataFrames.")
    tabela_precos['codigo'] = pd.to_numeric(tabela_precos['codigo'])
    print('######### tabela pedido abaixo #########')
    print(excel_pedido.loc[excel_pedido['codigo']>1000])
    print('######### tabela precos abaixo #########')
    print(tabela_precos['codigo'].dtype, '  -- TYPE')
    print(tabela_precos['codigo'].head())
    print(tabela_precos.loc[tabela_precos['codigo']>1000])

    df_filtrado = pd.merge(excel_pedido, tabela_precos, on='codigo', how='inner')
    return df_filtrado

def ajuste_para_csv_saida(tudo: pd.DataFrame) -> pd.DataFrame:
    '''
        Retorna o dataframe com as colunas: codigo, descricao, qtd, preco, total.
        qtd, preco e total são numeros, sendo preco e total float e qtd int.

            Args:
            tudo (pd.DataFrame) :

            Return:
            pd.DataFrame
            O dataframe formatado e pronto para conversão para excel.
    '''

    pedido_saida = pd.DataFrame()
    print(pedido_saida)
    pedido_saida['codigo'] = tudo['codigo']
    pedido_saida['descricao'] = tudo['descricao']
    pedido_saida['qtd'] = tudo['qtd'].astype(int)
    pedido_saida['preco'] = tudo['preco3'].astype(float)
    for row in range(pedido_saida.shape[0]):
        pedido_saida.loc[row, "total"] = '=C'+str(row+2)+'*D'+str(row+2)

    return pedido_saida
