import socket
import uvicorn
from pathlib import Path

def find_free_port(start_port=8001, max_port=8100):
    """Find the first available port starting from start_port."""
    for port in range(start_port, max_port + 1):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    raise RuntimeError("No free port found between 8001 and 8100")

if __name__ == "__main__":
    port = find_free_port(8001, 8010)  # try ports 8001–8010
    print(f"✅ Starting API server on port {port}")

    # Save the chosen port to a file
    Path("server_port.txt").write_text(str(port))
    print(f"📄 Port number written to server_port.txt")

    # Start FastAPI app on that port
    uvicorn.run("api_server:app", host="127.0.0.1", port=port, reload=True)
