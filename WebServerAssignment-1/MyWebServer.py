import socket
import sys
import threading
import os
from datetime import datetime

serverPort = 8888
serverSocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

def respond(connectionSocket, address):
    request = connectionSocket.recv(1024).decode()

    ###### Fill in Start ######
    lines = request.split("\r\n")
    for line in lines:
        print(line)

    # Get HTTP request from lines
    request = lines[0] # GET /index.html HTTP/1.1
    request_line = lines[0].split() # ['GET', '/index.html' 'HTTP/1.1']
    request_method = request_line[0] # GET

    # Get file
    file_requested = request_line[1].split() # ['/index.html']
    file_name = file_requested[0].split('/')[1] # index.html
    
    # print(file_requested)
    # print(file_name)

    # Get current date
    now = datetime.now()
    timezone = "EDT"
    date_time_now = now.strftime(f'%a, %d %b %Y %H:%M:%S {timezone}') # formats variable now into a string

    # print(date_time_now)

    # Get if-modified-since header
    if_modified_text = "If-Modified-Since"
    for line in lines:
        if line.startswith(if_modified_text):
            if_modified_since = line.split(":", 1)[1].strip()  
            # print(if_modified_since)
            ifs_date_time = datetime.strptime(if_modified_since, f'%a, %d %b %Y %H:%M:%S {timezone}') # parses string into datetime object

    if request_method == "GET":
        # lookS for file in local folder and get its last-modified time
        if os.path.isfile(file_name):
            with open(file_name, "r") as file:
                file_content = file.read()
                last_modified_date_time = datetime.fromtimestamp(os.path.getmtime(file_name)) # gets last_modified time of file
                str_last_modified_date_time = last_modified_date_time.strftime(f'%a, %d %b %Y %H:%M:%S {timezone}') # formats variable last_modified_date_time into a string
            try: # try/except block in case error occurs if If-Modified-Since header is not in the request
                # check that ifs header is greater than lm header, if so then respond with 304
                if ifs_date_time > last_modified_date_time:
                    response = (
                        'HTTP/1.1 304 Not Modified\r\n'
                        f"Date: {date_time_now}\r\n"
                        "Server: MyWebServer\r\n"
                        f"Content-Length: 0\r\n"
                        "\r\n"
                )
                else:
                    #respond with 200 if condition is false
                    response = (
                        'HTTP/1.1 200 OK\r\n'
                        f"Date: {date_time_now}\r\n"
                        "Server: MyWebServer\r\n"
                        f"Last Modified: {str_last_modified_date_time}\r\n"
                        f"Content-Length: {len(file_content)}\r\n"
                        "\r\n"
                        f"{file_content}"
                )
            except:
                # if try block doesnt work, just respond with 200 
                response = (
                'HTTP/1.1 200 OK\r\n'
                    f"Date: {date_time_now}\r\n"
                    "Server: MyWebServer\r\n"
                    f"Last Modified: {str_last_modified_date_time}\r\n"
                    f"Content-Length: {len(file_content)}\r\n"
                    "\r\n"
                    f"{file_content}"
                )
        else:
            # if file isnt found, respond with 404
            body = "HTTP/1.1 404 Not Found"
            response = (
                "HTTP/1.1 404 Not Found\r\n"
                f"Date: {date_time_now}\r\n"
                "Server: MyWebServer\r\n"
                f"Content-Length: {len(body)}\r\n"
                "Connection: close\r\n"
                "\r\n"
                f"{body}"
            )
    # respond with 200. File content will not be in response
    elif request_method == "HEAD":
        if os.path.isfile(file_name):
            with open(file_name, "r") as file:
                file_content = file.read()
                last_modified_date_time = datetime.fromtimestamp(os.path.getmtime(file_name)) # gets last_modified time of file
                str_last_modified_date_time = last_modified_date_time.strftime('%a, %d %b %Y %H:%M:%S %Z') # formats variable last_modified_date_time into a string
            try: # try/except block in case error occurs if If-Modified-Since header is not in the request
                if ifs_date_time > last_modified_date_time:
                    response = (
                        'HTTP/1.1 304 Not Modified\r\n'
                        f"Date: {date_time_now}\r\n"
                        "Server: MyWebServer\r\n"
                        f"Content-Length: 0\r\n"
                        "\r\n"
                )
                else:
                    #respond with 200 if condition is false
                    response = (
                        'HTTP/1.1 200 OK\r\n'
                        f"Date: {date_time_now}\r\n"
                        "Server: MyWebServer\r\n"
                        f"Content-Length: 0\r\n"
                        "\r\n"
                    )
            except:
                response = (
                    'HTTP/1.1 200 OK\r\n'
                    f"Date: {date_time_now}\r\n"
                    "Server: MyWebServer\r\n"
                    f"Content-Length: 0\r\n"
                    "\r\n"
                )
        else:
            response = (
                "HTTP/1.1 404 Not Found\r\n"
                f"Date: {date_time_now}\r\n"
                "Server: MyWebServer\r\n"
                f"Content-Length: 0\r\n"
                "\r\n"
            )

    # if there's any other requests other than the ones implemented, respond with 501
    else:
        body = ("HTTP/1.1 501 NOT IMPLEMENTED")
        response = (
            'HTTP/1.1 501 NOT IMPLEMENTED\r\n'
            f"Date: {date_time_now}\r\n"
            "Server: MyWebServer\r\n"
            f"Content-Length: {len(body)}\r\n"
            "\r\n"
            f"{body}"
        )
    # print response
    if file_name == "":
        print("Please include file name in URL")
    else:
        print(f"RESPONSE:\n{response}")


    connectionSocket.send(response.encode())
    connectionSocket.close()
    ###### Fill in End ######

    return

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