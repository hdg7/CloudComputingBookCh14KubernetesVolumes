from http.server import BaseHTTPRequestHandler, HTTPServer
import os
from datetime import datetime

class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        # Define the path to the mounted volume
        volume_path = '/mnt/data'

        # Get the current date
        date_str = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')

        # Define the path for the new file
        file_path = os.path.join(volume_path, f"{date_str}.txt")

        # Create an empty file
        with open(file_path, 'w') as file:
            pass

        # Respond to the request
        self.send_response(200)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(f"Created file: {file_path}".encode())

def run(server_class=HTTPServer, handler_class=RequestHandler, port=8080):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f'Starting httpd on port {port}...')
    httpd.serve_forever()

if __name__ == "__main__":
    run()
