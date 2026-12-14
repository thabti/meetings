#!/usr/bin/env python3
"""Tiny TCP relay: meeting.local:80 -> 127.0.0.1:8765.
launchd (root) owns the port-80 sockets and hands them to this process, which runs as
the unprivileged user "nobody" and never touches any files. It only forwards bytes.
"""
import ctypes
import os
import socket
import threading

TARGET = ("127.0.0.1", 8765)


def launchd_sockets(name=b"Listener"):
    libc = ctypes.CDLL(None)
    fds = ctypes.POINTER(ctypes.c_int)()
    cnt = ctypes.c_size_t(0)
    if libc.launch_activate_socket(name, ctypes.byref(fds), ctypes.byref(cnt)) != 0:
        return []
    return [socket.socket(fileno=fds[i]) for i in range(cnt.value)]


def pipe(src, dst):
    try:
        while True:
            data = src.recv(65536)
            if not data:
                break
            dst.sendall(data)
    except OSError:
        pass
    finally:
        for s in (src, dst):
            try:
                s.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


def handle(client):
    try:
        upstream = socket.create_connection(TARGET, timeout=5)
        upstream.settimeout(None)
    except OSError:
        msg = b"Meeting dashboard is not running. Start it with: meetings on\n"
        client.sendall(b"HTTP/1.1 503 Service Unavailable\r\nContent-Type: text/plain\r\nContent-Length: "
                       + str(len(msg)).encode() + b"\r\nConnection: close\r\n\r\n" + msg)
        client.close()
        return
    threading.Thread(target=pipe, args=(upstream, client), daemon=True).start()
    pipe(client, upstream)
    client.close()
    upstream.close()


def serve(listener):
    while True:
        conn, _ = listener.accept()
        threading.Thread(target=handle, args=(conn,), daemon=True).start()


if __name__ == "__main__":
    listeners = launchd_sockets()
    if not listeners and os.environ.get("RELAY_TEST_PORT"):  # local testing only
        s = socket.socket()
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(("127.0.0.1", int(os.environ["RELAY_TEST_PORT"])))
        s.listen(64)
        listeners = [s]
    if not listeners:
        raise SystemExit("no sockets from launchd")
    for l in listeners[1:]:
        threading.Thread(target=serve, args=(l,), daemon=True).start()
    serve(listeners[0])
