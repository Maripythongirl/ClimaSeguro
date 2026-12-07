import json
import os
import uuid
import smtplib
from dotenv import load_dotenv
from email.message import EmailMessage

load_dotenv()
PASTA = os.path.dirname(os.path.abspath(__file__))

ARQUIVO_PROJETOS = os.path.join(PASTA, "projetos.json")
ARQUIVO_INSCRICOES = os.path.join(PASTA, "inscricoes.json")


def criar_arquivo(caminho):
    if not os.path.exists(caminho):
        with open(caminho, "w", encoding="utf-8") as arquivo:
            json.dump([], arquivo)


def carregar_dados(caminho):
    criar_arquivo(caminho)

    with open(caminho, "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


def salvar_dados(caminho, dados):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=4)


def carregar_projetos():
    return carregar_dados(ARQUIVO_PROJETOS)


def carregar_inscricoes():
    return carregar_dados(ARQUIVO_INSCRICOES)


def salvar_projeto(projeto):
    projetos = carregar_projetos()

    projeto["id"] = uuid.uuid4().hex

    projetos.append(projeto)

    salvar_dados(ARQUIVO_PROJETOS, projetos)


def salvar_inscricao(inscricao):
    inscricoes = carregar_inscricoes()

    inscricao["id"] = uuid.uuid4().hex

    inscricoes.append(inscricao)

    salvar_dados(ARQUIVO_INSCRICOES, inscricoes)


def enviar_email(projeto, nome, email_voluntario):

    mensagem = EmailMessage()

    remetente = os.getenv("EMAIL_REMETENTE")
    senha = os.getenv("EMAIL_SENHA")

    if not remetente or not senha:
        raise ValueError("Credenciais de e-mail não configuradas.")

    mensagem["Subject"] = "Nova inscrição no Clima Seguro!"
    mensagem["From"] = remetente
    mensagem["To"] = projeto["contato"]

    mensagem.set_content(
        "Olá!\n\n"
        "Uma nova pessoa se inscreveu na sua ação!\n\n"
        "Projeto: " + projeto["titulo"] + "\n"
        "Voluntário: " + nome + "\n"
        "E-mail: " + email_voluntario + "\n\n"
        "Obrigado por fazer parte do Clima Seguro!"
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as servidor:
        servidor.login(remetente, senha)
        servidor.send_message(mensagem)
