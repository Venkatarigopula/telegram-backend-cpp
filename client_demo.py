#!/usr/bin/env python3
"""
client_demo.py — Demo client for MiniTelegram backend.

Usage:
    python3 client_demo.py

Requires the server running on localhost:8080:
    ./build/minitelegram --port 8080 --db ./data/chat.db
"""

import socket
import json
import time

HOST = "127.0.0.1"
PORT = 8080


def send_request(sock, payload: dict) -> dict:
    data = json.dumps(payload) + "\n"
    sock.sendall(data.encode())
    response = b""
    while True:
        chunk = sock.recv(4096)
        response += chunk
        if b"\n" in response:
            break
    return json.loads(response.decode().strip())


def demo():
    with socket.create_connection((HOST, PORT)) as s:
        print("=" * 50)
        print("  MiniTelegram Client Demo")
        print("=" * 50)

        # ── Register ──────────────────────────────────────────
        print("\n[1] Register alice")
        r = send_request(s, {"action": "register", "username": "alice", "password": "Password123"})
        print("   →", r)

        print("\n[2] Register bob")
        r = send_request(s, {"action": "register", "username": "bob", "password": "Password456"})
        print("   →", r)

        # ── Login ─────────────────────────────────────────────
        print("\n[3] Alice logs in")
        r = send_request(s, {"action": "login", "username": "alice", "password": "Password123"})
        print("   →", r)
        alice_token = r.get("data", {}).get("token", "")

        print("\n[4] Bob logs in")
        r = send_request(s, {"action": "login", "username": "bob", "password": "Password456"})
        print("   →", r)
        bob_token = r.get("data", {}).get("token", "")

        # ── Create chat ───────────────────────────────────────
        print("\n[5] Alice creates group chat")
        r = send_request(s, {"action": "create_chat", "token": alice_token, "name": "Friends", "type": "GROUP"})
        print("   →", r)
        chat_id = r.get("data", {}).get("chat_id", 1)

        # ── Join chat ─────────────────────────────────────────
        print("\n[6] Bob joins the chat")
        r = send_request(s, {"action": "join_chat", "token": bob_token, "chat_id": chat_id})
        print("   →", r)

        # ── Send messages ─────────────────────────────────────
        print("\n[7] Alice sends a message")
        r = send_request(s, {"action": "send", "token": alice_token, "chat_id": chat_id, "content": "Hello Bob!"})
        print("   →", r)

        time.sleep(0.2)  # let async queue process

        print("\n[8] Bob sends a message")
        r = send_request(s, {"action": "send", "token": bob_token, "chat_id": chat_id, "content": "Hey Alice!"})
        print("   →", r)

        time.sleep(0.2)

        # ── History ───────────────────────────────────────────
        print("\n[9] Alice reads chat history")
        r = send_request(s, {"action": "history", "token": alice_token, "chat_id": chat_id, "limit": 10})
        print("   →", json.dumps(r, indent=2))

        # ── My chats ──────────────────────────────────────────
        print("\n[10] Alice lists her chats")
        r = send_request(s, {"action": "my_chats", "token": alice_token})
        print("   →", r)

        # ── Rate limiting demo ────────────────────────────────
        print("\n[11] Burst: Alice sends 65 messages quickly (limit = 60/min)")
        blocked = 0
        for i in range(65):
            r = send_request(s, {"action": "send", "token": alice_token, "chat_id": chat_id, "content": f"burst {i}"})
            if not r.get("ok"):
                blocked += 1
        print(f"    Blocked: {blocked}/65 messages (rate limiting working: {blocked > 0})")

        # ── Logout ────────────────────────────────────────────
        print("\n[12] Alice logs out")
        r = send_request(s, {"action": "logout", "token": alice_token})
        print("   →", r)

        print("\n[13] Alice's token should now be invalid")
        r = send_request(s, {"action": "my_chats", "token": alice_token})
        print("   →", r)

        print("\n" + "=" * 50)
        print("  Demo complete ✓")
        print("=" * 50)


if __name__ == "__main__":
    demo()
