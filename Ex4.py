
"""
 HTTP Server Shell
 Author: Barak Gonen and Nir Dweck
 Purpose: Provide a basis for Ex. 4
 Note: The code is written in a simple way, without classes, log files or
 other utilities, for educational purpose
 Usage: Fill the missing functions and constants
"""

# TO DO: import modules
import logging
import os
import socket
# TO DO: set constants
 
QUEUE_SIZE = 10
IP = '127.0.0.1'
PORT = 80
SOCKET_TIMEOUT = 2
MAX_PACKET = 1024
DEFAULT_URL = '/index.html'
WEBROOT = 'C:/Users/user/Downloads/webroot'


REDIRECTION_DICTIONARY = {
    '/moved': '/'
}


logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

FILE_CONTENT = {
    'html': 'text/html; charset=utf-8',
    'jpg':  'image/jpeg',
    'css':  'text/css',
    'js':   'text/javascript; charset=UTF-8',
    'txt':  'text/plain',
    'ico':  'image/x-icon',
    'gif':  'image/jpeg',
    'png':  'image/png'
}

def get_file_data(file_name):
    """
    Get data from file
    :param file_name: the name of the file
    :return: the file data in a string
    """
    try:
        with open(file_name, 'rb') as file:
            data = file.read()
        return data
    except FileNotFoundError:
        logging.error("file not found")
        return None


def handle_client_request(resource, client_socket):
    """
    Check the required resource, generate proper HTTP response and send
    to client
    :param resource: the required resource
    :param client_socket: a socket for the communication with the client
    :return: None
    """
    """ """

    if resource == '' or resource == '/':
        uri = DEFAULT_URL
    else:
        uri = resource

    if uri == '/forbidden':
        response_403 = "HTTP/1.1 403 Forbidden\r\n\r\n"
        client_socket.send(response_403.encode())
        return
    
    if uri == '/error':
        logging.info("ERROR 500 INTERNAL SERVER ERROR")
        response_500 = "HTTP/1.1 500 Internal Server Error\r\n\r\n"
        client_socket.send(response_500.encode())
        return
    
    if uri == '/moved':
        logging.info("ERROR 302 FOUND ")
        response_302 = "HTTP/1.1 302 Found\r\n"
        response_302 += "Location: /\r\n"
        response_302 += "\r\n"
        client_socket.send(response_302.encode())
        return

    logging.debug(f"Requested URI: {uri}")
    filename = os.path.join(WEBROOT, uri.lstrip("/"))    
    logging.debug(f"Looking for file: {filename}")
    logging.debug(f"File exists: {os.path.exists(filename)}")
    data = get_file_data(filename)
    
    if data is None:
        response_404 = "HTTP/1.1 404 NOT FOUND\r\n\r\n"
        client_socket.send(response_404.encode())
        return
    
    #file type:
    if '.' in uri:
        file_type = uri.split('.')[-1]
    else:
        file_type = 'html'

    content_type = FILE_CONTENT.get(file_type)

    if content_type is None:
        content_type = 'application/octet-stream'
        logging.error("Unrecognized content type")

    #content length:
    content_length = len(data)

    # TO DO: check if URL had been redirected, not available or other error
    # code. For example:
    # if uri in REDIRECTION_DICTIONARY:
    #     pass
    #     # TO DO: send 302 redirection response

  
    # TO DO: handle all other headers
    http_header = "HTTP/1.1 200 OK\r\n"
    http_header += f"Content-Type: {content_type}\r\n"
    http_header += f"Content-Length: {content_length}\r\n"
    http_header += "\r\n"

    # TO DO: read the data from the file
    # data = get_file_data(filename)
    # http_header should be encoded before sended
    # data encoding depends on its content. text should be encoded, while files shouldn't
    http_response = http_header.encode() + data
    client_socket.send(http_response)


def validate_http_request(request):
    """
    Check if request is a valid HTTP request and returns TRUE / FALSE and
    the requested URL
    :param request: the request which was received from the client
    :return: a tuple of (True/False - depending if the request is valid,
    the requested resource )
    """

# TO DO: write function
    try:
        lines = request.split('\r\n')
        request_line = lines[0]
        parts = request_line.split(' ')
        
        method = parts[0]
        uri = parts[1]
        http_version = parts[2]

        if method != 'GET':
            return (False, "")
        
        if http_version != 'HTTP/1.1':
            return (False, "")
        
        if len(parts) != 3:
            return (False, "")
        
        return (True, uri)
    except Exception as e:
        logging.error(f"failed to validate the http request {e}")
        return (False, "")

def handle_client(client_socket):
    """
    Handles client requests: verifies client's requests are legal HTTP, calls
    function to handle the requests
    :param client_socket: the socket for the communication with the client
    :return: None
    """
    logging.info('Client connected')
        # TO DO: insert code that receives client request
        # ...
    client_request = client_socket.recv(MAX_PACKET).decode()
    
    valid_http, resource = validate_http_request(client_request)
    if valid_http:
        logging.info('Got a valid HTTP request')
        handle_client_request(resource, client_socket)
    else:
        logging.error('Error: Not a valid HTTP request')
        bad_request_response = "HTTP/1.1 400 BAD REQUEST\r\n\r\n"
        client_socket.send(bad_request_response.encode())            
            
    logging.info('Closing connection')


def main():
    # Open a socket and loop forever while waiting for clients
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server_socket.bind((IP, PORT))
        server_socket.listen(QUEUE_SIZE)
        logging.info("Listening for connections on port %d" % PORT)

        while True:
            client_socket, client_address = server_socket.accept()
            try:
                logging.info("================================================================")
                logging.info('New connection received')
                logging.info("================================================================")
                client_socket.settimeout(SOCKET_TIMEOUT)
                handle_client(client_socket)
            except socket.error as err:
                logging.info('received socket exception - ' + str(err))
            finally:
                client_socket.close()
    except socket.error as err:
        logging.info('received socket exception - ' + str(err))
    finally:
        server_socket.close()


if __name__ == "__main__":
    # Call the main handler function
    main()