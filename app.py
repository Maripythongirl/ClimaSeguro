# Importa ferramentas do Flask
from flask import Flask, render_template, request, redirect, url_for, flash
import requests  # Permite acessar APIs
import poligon_file

from voluntarios import (  # Importa funções de outro arquivo
    carregar_projetos,  # Carrega as ações
    salvar_projeto,  # Salva uma ação
    salvar_inscricao  # Salva uma inscrição
)

app = Flask(__name__)  # Cria o site
app.secret_key = "chave-clima-seguro"  # Cria uma chave de segurança


# Lista dos estados brasileiros
ESTADOS = [
    ("AC", "Acre"),
    ("AL", "Alagoas"),
    ("AP", "Amapá"),
    ("AM", "Amazonas"),
    ("BA", "Bahia"),
    ("CE", "Ceará"),
    ("DF", "Distrito Federal"),
    ("ES", "Espírito Santo"),
    ("GO", "Goiás"),
    ("MA", "Maranhão"),
    ("MT", "Mato Grosso"),
    ("MS", "Mato Grosso do Sul"),
    ("MG", "Minas Gerais"),
    ("PA", "Pará"),
    ("PB", "Paraíba"),
    ("PR", "Paraná"),
    ("PE", "Pernambuco"),
    ("PI", "Piauí"),
    ("RJ", "Rio de Janeiro"),
    ("RN", "Rio Grande do Norte"),
    ("RS", "Rio Grande do Sul"),
    ("RO", "Rondônia"),
    ("RR", "Roraima"),
    ("SC", "Santa Catarina"),
    ("SP", "São Paulo"),
    ("SE", "Sergipe"),
    ("TO", "Tocantins")
]
# Mesma lista, mas em formato de dicionário: {"AC": "Acre", "AL": "Alagoas", ...}
ESTADOS_DICT = dict(ESTADOS)



# Busca as cidades no IBGE
def buscar_municipios(uf):  # Recebe a sigla do estado

    ufs_validas = []  # Cria uma lista vazia

    for estado in ESTADOS:  # Passa por todos os estados
        ufs_validas.append(estado[0])  # Guarda as siglas

    if uf not in ufs_validas:  # Verifica se o estado existe
        return []  # Retorna uma lista vazia

    url = (  # Monta o endereço da API
        "https://servicodados.ibge.gov.br/api/v1/localidades/estados/"
        + uf
        + "/municipios"
    )

    resposta = requests.get(url, timeout=15)  # Busca as cidades
    resposta.raise_for_status()  # Verifica se deu erro

    return resposta.json()  # Retorna as cidades encontradas


