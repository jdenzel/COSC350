import socket
import sys
import threading
from datetime import datetime
from zoneinfo import ZoneInfo
import os

serverPort = 8888
serverSocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

timezone = ZoneInfo("America/New_York")
datetime_now = datetime.now(timezone)
date = datetime_now.strftime('%a, %d %b %Y %H:%M:%S %Z')

def respond(connectionSocket, address):
    request = connectionSocket.recv(1024).decode()

    ###### Fill in Start ######
    lines = request.split("\r\n")
    for line in lines: 
        print(line)

    request = lines[0]
    request_split = request.split()
    request_method = request_split[0]


    if request_method != "GET":
        response_body = "501 NOT IMPLEMENTED"
        response = (
            "HTTP/1.1 501 Not Implemented\r\n"
            f"Date: {date}\r\n"
            "Server: MyWebServer\r\n"
            f"Content-Length: {len(response_body)}\r\n"
            "Connection: close\r\n"
            "\r\n"
            f"{response_body}"
        )
    else:
        filename = request_split[1].lstrip("/")  
        if filename == "":
            filename = "index.html"

        if not os.path.isfile(filename):
            response_body = "404 NOT FOUND"
            response = (
                "HTTP/1.1 404 Not Found\r\n"
                f"Date: {date}\r\n"
                "Server: MyWebServer\r\n"
                f"Content-Length: {len(response_body)}\r\n"
                "Connection: close\r\n"
                "\r\n"
                f"{response_body}"
            )
        else:
            with open(filename, "r") as f:
                response_body = f.read()
                last_modified_time = os.path.getmtime(filename)
                last_modified = datetime.fromtimestamp(last_modified_time, timezone)
                formatted_last_modified = last_modified.strftime('%a, %d %b %Y %H:%M:%S %Z')

            response = (
                "HTTP/1.1 200 OK\r\n"
                f"Date: {date}\r\n"
                f"Last-Modified: {formatted_last_modified}\r\n"
                "Server: MyWebServer\r\n"
                "Connection: keep-alive\r\n"
                f"Content-Length: {len(response_body)}\r\n"
                "\r\n"
                f"{response_body}"
            )

    print(f"RESPONSE: \n {response}")

    connectionSocket.send(response.encode())
    connectionSocket.close()
    ###### Fill in End ######

# start the web server
try:
    serverSocket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    serverSocket.bind(('', serverPort))
    print("The server is ready to receive on port {port}.\n".format(port=serverPort))
except Exception as e:
    print("An error occurred on port {port}\n".format(port=serverPort))
    serverSocket.close()
    sys.exit(1)

serverSocket.listen(1)

# handle requests
while True:
    (connectionSocket, address) = serverSocket.accept()
    print("Received connection from {addr}\n".format(addr=address))
    threading.Thread(target=respond, args=(connectionSocket, address)).start()
