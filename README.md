# 🌦️ Clima Seguro

> Site em Python que mostra a previsão do tempo da sua cidade, avisa quando há risco de chuva forte ou alagamento e conecta pessoas a ações voluntárias de prevenção.

**Autores:** Eduardo · Mariana · Emanuel
**Projeto:** TCC / Hackathon do curso Python Pro

![Página inicial do Clima Seguro](docs/inicio.png)

---

## 📑 Sumário

1. [Sobre o projeto](#-sobre-o-projeto)
2. [Funções e recursos](#-funções-e-recursos)
3. [Demonstração](#-demonstração)
4. [Tecnologias e APIs usadas](#-tecnologias-e-apis-usadas)
5. [Estrutura de pastas](#-estrutura-de-pastas)
6. [Instalação e uso (passo a passo)](#-instalação-e-uso-passo-a-passo)
7. [Problemas comuns](#-problemas-comuns)
8. [Feedback e como contribuir](#-feedback-e-como-contribuir)
9. [Conclusão](#-conclusão)

---

## 🎯 Sobre o projeto

Todo ano, cidades brasileiras sofrem com enchentes, deslizamentos e tempestades. Muitas vezes a informação existe (Defesa Civil, INMET, serviços de previsão), mas está espalhada e é difícil de entender para quem não é da área.

O **Clima Seguro** reúne tudo em um só lugar:

- **Informar** a população sobre a previsão do tempo da sua cidade.
- **Alertar** quando a chuva prevista pode causar alagamentos.
- **Mostrar no mapa** a área da cidade pintada de acordo com o risco de chuva.
- **Incentivar a participação** da comunidade com ações voluntárias de prevenção (plantio de árvores, limpeza ambiental, reciclagem e outras).

### Possíveis aplicações

- Moradores que querem saber se vai chover forte nos próximos dias.
- Escolas e associações de bairro que organizam mutirões de limpeza e plantio.
- Prefeituras e ONGs que precisam divulgar ações e reunir voluntários.
- Base para um sistema de alertas maior, integrado à Defesa Civil e ao INMET.

Inspirado em projetos reais como o **AlertaBlu** (Blumenau) e o **Google Flood Hub**.

---

## ⚙️ Funções e recursos

### 1. Previsão do tempo (página inicial)
- O usuário escolhe o **estado** e digita a **cidade**.
- O site encontra a cidade no mapa (API Nominatim / OpenStreetMap) e pega o ponto central dela.
- Com esse ponto, busca a previsão dos **próximos 7 dias** na API **Open-Meteo**: temperatura máxima, mínima e chuva acumulada (mm).
- Cada dia aparece em um card com ícone (sol, garoa ou chuva forte).

### 2. Alertas de chuva
Cada dia da previsão é analisado pela função `gerar_alerta`:

| Chuva prevista no dia | Alerta mostrado |
|---|---|
| menos de 20 mm | nenhum |
| 20 mm ou mais | ⚠️ *Atenção: chuva forte* (card com borda amarela) |
| 50 mm ou mais | 🚨 *Risco alto de alagamento* (card com borda vermelha) |

### 3. Mapa de risco
- Mostra o **contorno real da cidade** (polígono vindo do OpenStreetMap) desenhado com **Folium**.
- A área é pintada pela chuva prevista para hoje:
  - 🟢 menos de 20 mm · 🟡 20 a 50 mm · 🟠 50 a 100 mm · 🔴 100 mm ou mais · ⚪ sem dados
- Painel lateral com alertas e telefones úteis (**Defesa Civil 199**, **Bombeiros 193**).

### 4. Ações voluntárias
- Escolha o estado e a cidade (lista oficial de municípios da **API do IBGE**).
- Veja as ações cadastradas naquela cidade.
- **Cadastre uma ação**: título, descrição, categoria, data, número de vagas e e-mail de contato.
  - Categorias: Plantio de árvores, Limpeza ambiental, Proteção animal, Reciclagem, Educação ambiental, Conservação da natureza e Outros.
- **Inscreva-se** em uma ação com nome e e-mail. O criador da ação recebe um **e-mail automático** avisando da nova inscrição.
- As ações e inscrições ficam salvas nos arquivos `projetos.json` e `inscricoes.json`.

### 5. Cache da previsão
Para não fazer pedidos demais à Open-Meteo (o que gera o erro *429 – Too Many Requests*), cada previsão é guardada por **30 minutos** em um pequeno banco **SQLite** (`weather_cache.sqlite3`). Se a API cair, o site usa a última previsão salva.

---

## 🎬 Demonstração

| Página inicial | Mapa de risco | Voluntários |
|---|---|---|
| ![Início](docs/inicio.png) | ![Mapa](docs/mapa.png) | ![Voluntários](docs/voluntarios.png) |

🎥 **Vídeo de demonstração:** [assista ao sistema rodando](docs/demo.mp4)

---

## 🧰 Tecnologias e APIs usadas

| Biblioteca | Para que serve no projeto |
|---|---|
| **Flask** | Cria o site, as páginas (rotas) e os formulários. |
| **Requests** | Faz os pedidos às APIs (Open-Meteo, Nominatim, IBGE). |
| **Folium** | Desenha o mapa interativo com o contorno da cidade. |
| **GeoJSON** | Lê e grava as formas geográficas (polígonos) da cidade. |
| **Shapely** | Calcula o ponto central do polígono da cidade. |
| **python-dotenv** | Lê o arquivo `.env` com o e-mail e a senha usados para enviar avisos. |
| **json, sqlite3, smtplib** | Já vêm com o Python: salvar dados, cache e envio de e-mail. |

| API | Uso | Precisa de chave? |
|---|---|---|
| [Open-Meteo](https://open-meteo.com/) | Previsão do tempo | Não |
| [Nominatim (OpenStreetMap)](https://nominatim.org/) | Encontrar a cidade e o contorno dela | Não |
| [IBGE Localidades](https://servicodados.ibge.gov.br/api/docs/localidades) | Lista de municípios por estado | Não |
| Gmail (SMTP) | Enviar e-mail de inscrição | Sim, uma **senha de app** (explicado abaixo) |

Visual: **Bootstrap 5.3** e **Bootstrap Icons** (carregados pela internet, não precisa instalar).

---

## 📁 Estrutura de pastas

```
ClimaSeguro/
├── app.py              # Arquivo principal: todas as rotas do site
├── weather.py          # Busca a previsão na Open-Meteo (com cache)
├── city_position.py    # Encontra a cidade no Nominatim
├── poligon_file.py     # Monta o mapa Folium e pinta a cidade
├── voluntarios.py      # Salva ações/inscrições e envia o e-mail
├── projetos.json       # Ações voluntárias cadastradas
├── inscricoes.json     # Inscrições dos voluntários
├── requirements.txt    # Lista de bibliotecas para instalar
├── .env                # (você cria) e-mail e senha — NÃO vai para o GitHub
├── templates/          # Páginas HTML
│   ├── base.html
│   ├── index.html
│   ├── mapa.html
│   └── voluntarios.html
├── static/css/style.css
└── docs/               # Prints usados neste README
```

---

## 💻 Instalação e uso (passo a passo)

Este guia é para **Windows + VS Code**. Siga na ordem; cada passo explica o que você está baixando e por quê.

### O que você vai precisar baixar

| O quê | Por quê | Onde |
|---|---|---|
| **Python 3.12 ou mais novo** | É a linguagem do projeto. Versões mais antigas (3.11 ou menos) **não** rodam este código. | https://www.python.org/downloads/ |
| **VS Code** | Editor para abrir e rodar o projeto. | https://code.visualstudio.com/ |
| **Extensão Python do VS Code** | Faz o VS Code entender Python (cores, terminal, botão ▶). | Dentro do VS Code |
| **Git** (opcional) | Para baixar o projeto pelo terminal com `git clone`. Sem ele, dá para baixar o ZIP. | https://git-scm.com/download/win |
| **Bibliotecas Python** | Flask, Requests, Folium etc. Instaladas com um comando só (passo 6). | Pelo `pip` |

### Passo 1 – Instalar o Python

1. Entre em https://www.python.org/downloads/ e clique no botão amarelo **Download Python 3.x**.
2. Abra o instalador.
3. ⚠️ **Muito importante:** na primeira tela, marque a caixinha **“Add python.exe to PATH”**. Sem isso, o terminal não reconhece o comando `python`.
4. Clique em **Install Now** e espere terminar.
5. Para conferir, abra o **Prompt de Comando** (tecla Windows → digite `cmd`) e rode:

```bash
python --version
```

Deve aparecer algo como `Python 3.14.0`. Se aparecer um número menor que 3.12, instale a versão nova.

> 💡 O **pip** (o “instalador de bibliotecas” do Python) já vem junto com o Python. Para conferir: `python -m pip --version`.

### Passo 2 – Instalar o VS Code e a extensão Python

1. Baixe e instale o VS Code em https://code.visualstudio.com/.
2. Abra o VS Code, clique no ícone de **Extensões** na barra da esquerda (ou `Ctrl+Shift+X`).
3. Pesquise **Python** e instale a extensão da **Microsoft**.

### Passo 3 – Baixar o projeto

**Opção A – Pelo ZIP (mais fácil):**
1. Na página do repositório no GitHub, clique no botão verde **Code → Download ZIP**.
2. Extraia o ZIP em uma pasta fácil, por exemplo `Documentos\ClimaSeguro`.

**Opção B – Pelo Git:**

```bash
git clone https://github.com/SEU-USUARIO/ClimaSeguro.git
```

Depois, no VS Code: **Arquivo → Abrir Pasta…** e escolha a pasta `ClimaSeguro`.

### Passo 4 – Abrir o terminal no VS Code

Menu **Terminal → Novo Terminal** (ou `Ctrl+'`). O terminal abre já dentro da pasta do projeto. Todos os comandos abaixo são digitados nele.

### Passo 5 – Criar um ambiente virtual (recomendado)

O **ambiente virtual** (`venv`) é uma “caixinha” só deste projeto onde as bibliotecas são instaladas. Assim elas não se misturam com outros projetos do seu computador.

```bash
python -m venv .venv
```

Isso cria a pasta `.venv`. Agora **ative** o ambiente:

```bash
.venv\Scripts\activate
```

Quando der certo, aparece **`(.venv)`** no começo da linha do terminal. Toda vez que abrir o projeto de novo, ative outra vez com esse comando.

> ⚠️ Se aparecer um erro vermelho dizendo que **a execução de scripts foi desabilitada**, rode este comando uma vez e tente ativar de novo:
> ```bash
> Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
> ```
> Responda **S** (Sim) se ele perguntar.

> 💡 O VS Code pode perguntar se você quer usar esse ambiente (*“We noticed a new environment…”*). Clique em **Yes**.

### Passo 6 – Instalar as bibliotecas

Com o `(.venv)` aparecendo, instale tudo de uma vez a partir do `requirements.txt`:

```bash
python -m pip install -r requirements.txt
```

O `-r requirements.txt` diz ao pip: “leia este arquivo e instale tudo que está nele”. Ele baixa:

| Biblioteca | Versão |
|---|---|
| Flask | 3.1.1 |
| requests | 2.34.2 |
| geojson | 3.3.0 |
| folium | 1.0.0 |
| shapely | 2.2.0 |
| python-dotenv | 1.2.4 |

Se preferir instalar **uma por uma** (ou se o comando acima der erro em alguma), use:

```bash
python -m pip install flask
python -m pip install requests
python -m pip install folium
python -m pip install geojson
python -m pip install shapely
python -m pip install python-dotenv
```

Para conferir o que foi instalado:

```bash
python -m pip list
```

> 💡 Por que `python -m pip` e não só `pip`? Assim você garante que está usando o pip do **mesmo Python** que vai rodar o projeto. Isso evita o erro clássico *“ModuleNotFoundError: No module named 'flask'”*.

### Passo 7 – Configurar o e-mail (arquivo `.env`)

Esta etapa só é necessária para o **e-mail automático** da página de voluntários. Sem ela o site funciona normalmente; só aparece o aviso *“Inscrição registrada, mas não foi possível enviá-la”*.

1. Use uma conta **Gmail** com **verificação em duas etapas** ativada (https://myaccount.google.com/security).
2. Crie uma **senha de app** em https://myaccount.google.com/apppasswords (dê um nome como “Clima Seguro”). O Google mostra uma senha de 16 letras.
3. Na pasta do projeto, crie um arquivo chamado exatamente **`.env`** com:

```
EMAIL_REMETENTE=seuemail@gmail.com
EMAIL_SENHA=abcdefghijklmnop
```

(troque pelos seus dados; a senha é a de 16 letras, **sem espaços**)

> 🔒 **Nunca envie o `.env` para o GitHub.** Ele tem a sua senha. Coloque `.env` dentro do arquivo `.gitignore`.

### Passo 8 – Rodar o site

```bash
python app.py
```

Vai aparecer algo como:

```
 * Running on http://127.0.0.1:5000
```

Abra o navegador em **http://127.0.0.1:5000** (ou dê `Ctrl+clique` no link do terminal). 🎉

Para **parar** o servidor: `Ctrl+C` no terminal.

### Como usar

1. **Início:** escolha o estado, digite a cidade (ex.: *Timbó*, SC) e clique em **Buscar**. Veja a previsão e os alertas.
2. Clique em **Ver mapa de risco** para ver a cidade pintada no mapa.
3. **Voluntários:** escolha estado e cidade, veja as ações, cadastre uma nova ou inscreva-se em uma existente.

---

## 🛠️ Problemas comuns

| Problema | Solução |
|---|---|
| `'python' não é reconhecido como comando` | O Python não foi adicionado ao PATH. Reinstale marcando **“Add python.exe to PATH”**, ou use `py` no lugar de `python`. |
| `ModuleNotFoundError: No module named 'flask'` | O ambiente virtual não está ativo ou as bibliotecas não foram instaladas. Ative com `.venv\Scripts\activate` e rode o passo 6 de novo. |
| `SyntaxError` ao abrir o `poligon_file.py` | Seu Python é mais antigo que 3.12. Instale uma versão nova. |
| “Previsão meteorológica indisponível” | A Open-Meteo recusou o pedido (muitas buscas seguidas) ou está sem internet. Espere um minuto e tente de novo. |
| “Cidade não encontrada” | Confira o nome da cidade e o estado (acentos ajudam: *Timbó*, não *Timbo*). |
| E-mail não chega | Confira o `.env` e se a senha é a **senha de app** (não a senha normal do Gmail). |

---

## 💬 Feedback e como contribuir

Sua opinião ajuda o projeto a melhorar!

- **Encontrou um erro ou tem uma ideia?** Abra uma **Issue** aqui no GitHub (aba *Issues → New issue*), explicando o que aconteceu e, se puder, com um print.
- **Quer contribuir com código?**
  1. Faça um **fork** do repositório (botão *Fork* no canto superior direito).
  2. Crie uma branch para a sua mudança: `git checkout -b minha-melhoria`
  3. Faça o commit: `git commit -m "Descreve a melhoria"`
  4. Envie: `git push origin minha-melhoria`
  5. Abra um **Pull Request** explicando o que mudou.
- **Contato com a equipe:** `COLOQUE AQUI UM E-MAIL OU LINKEDIN DO GRUPO`

### Ideias para o futuro
- Alertas oficiais do **INMET** e da Defesa Civil.
- Mapa das **áreas de risco** do Serviço Geológico do Brasil (SGB).
- Diminuir as vagas de uma ação a cada inscrição.
- Versão para celular / notificações.

---

## 🌱 Conclusão

O **Clima Seguro** mostra como a tecnologia pode ajudar a proteger pessoas: com poucas bibliotecas Python e APIs públicas e gratuitas, é possível transformar dados de previsão do tempo em **informação clara e alertas** para a população, e ainda **mobilizar a comunidade** em ações de prevenção.

Prevenção salva vidas, e começa com informação e solidariedade. 💙

---

<p align="center">Feito com 🐍 Python por Eduardo, Mariana e Emanuel · Hackathon Python Pro</p>
