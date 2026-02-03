from http.server import BaseHTTPRequestHandler, HTTPServer
import json

routes = {
    "/": {"title": "Home", "body": "Blade's house"},
    "/about": {"title": "About", "body": "More about Blade"},
    "/contact": {"title": "Contact", "body": "Bittorrent contact info"},
    "/what_is_ben?": {"title": "What is Ben?", "body": "Ben is a good boy"},
    "/api/data": {
        "user": {
            "id": 42,
            "name": "Blade",
            "role": "Admin",
            "interests": ["Networking", "Python", "Open Source"]
        },
        "server_status": {
            "uptime_seconds": 123456,
            "active_connections": 5,
            "features": ["REST API", "HTML Pages", "Custom Routing"]
        },
        "message": "Welcome to the Networking Example API!"
    },
    "/form": {"title": "Form Page", "body": open("form.html").read()}
}

class MyServer(BaseHTTPRequestHandler):
    def load_template(self, title, body):
        with open("template.html", "r") as file:
            template = file.read()
        message = template.replace("##title##", title).replace("##body##", body)
        return message

    def do_GET(self):
        if self.path in routes:
            if self.path.startswith("/api/"):
                self.send_response(200)
                self.send_header("Content-type", "application/json")
                self.end_headers()
                message = json.dumps(routes[self.path])
                self.wfile.write(bytes(message, "utf-8"))
                return
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            message = self.load_template(routes[self.path]["title"], routes[self.path]["body"])
            self.wfile.write(bytes(message, "utf-8"))
        else:
            self.send_response(404)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            message = self.load_template("404 Not Found", "The page you are looking for does not exist.")
            self.wfile.write(bytes(message, "utf-8"))
    def do_POST(self):
        if self.path == "/post":
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            params = dict(x.split('=') for x in post_data.split('&'))
            username = params.get('username', 'Guest')

            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            message = self.load_template("Form Submitted", f"Hello, {username}! Your form has been submitted.")
            self.wfile.write(bytes(message, "utf-8"))
        else:
            self.send_response(404)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            message = self.load_template("404 Not Found", "The page you are looking for does not exist.")
            self.wfile.write(bytes(message, "utf-8"))


if __name__ == "__main__":
    webServer = HTTPServer(("localhost", 5000), MyServer)
    print("Server started http://localhost:5000")
    try:
        webServer.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        webServer.server_close()
        print("Server stopped.")