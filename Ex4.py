"""
 HTTP Server - POST & GET commands
 Author: Ariel Melamed
 Purpose: Act as a server and recive commnads from the web
 that is the client 
 Abilities: GET and POST commands acording to the client
 Upload images, clac next, clac the area of a triangle and open photos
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
MAX_PACKET = 1985
DEFAULT_URL = '/index.html'
WEBROOT = 'webroot'


REDIRECTION_DICTIONARY = {
    '/moved': '/'
}


FILE_CONTENT = {
    'html': 'text/html; charset=utf-8',
    'jpg': 'image/jpeg',
    'css': 'text/css',
    'js': 'text/javascript; charset=UTF-8',
    'txt': 'text/plain',
    'ico': 'image/x-icon',
    'gif': 'image/jpeg',
    'png': 'image/png'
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


def handle_client_request(resource, client_socket, full_request, method):
    """
    Check the required resource, generate proper HTTP response and send
    to client
    """

    if resource == '' or resource == '/':
        uri = DEFAULT_URL
    else:
        uri = resource
    try:
        if uri == '/forbidden':
            response_403 = "HTTP/1.1 403 Forbidden\r\n\r\n"
            client_socket.send(response_403.encode())
            return

        if uri == '/error':
            logging.info("ERROR 500 INTERNAL SERVER ERROR")
            response_500 = "HTTP/1.1 500 Internal Server Error\r\n\r\n"
            client_socket.send(response_500.encode())
            return

        if uri in REDIRECTION_DICTIONARY:
            new_location = REDIRECTION_DICTIONARY[uri]
            logging.info(f"REDIRECT 302: {uri} to {new_location}")
            response_302 = "HTTP/1.1 302 Found\r\n"
            response_302 += f"Location: {new_location}\r\n"
            response_302 += "\r\n"
            client_socket.send(response_302.encode())
            return

        if uri.startswith('/calculate-next?'):
            try:
                num = int(uri.split('=')[1])
            except Exception as e:
                print(f"BAD REQUEST 400 {e}")

            logging.info(f"the num is {num}")
            num = num + 1
            logging.info(f"the next num is {num}")
            response = str(num)
            http_header = "HTTP/1.1 200 OK\r\n"
            http_header += f"Content-Type: text/plain\r\n"
            http_header += f"Content-Length: {len(response)}\r\n"
            http_header += "\r\n"

            http_response = http_header + response
            client_socket.send(http_response.encode())
            return

        if uri.startswith('/calculate-area?'):
            parts2 = uri.split('?')[1].split('&')
            width = parts2[0].split("=")[1]
            height = parts2[1].split("=")[1]

            try:
                height = int(height)
                width = int(width)
                logging.info(f"the width is {width}")
                logging.info(f"the height is {height}")

            except Exception as e:
                print(f"BAD REQUEST 400 {e}")

            area = (height * width) / 2
            response = str(area)
            http_header = "HTTP/1.1 200 OK\r\n"
            http_header += f"Content-Type: text/plain\r\n"
            http_header += f"Content-Length: {len(response)}\r\n"
            http_header += "\r\n"

            http_response = http_header + response
            client_socket.send(http_response.encode())
            return

        if uri.startswith('/upload?') and method == 'POST':
            try:
                file_name = uri.split('=')[1]
            except Exception as e:
                print(f"BAD REQUEST 400 {e}")

            body_start = full_request.find('\r\n\r\n') + 4
            file_data = full_request[body_start:]

            if not os.path.exists('upload'):
                os.makedirs('upload')

            file_path = os.path.join('upload', file_name)

            with open(file_path, 'wb') as f:
                f.write(file_data.encode())

            response_200 = "HTTP/1.1 200 OK\r\n\r\n"
            client_socket.send(response_200.encode())
            logging.info(f"File {file_name} uploaded successfully")
            return

        if uri.startswith('/image?'):
            try:
                image_name = uri.split('=')[1]
            except Exception as e:
                print(f"BAD REQUEST 400 {e}")
                return
            image_path = os.path.join('upload', image_name)
            image_data = get_file_data(image_path)

            if image_data is None:
                response_404 = "HTTP/1.1 404 NOT FOUND\r\n\r\n"
                client_socket.send(response_404.encode())
                logging.error(f"Image {image_name} not found")
                return

            if '.' in image_name:
                file_type = image_name.split('.')[-1]
            else:
                file_type = 'jpg'

            content_type = FILE_CONTENT.get(file_type,
                                            'application/octet-stream')
            content_length = len(image_data)

            http_header = "HTTP/1.1 200 OK\r\n"
            http_header += f"Content-Type: {content_type}\r\n"
            http_header += f"Content-Length: {content_length}\r\n"
            http_header += "\r\n"

            http_response = http_header.encode() + image_data
            client_socket.send(http_response)
            logging.info(f"Image {image_name} sent successfully")
            return
    except Exception as e:
        logging.error(f"failed to complete the error check: {e}")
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

    if '.' in uri:
        file_type = uri.split('.')[-1]
    else:
        file_type = 'html'

    content_type = FILE_CONTENT.get(file_type)

    if content_type is None:
        content_type = 'application/octet-stream'
        logging.error("Unrecognized content type")

    content_length = len(data)

    http_header = "HTTP/1.1 200 OK\r\n"
    http_header += f"Content-Type: {content_type}\r\n"
    http_header += f"Content-Length: {content_length}\r\n"
    http_header += "\r\n"

    http_response = http_header.encode() + data
    client_socket.send(http_response)


def validate_http_request(request):
    """
    Check if request is a valid HTTP request and returns if the request is a
    GET or POST command
    """

    try:
        lines = request.split('\r\n')
        request_line = lines[0]
        parts = request_line.split(' ')

        method = parts[0]
        uri = parts[1]
        http_version = parts[2]

        if method != 'GET' and method != 'POST':
            return (False, "")

        if http_version != 'HTTP/1.1':
            return (False, "")

        if len(parts) != 3:
            return (False, "")

        return (True, uri, method)
    except Exception as e:
        logging.error(f"failed to validate the http request {e}")
        return (False, "", "")


def handle_client(client_socket):
    """Handles client requests - verifies the client's HTTP requests"""
    logging.info('Client connected')

    client_request = client_socket.recv(MAX_PACKET).decode()

    valid_http, resource, method = validate_http_request(client_request)
    if valid_http:
        logging.info('Got a valid HTTP request')
        handle_client_request(resource, client_socket, client_request, method)
    else:
        logging.error('Error: Not a valid HTTP request')
        bad_request_response = "HTTP/1.1 400 BAD REQUEST\r\n\r\n"
        client_socket.send(bad_request_response.encode())

    logging.info('Closing connection')


def main():
    """Main function to start the HTTP server"""
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server_socket.bind((IP, PORT))
        server_socket.listen(QUEUE_SIZE)
        logging.info("Listening for connections on port %d" % PORT)

        while True:
            client_socket, client_address = server_socket.accept()
            try:
                logging.info("==============================================")
                logging.info('New connection received')
                logging.info("==============================================")
                client_socket.settimeout(SOCKET_TIMEOUT)
                handle_client(client_socket)
            except socket.error as err:
                logging.info('received socket exception - ' + str(err))
            finally:
                client_socket.close()
    except socket.error as err:
        logging.info('encountered a socket problom: ' + str(err))
    finally:
        server_socket.close()


logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

if __name__ == "__main__":
    main()