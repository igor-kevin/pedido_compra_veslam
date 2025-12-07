from flask import Flask, render_template, request, redirect, url_for, Response, send_file
import pandas as pd
from precostabela import pdf_to_final_df
from comparar_dfs import comparador_codigo, ajuste_para_csv_saida_veslam, to_csv_out_tim, to_csv_out_joya
from precos_tim import to_final_df_tim
from precos_joya import to_final_df_joya
from datetime import datetime
import os
import threading
import webbrowser
from waitress import serve

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('pedidos.html')

@app.route('/upload', methods=['POST'])
def upload_files():
    # 1. Verificamos se o método da requisição é POST
    if request.method == 'POST':

        loja = request.form.get('loja_selecionada')
        # 2. Acessamos os arquivos enviados pelo formulário
        # O nome ('tabela_veslam') deve ser o mesmo do atributo 'name' no HTML
        pdf_file = request.files.get('tabela_pdf')
        excel_file = request.files.get('codigos_pedido')
        print(pdf_file)
        # 3. Verificamos se os arquivos realmente existem
        if not pdf_file or not excel_file:
            return "Erro: Faltando um ou mais arquivos.", 400

        try:
            df = pd.read_excel(excel_file)
            df.columns = ['codigo', 'qtd']
            match loja:
                case 'veslam':
                    df_final_pdf = pdf_to_final_df(pdf_file)
                case 'tim':
                    df_final_pdf = to_final_df_tim(pdf_file)
                case 'joya':
                    df_final_pdf = to_final_df_joya(pdf_file)
                case _:
                    return "Loja inválida", 400
            
            print('To no indo comparar')
            df_meio = comparador_codigo(df, df_final_pdf)
            print('Comparei xdd')


            # TODO -> falta arrumar o dataframe para o excel que queremos, e depois gerar o excel para download
            # O dataframe final terá o seguinte formato:
            # Codigo | Descricao | qtd | preco3 | total (em formato '= ')
            match loja:
                case 'veslam':
                    df_saida = ajuste_para_csv_saida_veslam(df_meio)
                case 'tim':
                    df_saida = to_csv_out_tim(df_meio)
                case 'joya':
                    df_saida = to_csv_out_joya(df_meio)
                case _:
                    return "Loja inválida", 400
            
            print("DataFrame final para o Excel:")
            
            print(df_saida.head())

            data_hoje = datetime.now().date().strftime("%d.%m.%Y")
            nome_download = f'PEDIDO_{loja.upper()}_{data_hoje}.xlsx'
            df_saida.to_excel(nome_download, index=False)
            return send_file(nome_download, as_attachment=True, download_name=nome_download)
            # return f"Arquivos recebidos com sucesso!<br>O Excel tem {len(df)} linhas, sendo o começo assim:  <br> {df.head().to_html()}, <br> e o PDF foi processado:{df_pdf.head(5).to_html()} "

        except Exception as e:
            
            return f"Ocorreu um erro ao processar os arquivos: {e}", 500

    # Se alguém tentar acessar /upload via GET, redirecionamos para a página inicial
    return redirect(url_for('index'))


if __name__ == '__main__':
    # Define a porta como um número inteiro fixo.
    port = 8000
    url = f"http://127.0.0.1:{port}"

    # Função que inicia o servidor waitress
    def run_app():
        print(f"Iniciando servidor em {url}")
        
        serve(app, host='0.0.0.0', port=port)

    # Inicia o servidor em uma nova thread.
    threading.Thread(target=run_app, daemon=True).start()
    
    # Abre o navegador
    print("Abrindo o navegador...")
    webbrowser.open(url)

    # Mantém o programa principal rodando
    try:
        while True:
            pass
    except KeyboardInterrupt:
        print("Servidor encerrado.")