import socket
import threading
import re

HOST = "127.0.0.1"
PORT = 5000

clientes = {}
lock = threading.Lock()

padroes = {
    "email": r"\S+@\S+\.\S+",
    "telefone": r"[29]\d{8}",
    "ip": r"\d+\.\d+\.\d+\.\d+",
    "data de nascimento": r"\d{2}/\d{2}/\d{4}",
    "cartao de credito": r"\d{16}",
    "nome completo": r"chamo-me \w+ \w+",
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
