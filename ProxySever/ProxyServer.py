#!/usr/bin/env python3
# Lab 5 - HTTP Web Proxy Server (completed skeleton, Python 3)
# Usage:  python3 ProxyServer.py 127.0.0.1
# Then :  http://127.0.0.1:8888/www.example.com

"""
HTTP Proxy Workflow

1. Client sends request
          |
          v
2. Proxy receives request
          |
          v
3. Check cache
     |        |
     |        |
   HIT      MISS
     |        |
     |        v
     |    Contact server
     |        |
     +----> Receive response
                 |
                 v
          Save in cache
                 |
                 v
          Send to client

The goal of this lab is to implement each step
of this workflow using Python sockets.
"""

from socket import *
import os
import sys

if len(sys.argv) <= 1:
    print('Usage : "python ProxyServer.py server_ip"\n'
          '[server_ip : It is the IP Address Of Proxy Server]')
    sys.exit(2)

PORT = 8888
CACHE_DIR = "cache"

'''
## STEP 1
# Create the proxy server.
#
# The proxy listens for incoming connections from web browsers
# or curl clients. Every client request will arrive through
# this socket.
'''
tcpSerSock = socket(AF_INET, SOCK_STREAM)
# Fill in start.
tcpSerSock.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
tcpSerSock.bind((sys.argv[1], PORT))
tcpSerSock.listen(5)
# Fill in end.


def cache_path(url):
    """
    Convert a URL into a safe cache filename.

    Purpose
    -------
    The proxy stores downloaded web pages and files inside
    the cache folder so that future requests can be served
    more quickly.

    URLs often contain characters such as:

        /
        :
        ?

    These characters cannot safely be used inside filenames.

    This function replaces those characters with underscores
    and generates a valid file path.

    Example
    -------
    Input URL:

        127.0.0.1:8081/hello.txt

    Generated cache file:

        cache/127.0.0.1_8081_hello.txt

    Parameters
    ----------
    url : str
        The requested URL that the client wants to access.

    Returns
    -------
    str
        The full path of the cache file where the response
        should be stored or retrieved.
    """

    # Replace characters that are unsuitable for filenames.
    safe = (
        url.replace("/", "_")
           .replace("?", "_")
           .replace(":", "_")
    )

    # Build the complete cache file path.
    return os.path.join(
        CACHE_DIR,
        safe or "index"
    )


