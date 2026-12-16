"""Small in-memory Redis-compatible server for local Windows development (no Redis or Docker needed).

Holds only rate-limit counters and cached answers, so losing the data on restart is harmless.
Do not use in production: run real Redis there.
"""
from fakeredis import TcpFakeServer

if __name__ == "__main__":
    TcpFakeServer.allow_reuse_address = False
    server = TcpFakeServer(("127.0.0.1", 6379), server_type="redis", server_version=(7, 4))
    server.daemon_threads = True
    print("redis-lite listening on 127.0.0.1:6379", flush=True)
    server.serve_forever()
