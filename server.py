import json
from http.server import BaseHTTPRequestHandler, HTTPServer
import os

def load_users():
    with open("users.json", "r") as f:
        return json.load(f)["users"]

def save_users(users):
    with open("users.json", "w") as f:
        json.dump({"users": users}, f, indent=4)

users = load_users()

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
    "/login": {"title": "Form Page", "body": open("form.html").read()},
    "/signup": {"title": "Signup Page", "body": open("signup.html").read()}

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
            username = params.get("username", "")
            password = params.get("password", "")

            referer = self.headers.get("Referer", "")
            is_signup = "/signup" in referer

            global users
            if is_signup:
                # Signup logic
                if any(user["username"] == username for user in users):
                    message = self.load_template("Signup Failed", "Username already exists.")
                    self.send_response(200)
                    self.send_header("Content-type", "text/html")
                    self.end_headers()
                    self.wfile.write(bytes(message, "utf-8"))
                else:
                    users.append({"username": username, "password": password})
                    save_users(users)
                    message = self.load_template("Signup Successful", f"Account created for {username}. You can now <a href='/login'>login</a>.")
                    self.send_response(200)
                    self.send_header("Content-type", "text/html")
                    self.end_headers()
                    self.wfile.write(bytes(message, "utf-8"))
            else:
                # Login logic
                for user in users:
                    if user["username"] == username and user["password"] == password:
                        message = self.load_template("Login Successful", f"Welcome back, {username}!")
                        self.send_response(200)
                        self.send_header("Content-type", "text/html")
                        self.end_headers()
                        self.wfile.write(bytes(message, "utf-8"))
                        return
                message = self.load_template("Login Failed", "Invalid username or password.")
                self.send_response(302)
                self.send_header("Location", "/form")
                self.end_headers()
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