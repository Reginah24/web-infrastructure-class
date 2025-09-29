# Import required libraries
# Built-in HTTP server in Python
from http.server import BaseHTTPRequestHandler, HTTPServer
import json      # To send/receive data in JSON format
import base64    # To decode Base64-encoded credentials (Basic Auth)

#  A list of rides to act as our DB for now
rides = [{"id": 1, "passenger": "Seth",
          "pickup": "Kigali", "rider": "Nformi"}]

# User database with multiple users for Basic Authentication
USERS = {
    "admin": "secret",
    "driver": "pass123"
}


# Helper function: check_auth
# --------------------------
def check_auth(header):
    """
    Checks if the Authorization header contains valid credentials.
    """
    # If no header OR it doesn't start with "Basic", reject
    if not header or not header.startswith("Basic "):
        return False

    # Extract the Base64 part from the header ("Basic abc123...")
    encoded = header.split(" ")[1]

    # Decode Base64 into "username:password"
    decoded = base64.b64decode(encoded).decode()

    # Split into username and password
    user, pw = decoded.split(":")

    # Return True if user exists and password matches
    return user in USERS and USERS[user] == pw


# --------------------------
# Request Handler Class
# --------------------------
class SecureHandler(BaseHTTPRequestHandler):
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
        self.end_headers()                                  # End headers section

    # Handle GET requests
    def do_GET(self):
        # If the client is asking for /rides
        if self.path == "/rides":
            # Get Authorization header from the request
            auth = self.headers.get("Authorization")

            # Check credentials
            if not check_auth(auth):
                # If invalid respond with 401 Unauthorized
                self.send_response(401)
                self.send_header("WWW-Authenticate",
                                 'Basic realm="Access to /rides"')  # Tells client it needs to send Basic Auth
                self.end_headers()
                self.wfile.write(json.dumps(
                    {"error": "Unauthorized"}).encode())
                return  # Stop here

            # If valid credentials, send list of rides
            self._set_headers()
            self.wfile.write(json.dumps(rides).encode())

        # If the client is asking for something else, 404 Not Found
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Not Found"}).encode())

    # Handle POST requests
    def do_POST(self):
        # If the client is posting to /rides
        if self.path == "/rides":
            # Get Authorization header from the request
            auth = self.headers.get("Authorization")

            # Check credentials
            if not check_auth(auth):
                # If invalid respond with 401 Unauthorized
                self.send_response(401)
                self.send_header("WWW-Authenticate",
                                 'Basic realm="Access to /rides"')  # Tells client it needs to send Basic Auth
                self.end_headers()
                self.wfile.write(json.dumps(
                    {"error": "Unauthorized"}).encode())
                return  # Stop here

            # If valid credentials, process the new ride data
            try:
                # Get the length of the incoming data
                content_length = int(self.headers.get('Content-Length', 0))
                # Read the data
                post_data = self.rfile.read(content_length)
                # Parse JSON data
                ride_data = json.loads(post_data.decode('utf-8'))
                
                # Generate new ID (simple increment)
                new_id = max([ride["id"] for ride in rides]) + 1 if rides else 1
                
                # Create new ride with required fields
                new_ride = {
                    "id": new_id,
                    "passenger": ride_data.get("passenger", ""),
                    "pickup": ride_data.get("pickup", ""),
                    "rider": ride_data.get("rider", "")
                }
                
                # Add to rides list
                rides.append(new_ride)
                
                # Return the created ride with 201 status
                self._set_headers(201)
                self.wfile.write(json.dumps(new_ride).encode())
                
            except json.JSONDecodeError:
                # If JSON is invalid, return 400 Bad Request
                self._set_headers(400)
                self.wfile.write(json.dumps({"error": "Invalid JSON data"}).encode())
            except Exception as e:
                # If any other error, return 500 Internal Server Error
                self._set_headers(500)
                self.wfile.write(json.dumps({"error": "Internal server error"}).encode())

        # If the client is posting to something else, 404 Not Found
        else:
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
        ("", port), SecureHandler)   # Bind server to port + handler class
    # Info message in console
    print(f"Server running at http://localhost:{port}")
    server.serve_forever()   # Keep the server running forever (until stopped)


# --------------------------
# Entry Point
# --------------------------
if __name__ == "__main__":
    run()


# Test with:
# GET rides: curl -u admin:secret http://localhost:8000/rides
# POST new ride: curl -u admin:secret -X POST -H "Content-Type: application/json" -d '{"passenger":"John","pickup":"Airport","rider":"Jane"}' http://localhost:8000/rides
# For wrong credentials:
# curl -u admin:wrongpass http://localhost:8000/rides
# Test with driver user: curl -u driver:pass123 http://localhost:8000/rides
