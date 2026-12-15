import socket
import threading
import re

HOST = "127.0.0.1"
PORT = 5000

clientes = {}
lock = threading.Lock()

padroes = {
    "email": r"[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]+",
    "telefone": r"\+351 ?\d{3} ?\d{3} ?\d{3}|\b\d{3} ?\d{3} ?\d{3}\b",
    "ip": r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b",
    "data de nascimento": r"\b\d{1,2}[/-]\d{1,2}[/-]\d{4}\b",
    "cartao de credito": r"\b\d{4}[ -]?\d{4}[ -]?\d{4}[ -]?\d{4}\b",
    "nome": r"([Cc]hamo-me|[Mm]eu nome .) \w+",
    "nome completo": r"\b[A-Z]\w+ [A-Z]\w+",
}

suspeitas = ["password", "senha", "urgente", "sou do banco", "clica no link",
             "ganhaste", "premio", "prémio", "dados bancarios", "dados bancários"]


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
    if contador >= 1:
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
