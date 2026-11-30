from flask import Flask, render_template, request, redirect, url_for, flash
import requests

from voluntarios import (
    carregar_projetos,
    salvar_projeto,
    salvar_inscricao
)

app = Flask(__name__)
app.secret_key = "chave-clima-seguro"


# Estados brasileiros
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


# Busca os municípios na API do IBGE
def buscar_municipios(uf):

    ufs_validas = []

    for estado in ESTADOS:
        ufs_validas.append(estado[0])

    if uf not in ufs_validas:
        return []

    url = (
        "https://servicodados.ibge.gov.br/api/v1/localidades/estados/"
        + uf
        + "/municipios"
    )

    resposta = requests.get(url, timeout=15)
    resposta.raise_for_status()

    return resposta.json()


# Página de voluntários

@app.route("/voluntarios", methods=["GET", "POST"])
def voluntarios():

    estado_selecionado = request.values.get("estado", "").upper()
    cidade_selecionada = request.values.get("cidade", "").strip()

    municipios = []
    projetos = []
    local_selecionado = False
    erro_cidades = False

    if estado_selecionado:
        try:
            municipios = buscar_municipios(estado_selecionado)
        except requests.RequestException:
            erro_cidades = True

    cidades_validas = [
        municipio["nome"] for municipio in municipios
    ]

    if request.method == "POST":

        titulo = request.form.get("titulo", "").strip()
        descricao = request.form.get("descricao", "").strip()
        categoria = request.form.get("categoria", "").strip()
        data = request.form.get("data", "").strip()
        vagas = request.form.get("vagas", "").strip()
        contato = request.form.get("contato", "").strip()

        if not all([
            titulo, descricao, categoria,
            data, vagas, contato,
            estado_selecionado, cidade_selecionada
        ]):
            flash("Preencha todos os campos.")

        elif cidade_selecionada not in cidades_validas:
            flash("Escolha uma cidade válida da lista.")

        elif not vagas.isdigit() or int(vagas) < 1:
            flash("Informe uma quantidade válida de vagas.")

        else:
            projeto = {
                "titulo": titulo,
                "descricao": descricao,
                "categoria": categoria,
                "data": data,
                "vagas": int(vagas),
                "contato": contato,
                "cidade": cidade_selecionada,
                "estado": estado_selecionado
            }

            salvar_projeto(projeto)

            flash("Ação publicada com sucesso!")

            return redirect(url_for(
                "voluntarios",
                estado=estado_selecionado,
                cidade=cidade_selecionada,
                buscar="sim"
            ))

    buscar = request.values.get("buscar", "")

    if buscar == "sim":
        if cidade_selecionada in cidades_validas:
            local_selecionado = True

            todos_projetos = carregar_projetos()

            for projeto in todos_projetos:
                if (
                    projeto.get("estado") == estado_selecionado
                    and projeto.get("cidade") == cidade_selecionada
                ):
                    projetos.append(projeto)

    return render_template(
        "voluntarios.html",
        projetos=projetos,
        estados=ESTADOS,
        municipios=municipios,
        estado_selecionado=estado_selecionado,
        cidade_selecionada=cidade_selecionada,
        local_selecionado=local_selecionado,
        erro_cidades=erro_cidades
    )


# Inscrição em uma ação
@app.route("/participar/<projeto_id>", methods=["POST"])
def participar(projeto_id):

    nome = request.form.get("nome", "").strip()
    email = request.form.get("email", "").strip()

    projetos = carregar_projetos()

    projeto_encontrado = None

    for projeto in projetos:
        if projeto["id"] == projeto_id:
            projeto_encontrado = projeto
            break

    if projeto_encontrado is None:
        flash("Ação não encontrada.")

    elif not nome or not email:
        flash("Preencha seu nome e e-mail.")

    else:
        inscricao = {
            "projeto_id": projeto_id,
            "projeto": projeto_encontrado["titulo"],
            "nome": nome,
            "email": email
        }

        salvar_inscricao(inscricao)

        flash("Sua inscrição foi registrada!")

    return redirect(url_for("voluntarios"))


if __name__ == "__main__":
    print("Clima Seguro iniciado!")
    print("Acesse: http://127.0.0.1:5000/voluntarios")

    app.run(debug=True)
