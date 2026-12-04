from flask import (Flask, render_template, request, redirect,
                   url_for, flash, session)
import requests
from voluntarios import (
    carregar_projetos,
    salvar_projeto,
    salvar_inscricao,
    enviar_email
)
import city_position
import poligon_file

app = Flask(__name__)
app.secret_key = "chave-clima-seguro"

LAT, LON = -26.92, -49.07  # Blumenau

ESTADOS = {
    "AC": "Acre", "AL": "Alagoas", "AP": "Amapá",
    "AM": "Amazonas", "BA": "Bahia", "CE": "Ceará",
    "DF": "Distrito Federal", "ES": "Espírito Santo",
    "GO": "Goiás", "MA": "Maranhão", "MT": "Mato Grosso",
    "MS": "Mato Grosso do Sul", "MG": "Minas Gerais",
    "PA": "Pará", "PB": "Paraíba", "PR": "Paraná",
    "PE": "Pernambuco", "PI": "Piauí", "RJ": "Rio de Janeiro",
    "RN": "Rio Grande do Norte", "RS": "Rio Grande do Sul",
    "RO": "Rondônia", "RR": "Roraima", "SC": "Santa Catarina",
    "SP": "São Paulo", "SE": "Sergipe", "TO": "Tocantins",
}


# 2. Junta os dados de cada dia num dicionário
def organizar(dados):
    d = dados["daily"]
    dias = []
    for i in range(len(d["time"])):
        dias.append({
            "data": d["time"][i],
            "max": d["temperature_2m_max"][i],
            "min": d["temperature_2m_min"][i],
            "chuva": d["precipitation_sum"][i],
        })
    return dias


# 3. Decide se o dia merece alerta
def gerar_alerta(dia):
    if dia["chuva"] >= 50:
        return "Risco alto de alagamento"
    elif dia["chuva"] >= 20:
        return "Atenção: chuva forte"
    return None


# 4. Página inicial
@app.route("/")
def inicio():
    cidade = request.args.get("cidade", "")
    uf = request.args.get("uf", "")

    if not cidade:  # ninguém pesquisou ainda: mostra só o formulário
        return render_template("index.html", dias=[], cidade=None, uf=uf)

    estado = ESTADOS.get(uf)

    if estado is None:
        return render_template(
            "index.html",
            dias=[],
            cidade=cidade,
            uf=uf,
            erro="Estado inválido"
        )

    region = city_position.new_city(cidade, estado)

    if region is None or not region.get("features"):
        return render_template("index.html", dias=[],
                               cidade=cidade, uf=uf,
                               erro="Cidade não encontrada")

    properties = region["features"][0]["properties"]

    forecast = properties.get("forecast")

    if forecast is None:
        return render_template(
            "index.html",
            dias=[],
            cidade=cidade,
            uf=uf,
            erro="Previsão meteorológica indisponível"
        )

    # Organiza a previsão diária
    dias = organizar({"daily": forecast})

    for dia in dias:
        dia["alerta"] = gerar_alerta(dia)
        session["cidade"] = cidade
        session["uf"] = uf
    return render_template("index.html", dias=dias,
                           cidade=cidade, uf=uf)


def buscar_municipios(uf):
    if uf not in ESTADOS:
        return []
    url = ("https://servicodados.ibge.gov.br/api/v1/localidades/estados/"
           + uf + "/municipios")
    resposta = requests.get(url, timeout=15)
    resposta.raise_for_status()
    return resposta.json()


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

        salvar_inscricao(inscricao)

        try:
            enviar_email(projeto_encontrado, nome, email)

            flash("Inscrição registrada e enviada ao criador da ação!")

        except Exception as erro:
            print("Erro ao enviar e-mail:", erro)

            flash("Inscrição registrada, mas não foi possível enviá-la.")

    return redirect(url_for("voluntarios"))  # Volta para a página


# 5. Página do mapa
@app.route("/mapa")
def mapa():
    cidade = request.args.get("cidade") or session.get("cidade")
    uf = request.args.get("uf") or session.get("uf")

    if not cidade:
        flash("Pesquise uma cidade primeiro.")
        return redirect(url_for("inicio"))

    estate = ESTADOS.get(uf)

    if estate is None:
        return "Estado inválido", 400

    region = poligon_file.create_region(cidade, estate)

    if region is None or not region.get("features"):
        return "Região não encontrada", 404

    geo_map = poligon_file.main(region, 0)
    return render_template("mapa.html", mapa=geo_map._repr_html_(),
                           cidade=cidade)


if __name__ == "__main__":
    app.run(debug=True)

