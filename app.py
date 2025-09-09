from flask import Flask, render_template, request, redirect, url_for, Response, send_file
import pandas as pd
from precostabela import pdf_to_final_df
from comparar_dfs import comparador_codigo, ajuste_para_csv_saida
from datetime import datetime
import os

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('pedidos.html')

@app.route('/upload', methods=['POST'])
def upload_files():
    # 1. Verificamos se o método da requisição é POST
    if request.method == 'POST':
        # 2. Acessamos os arquivos enviados pelo formulário
        # O nome ('tabela_veslam') deve ser o mesmo do atributo 'name' no HTML
        pdf_file = request.files.get('tabela_veslam')
        excel_file = request.files.get('codigos_pedido')
        print(pdf_file)
        # 3. Verificamos se os arquivos realmente existem
        if not pdf_file or not excel_file:
            return "Erro: Faltando um ou mais arquivos.", 400

        # --- PROCESSAMENTO EM MEMÓRIA (SEM SALVAR) ---
        # Aqui é a mágica. Em vez de usar file.save(), lemos o conteúdo
        # diretamente para as bibliotecas.

        try:
            # 4. Para o arquivo Excel:
            # O pandas pode ler o objeto de arquivo diretamente.
            df = pd.read_excel(excel_file)

            # Para Demonstração: vamos apenas exibir as primeiras 5 linhas e os nomes das colunas
            print("### Processando Arquivo Excel ###")
            print("Colunas encontradas:", df.columns.tolist())
            print("Primeiras 5 linhas:")
            print(df.head())
            

            # Para ler os pdfs agora
            print("### Processando Arquivo PDF agora  ###")
            print('pdf_file:', pdf_file)
            df_pdf = pdf_to_final_df(pdf_file)
            
            # Comparar os dois dataframes
            print("### Comparando os dois DataFrames ###")
            df_meio = comparador_codigo(df, df_pdf)
            print(df_meio.head())

            # TODO -> falta arrumar o dataframe para o excel que queremos, e depois gerar o excel para download
            # O dataframe final terá o seguinte formato:
            # Codigo | Descricao | qtd | preco3 | total (em formato '= ')
            df_saida = ajuste_para_csv_saida(df_meio)
            print("DataFrame final para o Excel:")
            print(df_saida.head())

            data_hoje = datetime.now().date().strftime("%d.%m.%Y")
            nome_arquivo = f'PEDIDO VESLAM {data_hoje}.xlsx'
            df_saida.to_excel(nome_arquivo, index=False)
            return send_file(nome_arquivo, as_attachment=True, download_name=nome_arquivo)
            # return f"Arquivos recebidos com sucesso!<br>O Excel tem {len(df)} linhas, sendo o começo assim:  <br> {df.head().to_html()}, <br> e o PDF foi processado:{df_pdf.head(5).to_html()} "

        except Exception as e:
            
            return f"Ocorreu um erro ao processar os arquivos: {e}", 500

    # Se alguém tentar acessar /upload via GET, redirecionamos para a página inicial
    return redirect(url_for('index'))


if __name__ == '__main__':
    # O Railway fornecerá a porta via variável de ambiente PORT
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=False) # debug=False é importante para produção