while 1:
    # ============================================================
    # STEP 2 - Accept a Client Connection
    # ============================================================
    #
    # At this point the proxy is already listening on port 8888.
    #
    # The proxy now waits for a web browser or curl client
    # to connect.
    #
    # Example:
    #
    #     curl.exe http://127.0.0.1:8888/127.0.0.1:8081/hello.txt
    #
    # Request Flow:
    #
    #     Client
    #        |
    #        v
    #     Proxy Server
    #
    # The accept() function pauses the program until a client
    # connects.
    #
    # Once a connection is established:
    #
    #     tcpCliSock
    #         Socket used to communicate with the client
    #
    #     addr
    #         Client IP address and port number
    #
    # Example:
    #
    #     ('127.0.0.1', 54321)
    #
    # ============================================================

    print('Ready to serve...')

    # Wait for a client connection.
    tcpCliSock, addr = tcpSerSock.accept()

    print('Received a connection from:', addr)


    # ============================================================
    # STEP 3 - Receive the HTTP Request
    # ============================================================
    #
    # After the connection is established, the proxy receives
    # the client's HTTP request.
    #
    # Example request:
    #
    #     GET /127.0.0.1:8081/hello.txt HTTP/1.1
    #
    # recv(4096)
    # ----------
    # Read up to 4096 bytes from the client socket.
    #
    # decode('utf-8', 'ignore')
    # -------------------------
    # Convert the received bytes into readable text.
    #
    # The complete request is stored in the variable:
    #
    #     message
    #
    # ============================================================

    message = tcpCliSock.recv(4096).decode(
        'utf-8',
        'ignore'
    )

    # If no data was received, close the connection and
    # wait for the next client.
    if not message:
        tcpCliSock.close()
        continue

    # Display the first line of the HTTP request.
    #
    # Example output:
    #
    #     GET /127.0.0.1:8081/hello.txt HTTP/1.1
    #
    print(message.split('\n')[0])

    # Extract the URL from the request line.
    '''
    # STEP 3
    # Extract the target website and file from the HTTP request.
    #
    # Example request:
    #   GET /127.0.0.1:8081/hello.txt HTTP/1.1
    #
    # We need to determine:
    #   Host = 127.0.0.1
    #   Port = 8081
    #   Path = /hello.txt
    
    '''
    # Browsers configured to use a proxy send:  GET http://host/path HTTP/1.1
    # A browser typing the address by hand sends: GET /host/path HTTP/1.1
    target = message.split()[1]
    if target.startswith("http://"):
        target = target[len("http://"):]
    target = target.lstrip("/")
    hostn = target.split("/")[0]
    path = "/" + target.split("/", 1)[1] if "/" in target else "/"

    # A port may be given as host:port (useful for testing without root)

    '''
    # Some URLs contain a custom port number.
    #
    # Example:
    #   127.0.0.1:8081
    #
    # Split this into:
    #   host_only = 127.0.0.1
    #   port = 8081
    #
    # If no port is provided, use the standard HTTP port (80).
    '''

    if ":" in hostn:
        host_only, port_str = hostn.split(":", 1)
        port = int(port_str)
    else:
        host_only, port = hostn, 80

    filetouse = cache_path(target)
    print(filetouse)

    try:
        # Check whether the file exists in the cache
        '''
        # STEP 4
        # Look for a cached copy of the requested object.
        #
        # Cache Hit:
        #   File already exists in cache.
        #   We can send it immediately.
        #
        # Cache Miss:
        #   File is not found.
        #   We must contact the actual web server.
        '''
        f = open(filetouse, "rb")
        outputdata = f.read()
        f.close()
        # ProxyServer finds a cache hit and generates a response message
        '''
        # CACHE HIT
        #
        # The requested file was found locally.
        # No network connection to the web server is required.
        #
        # Send the cached response directly back to the client.
        
        '''
        # Fill in start.
        tcpCliSock.sendall(outputdata)
        # Fill in end.
        print('Read from cache')

    # Error handling for file not found in cache
    except IOError:
        # Create a socket on the proxy server
        '''
        # Create a new socket for communicating with
        # the web server.
        #
        # Remember:
        #   tcpCliSock = proxy <-> client
        #   c          = proxy <-> web server
        
        '''
        # Fill in start.
        c = socket(AF_INET, SOCK_STREAM)
        # Fill in end.
        print(hostn)
        try:
            # Connect to the socket to port 80
            '''
            # STEP 5
            # Connect to the destination web server.
            #
            # Example:
            #   127.0.0.1:8081
            #   www.example.com:80
            #
            # The proxy now acts as a client.
            '''
            # Fill in start.
            c.settimeout(10)
            c.connect((host_only, port))
            # Fill in end.

            # Ask the origin server for the file requested by the client.
            '''
            # STEP 6
            # Forward the client's request to the web server.
            #
            # Browser ----> Proxy ----> Web Server
            #
            # The proxy creates its own HTTP GET request and
            # sends it to the origin server.
            '''
            # HTTP/1.0 plus Connection: close means the server closes the
            # connection when it has finished, which is how we know we are done.
            request = ("GET " + path + " HTTP/1.0\r\n"
                       "Host: " + hostn + "\r\n"
                       "Connection: close\r\n\r\n")
            c.sendall(request.encode())

            # Read the response into buffer
            '''
            # STEP 7
            # Receive the response from the web server.
            #
            # Data may arrive in multiple chunks.
            # Keep reading until the server closes
            # the connection.
            #
            # Store everything inside 'buffer'.
            '''
            # Fill in start.
            buffer = b""
            while True:
                data = c.recv(4096)
                if not data:
                    break
                buffer += data
            # Fill in end.

            # Send the response to the client, and save a copy in the cache.
            '''
            # STEP 8
            # Forward the web server's response back to the client.
            #
            # Client <- Proxy <- Web Server
            #
            # The client receives the webpage, image,
            # or file exactly as if it came directly
            # from the server.
            
            '''
            # Only a 200 response is worth caching: storing a 404 would serve
            # that error from the cache for ever, even after the page appears.
            '''
            # STEP 9
            # Save successful responses in the cache.
            #
            # Only cache:
            #   HTTP 200 OK
            #
            # Do NOT cache:
            #   HTTP 404 Not Found
            #
            # Otherwise the proxy may continue serving an
            # old error page even after the file becomes available.

            '''
            tcpCliSock.sendall(buffer)
            status_line = buffer.split(b"\r\n", 1)[0]
            if b" 200 " in status_line:
                os.makedirs(CACHE_DIR, exist_ok=True)
                tmpFile = open(filetouse, "wb")
                # Fill in start.
                tmpFile.write(buffer)
                # Fill in end.
                tmpFile.close()
            else:
                print("Not cached:", status_line.decode('utf-8', 'ignore'))
            c.close()
        except Exception as e:
            print("Illegal request:", e)
            # HTTP response message for file not found
            '''
            # STEP 10
            # Something went wrong while contacting
            # the web server.
            #
            # Return a simple HTTP 404 page so the
            # browser receives a valid response instead
            # of the proxy crashing.
            '''
            # Fill in start.
            tcpCliSock.sendall(b"HTTP/1.0 404 Not Found\r\n"
                               b"Content-Type: text/html\r\n\r\n"
                               b"<html><body><h1>404 Not Found</h1>"
                               b"<p>The proxy could not fetch that object.</p>"
                               b"</body></html>")
            # Fill in end.

    # Close the client socket
    tcpCliSock.close()
# Fill in start.
tcpSerSock.close()
# Fill in end.