# Página de voluntários
@app.route("/voluntarios", methods=["GET", "POST"])  # Endereço da página
def voluntarios():
    # Pega o estado e cidade escolhidos
    estado_selecionado = request.values.get("estado", "").upper()
    cidade_selecionada = request.values.get("cidade", "").strip()

    municipios = []  # Guarda as cidades
    projetos = []  # Guarda as ações
    local_selecionado = False  # Verifica se o local foi escolhido
    erro_cidades = False  # Verifica se deu erro na busca

    if estado_selecionado:  # Se um estado foi escolhido
        try:
            municipios = buscar_municipios(estado_selecionado)  # Busca
        except requests.RequestException:
            erro_cidades = True  # Avisa que houve um erro

    cidades_validas = [  # Cria uma lista com os nomes das cidades
        municipio["nome"] for municipio in municipios
    ]

    if request.method == "POST":  # Se o formulário foi enviado

        titulo = request.form.get("titulo", "").strip()  # Pega o título
        descricao = request.form.get("descricao", "").strip()  # Pega descrição
        categoria = request.form.get("categoria", "").strip()  # Pega categoria
        data = request.form.get("data", "").strip()  # Pega a data
        vagas = request.form.get("vagas", "").strip()  # Pega as vagas
        contato = request.form.get("contato", "").strip()  # Pega o contato

        if not all([  # Verifica se todos os campos foram preenchidos
            titulo, descricao, categoria,
            data, vagas, contato,
            estado_selecionado, cidade_selecionada
        ]):
            flash("Preencha todos os campos.")  # Mostra um aviso

        elif cidade_selecionada not in cidades_validas:  # Cidade existe ou não
            flash("Escolha uma cidade válida da lista.")  # Mostra um aviso

        elif not vagas.isdigit() or int(vagas) < 1:  # A quantidade de vagas
            flash("Informe uma quantidade válida de vagas.")  # Mostra um aviso

        else:  # Se tudo estiver correto
            projeto = {  # Junta os dados da ação
                "titulo": titulo,
                "descricao": descricao,
                "categoria": categoria,
                "data": data,
                "vagas": int(vagas),
                "contato": contato,
                "cidade": cidade_selecionada,
                "estado": estado_selecionado
            }

            salvar_projeto(projeto)  # Salva a ação

            flash("Ação publicada com sucesso!")  # Mostra uma confirmação

            return redirect(url_for(  # Volta para a página
                "voluntarios",
                estado=estado_selecionado,
                cidade=cidade_selecionada,
                buscar="sim"
            ))

    buscar = request.values.get("buscar", "")  # Solicitada uma busca ou não

    if buscar == "sim":  # Se a busca foi solicitada
        if cidade_selecionada in cidades_validas:  # Verifica a cidade
            local_selecionado = True  # Confirma o local

            todos_projetos = carregar_projetos()  # Carrega todas as ações

            for projeto in todos_projetos:  # Passa por todas as ações
                if (
                    # Confere o estado e a cidade
                    projeto.get("estado") == estado_selecionado
                    and projeto.get("cidade") == cidade_selecionada
                ):
                    projetos.append(projeto)  # Adiciona a ação encontrada

    return render_template(  # Abre a página HTML
        "voluntarios.html",
        projetos=projetos,  # Envia as ações
        estados=ESTADOS,  # Envia os estados
        municipios=municipios,  # Envia as cidades
        estado_selecionado=estado_selecionado,  # Envia o estado escolhido
        cidade_selecionada=cidade_selecionada,  # Envia a cidade escolhida
        local_selecionado=local_selecionado,  # Envia a confirmação do local
        erro_cidades=erro_cidades  # Envia o aviso de erro
    )


# Inscrição em uma ação
@app.route("/participar/<projeto_id>", methods=["POST"])  # Rota de inscrição
def participar(projeto_id):

    nome = request.form.get("nome", "").strip()  # Pega o nome
    email = request.form.get("email", "").strip()  # Pega o e-mail

    projetos = carregar_projetos()  # Carrega as ações salvas

    projeto_encontrado = None  # Começa sem uma ação escolhida

    for projeto in projetos:  # Passa por todas as ações
        if projeto["id"] == projeto_id:  # Procura a ação pelo ID
            projeto_encontrado = projeto  # Guarda a ação encontrada
            break  # Para a busca

    if projeto_encontrado is None:  # Se não encontrou a ação
        flash("Ação não encontrada.")  # Mostra um aviso

    elif not nome or not email:  # Se faltou algum dado
        flash("Preencha seu nome e e-mail.")  # Pede os dados

    else:  # Se estiver tudo certo
        inscricao = {  # Junta os dados da inscrição
            "projeto_id": projeto_id,
            "projeto": projeto_encontrado["titulo"],
            "nome": nome,
            "email": email
        }

        salvar_inscricao(inscricao)  # Salva a inscrição

        flash("Sua inscrição foi registrada!")  # Confirma a inscrição

    return redirect(url_for("voluntarios"))  # Volta para a página
    
# Página do mapa
@app.route("/mapa")
def mapa():
    cidade = request.args.get("cidade", "Timbó")
    uf = request.args.get("uf", "SC")

    nome_estado = dict(ESTADOS).get(uf)  # transforma a lista em dicionário pra achar o nome
    geo_map = poligon_file.criar_mapa(cidade, nome_estado)

    if geo_map is None:
        return render_template("mapa.html", mapa=None, cidade=cidade,
                               erro="Cidade não encontrada")

    return render_template("mapa.html", mapa=geo_map._repr_html_(), cidade=cidade)

if __name__ == "__main__":  # Verifica se o arquivo foi iniciado
    print("Clima Seguro iniciado!")  # Mostra uma mensagem
    print("Acesse: http://127.0.0.1:5000/voluntarios")  # Mostra o link

    app.run(debug=True)  # Inicia o site
