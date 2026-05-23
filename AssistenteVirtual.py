import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.document_loaders import WebBaseLoader
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from youtube_transcript_api import YouTubeTranscriptApi

# 🔐 SUA API KEY
api_key = 'SUA API KEY'
os.environ['GROQ_API_KEY'] = api_key

# ✅ USER AGENT (evita bloqueio de site)
os.environ["USER_AGENT"] = "Mozilla/5.0"

# 🤖 Modelo
chat = ChatGroq(model='llama-3.3-70b-versatile')


# 🔥 Divide texto corretamente (resolve seu erro atual)
def dividir_texto(documento):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    return splitter.split_text(documento)


# 🤖 Resposta do bot
def resposta_bot(mensagem, contexto):
    mensagem_modelo = [
        ("system", f"Você é um Assistente Virtual, chamado Asimov. Responda usando o contexto abaixo:\n{contexto}")
    ]

    mensagem_modelo += mensagem

    template = ChatPromptTemplate.from_messages(mensagem_modelo)
    chain = template | chat

    return chain.invoke({}).content


# 🌐 Carrega site
def carrega_site():
    url_site = input('Digite a URL do site (sem aspas): ')

    loader = WebBaseLoader(url_site)
    lista_documentos = loader.load()

    documento = ''
    for doc in lista_documentos:
        documento += doc.page_content

    return documento


# 📄 Placeholder
def carrega_pdf():
    caminho_pdf = input('Digite o caminho do PDF: ')

    loader = PyPDFLoader(caminho_pdf)
    documentos = loader.load()
    documento = ''
    for doc in documentos:
        documento += doc.page_content
    return documento


# ▶️ Placeholder
def carrega_youtube():
    url_youtube = input('Digite a URL do vídeo: ')

    if "v=" in url_youtube:
        video_id = url_youtube.split("v=")[1].split("&")[0]
    elif "youtu.be/" in url_youtube:
        video_id = url_youtube.split("youtu.be/")[1].split("?")[0]
    else:
        raise ValueError("Formato de URL do YouTube não reconhecido.")

    api = YouTubeTranscriptApi()

    transcript = api.fetch(video_id, languages=['pt', 'en'])

    documento = " ".join([item.text for item in transcript])
    return documento


# 🎬 Início
print("Bem-vindo ao AsimoBot! (Digite x para sair)\n")

print("""
Digite 1 → Site
Digite 2 → PDF
Digite 3 → YouTube
""")


# 🔢 Escolha
while True:
    selecao = input("Escolha: ")

    if selecao == "1":
        documento = carrega_site()
        break
    elif selecao == "2":
        documento = carrega_pdf()
        break
    elif selecao == "3":
        documento = carrega_youtube()
        break
    else:
        print("Digite um valor válido entre 1, 2 ou 3")


# 🔥 Divide o texto corretamente
chunks = dividir_texto(documento)

# ⚠️ Proteção extra (nunca estoura token)
if len(chunks) == 0:
    contexto = "Sem conteúdo disponível."
else:
    contexto = " ".join(chunks[:7])  # usa só um pedaço seguro


# 💬 Chat
mensagem = []

while True:
    pergunta = input('Usuário: ')

    if pergunta.lower() == 'x':
        break

    mensagem.append({'role': 'user', 'content': pergunta})

    # ⚠️ Limita histórico (evita erro de tokens)
    mensagem = mensagem[-6:]

    resposta = resposta_bot(mensagem, contexto)

    mensagem.append({'role': 'assistant', 'content': resposta})

    print(f'Bot: {resposta}\n')


print("Bot: Foi um prazer conversar com você! Até a próxima!")