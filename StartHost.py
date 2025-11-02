import socketserver
import http.server
import os

def startHost():

    PORT = 8000
    DIRECTORY = "./AllFolders/GeneratedHTML/"  # Replace with the directory containing output.html

    try:
        os.chdir(DIRECTORY)  # Change the current working directory to the specified directory
        Handler = http.server.SimpleHTTPRequestHandler
        httpd = socketserver.TCPServer(("", PORT), Handler)
        print(f"Server started at port {PORT}")
        httpd.serve_forever()
        

    except Exception as e:
        print(f"Error starting server: {e}")
      
    except KeyboardInterrupt:
        print("Shutting down the server")
        httpd.shutdown()
        httpd.server_close()

startHost()
