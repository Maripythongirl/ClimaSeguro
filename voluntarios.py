# Bibliotecas
import json
import os
import uuid
import smtplib

# Importa funções
from dotenv import load_dotenv
from email.message import EmailMessage

load_dotenv()  # Carrega os dados do arquivo .env

PASTA = os.path.dirname(os.path.abspath(__file__))  # Encontra a pasta do código

ARQUIVO_PROJETOS = os.path.join(PASTA, "projetos.json")  # Caminho dos projetos
ARQUIVO_INSCRICOES = os.path.join(PASTA, "inscricoes.json")  # Caminho das inscrições


def criar_arquivo(caminho):  # Cria o arquivo caso não exista
    if not os.path.exists(caminho):  # Verifica se o arquivo existe
        with open(caminho, "w", encoding="utf-8") as arquivo:  # Abre o arquivo
            json.dump([], arquivo)  # Salva uma lista vazia


def carregar_dados(caminho):  # Carrega os dados do arquivo
    criar_arquivo(caminho)  # Cria o arquivo se necessário

    with open(caminho, "r", encoding="utf-8") as arquivo:  # Abre para leitura
        return json.load(arquivo)  # Retorna os dados


def salvar_dados(caminho, dados):  # Salva os dados no arquivo
    with open(caminho, "w", encoding="utf-8") as arquivo:  # Abre para escrita
        json.dump(dados, arquivo, ensure_ascii=False, indent=4)  # Salva os dados


def carregar_projetos():  # Carrega os projetos
    return carregar_dados(ARQUIVO_PROJETOS)


def carregar_inscricoes():  # Carrega as inscrições
    return carregar_dados(ARQUIVO_INSCRICOES)


def salvar_projeto(projeto):  # Salva um novo projeto
    projetos = carregar_projetos()  # Busca os projetos salvos

    projeto["id"] = uuid.uuid4().hex  # Cria um ID único

    projetos.append(projeto)  # Adiciona o projeto à lista

    salvar_dados(ARQUIVO_PROJETOS, projetos)  # Salva a lista atualizada


def salvar_inscricao(inscricao):  # Salva uma nova inscrição
    inscricoes = carregar_inscricoes()  # Busca as inscrições salvas

    inscricao["id"] = uuid.uuid4().hex  # Cria um ID único

    inscricoes.append(inscricao)  # Adiciona a inscrição à lista

    salvar_dados(ARQUIVO_INSCRICOES, inscricoes)  # Salva a lista atualizada


def enviar_email(projeto, nome, email_voluntario):  # Envia um e-mail ao criador do projeto

    mensagem = EmailMessage()  # Cria a mensagem

    remetente = os.getenv("EMAIL_REMETENTE")  # Busca o e-mail no .env
    senha = os.getenv("EMAIL_SENHA")  # Busca a senha no .env

    if not remetente or not senha:  # Verifica se os dados estão configurados
        raise ValueError("Credenciais de e-mail não configuradas.")  # Mostra um erro

    mensagem["Subject"] = "Nova inscrição no Clima Seguro!"  # Assunto do e-mail
    mensagem["From"] = remetente  # E-mail de quem envia
    mensagem["To"] = projeto["contato"]  # E-mail de quem criou o projeto

    mensagem.set_content(  # Define o texto do e-mail
        "Olá!\n\n"
        "Uma nova pessoa se inscreveu na sua ação!\n\n"
        "Projeto: " + projeto["titulo"] + "\n"
        "Voluntário: " + nome + "\n"
        "E-mail: " + email_voluntario + "\n\n"
        "Obrigado por fazer parte do Clima Seguro!"
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as servidor:  # Conecta ao Gmail
        servidor.login(remetente, senha)  # Entra na conta
        servidor.send_message(mensagem)  # Envia o e-mail
