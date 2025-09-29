# Import required libraries
# Built-in HTTP server in Python
from http.server import BaseHTTPRequestHandler, HTTPServer
import json  # To send/receive data in JSON format

# A list of rides to act as our DB for now
rides = [{"id": 1, "passenger": "Darcy",
          "pickup": "Kigali", "rider": "Kethia"}]


# --------------------------
# Request Handler Class
# --------------------------
class SimpleHandler(BaseHTTPRequestHandler):
    """
    Handles incoming HTTP requests.
    Every time a client calls our server, this class decides how to respond.
    """

    # Utility method to set headers for JSON responses
    def _set_headers(self, status=200):
        # HTTP status code (200 OK, 404 Not Found, etc.)
        self.send_response(status)
        # Tell client we're sending JSON
        self.send_header("Content-Type", "application/json")
        self.end_headers()  # End headers section

    # Handle GET requests
    def do_GET(self):
        # If the client is asking for /rides
        if self.path == "/rides":
            # /menu /products/items
            self._set_headers()
            # Send list of rides in JSON format
            self.wfile.write(json.dumps(rides).encode())
        else:
            # If the client is asking for something else, respond with 404
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Not Found"}).encode())


# --------------------------
# Run the Server
# --------------------------
def run(port=8000):
    """
    Start the server on the given port (default = 8000).
    """
    server = HTTPServer(
        ("", port), SimpleHandler)  # Bind server to port + handler class
    # Info message in console
    print(f"Server running at http://localhost:{port}")
    server.serve_forever()  # Keep the server running forever (until stopped)


# --------------------------
# Entry Point
# --------------------------
if __name__ == "__main__":
    run()
