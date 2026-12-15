import socket
import threading

HOST = "127.0.0.1"
PORT = 5000


def receber():
    while True:
        dados = sock.recv(1024)
        if dados == b"":
            break
        msg = dados.decode()
        print(msg)
    print("Ligacao terminada")
    sock.close()


sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect((HOST, PORT))

thread = threading.Thread(target=receber)
thread.start()

while True:
    msg = input()
    sock.send(msg.encode())
    if msg == "exit":
        break
