import socket
import threading
import re

HOST = "127.0.0.1"
PORT = 5000

clientes = {}
lock = threading.Lock()

padroes = {
    "email": r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*\.[a-zA-Z]{2,}\b",
    "telefone": r"(?<!\d)(?:(?:\+|00)351[\s.-]?)?(?:9[1236]\d|2\d{2})[\s.-]?\d{3}[\s.-]?\d{3}(?!\d)",
    "ip": r"\b(?:(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\.){3}(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\b",
    "data de nascimento": r"\b(?:0[1-9]|[12]\d|3[01])[/.-](?:0[1-9]|1[0-2])[/.-](?:19|20)\d{2}\b",
    "cartao de credito": r"(?<!\d)(?:\d{4}[\s-]?){3}\d{4}(?!\d)|(?<!\d)\d{4}[\s-]?\d{6}[\s-]?\d{5}(?!\d)",
    "nome completo": r"(?i)\bchamo-me\s+([a-zà-ÿ]{2,}(?:\s+(?:d[aeo]s?|e|[a-zà-ÿ']{2,})){1,4})\b",
}

suspeitas = ["password", "senha", "urgente", "sou do banco", "clica no link", "ganhaste", "premio"]


def enviar_todos(msg, remetente):
    lock.acquire()
    for nome in clientes:
        if nome != remetente:
            clientes[nome].send(msg.encode())
    lock.release()


def verificar(nome, msg):
    minusculas = msg.lower()
    contador = 0
    for palavra in suspeitas:
        if palavra in minusculas:
            contador = contador + 1
    if contador >= 2:
        print("Mensagem suspeita de " + nome)

    dados = ""
    for tipo in padroes:
        if re.search(padroes[tipo], msg):
            dados = dados + tipo + " "

    if dados != "":
        print("Mensagem bloqueada de " + nome + " com " + dados)
        return False
    return True


def tratar_cliente(conn):
    texto = "Escreve o teu nome:"
    conn.send(texto.encode())
    dados = conn.recv(1024)
    nome = dados.decode()

    while nome in clientes:
        texto = "Esse nome ja existe, escolhe outro:"
        conn.send(texto.encode())
        dados = conn.recv(1024)
        nome = dados.decode()

    if nome == "":
        conn.close()
        return

    lock.acquire()
    clientes[nome] = conn
    lock.release()
    print(nome + " ligou-se")
    enviar_todos("*** " + nome + " entrou no chat", nome)

    while True:
        dados = conn.recv(1024)
        msg = dados.decode()
        if msg == "" or msg == "exit":
            break
        if verificar(nome, msg):
            enviar_todos(nome + ": " + msg, nome)

    lock.acquire()
    del clientes[nome]
    lock.release()
    print(nome + " desligou-se")
    enviar_todos("*** " + nome + " saiu do chat", nome)
    conn.close()


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()
print("Servidor ligado em " + HOST + ":" + str(PORT))

while True:
    conn, addr = server.accept()
    thread = threading.Thread(target=tratar_cliente, args=(conn,))
    thread.start()
