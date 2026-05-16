from socket import *
serverPort = 12000
serverSocket = socket(AF_INET,SOCK_STREAM)
serverSocket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
serverSocket.bind(('',serverPort))
serverSocket.listen(1)

print('The server is ready to receive')
while True:
     connectionSocket, addr = serverSocket.accept()

     http_request = connectionSocket.recv(1024).decode()
     http_lines = http_request.splitlines()
     request_lines = http_lines[0]
     print(request_lines)

     method, url, version = request_lines.split(" ")
     print(method, url, version)

     # capitalizedSentence = sentence.upper()
     # print(capitalizedSentence)

     # connectionSocket.send(capitalizedSentence.encode())
     connectionSocket.close()

