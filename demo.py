"""Exercise the browser's own validation and POST decision using Node.js."""
import subprocess
import threading
from pathlib import Path

from server import create_server


def main():
    with create_server(0, 400) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f'http://127.0.0.1:{server.server_port}/api/register'
            print('Simulated WAN RTT = 400 ms per POST. Node startup excluded.', flush=True)
            subprocess.run(['node', 'benchmark.js', url], cwd=Path(__file__).parent,
                           check=True, timeout=25)
        finally:
            server.shutdown()
            thread.join()


if __name__ == '__main__':
    main()
