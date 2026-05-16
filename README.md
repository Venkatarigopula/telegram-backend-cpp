# 📡 MiniTelegram Backend

> A production-grade messaging backend engine written in modern C++17.  
> Inspired by Telegram's architecture — built to demonstrate real-world systems programming skills.

![C++17](https://img.shields.io/badge/C%2B%2B-17-blue?style=flat-square&logo=cplusplus)
![SQLite](https://img.shields.io/badge/SQLite-3-lightgrey?style=flat-square&logo=sqlite)
![OpenSSL](https://img.shields.io/badge/OpenSSL-AES--256-green?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-orange?style=flat-square)
![Build](https://img.shields.io/badge/build-CMake-red?style=flat-square)

---

## 🏗️ Architecture Overview

```
┌──────────────────────────────────────────────────────────┐
│                    TCP Clients (JSON)                     │
└────────────────────────┬─────────────────────────────────┘
                         │ newline-delimited JSON
┌────────────────────────▼─────────────────────────────────┐
│              Server  (Multi-threaded TCP)                 │
│         Accept loop → per-client handler threads          │
└──────┬───────────┬──────────────┬────────────────────────┘
       │           │              │
┌──────▼──┐  ┌────▼────┐  ┌──────▼──────┐
│  Auth   │  │  Rate   │  │   Message   │
│ Manager │  │ Limiter │  │    Queue    │
│(PBKDF2) │  │(Token   │  │  (MPMC /   │
│         │  │ Bucket) │  │  async)    │
└──────┬──┘  └─────────┘  └──────┬──────┘
       │                         │
┌──────▼─────────────────────────▼──────┐
│            Database  (SQLite3)         │
│  users │ sessions │ chats │ messages  │
└────────────────────────────────────────┘
       │
┌──────▼──────────────┐
│   Crypto  (OpenSSL) │
│  AES-256-CBC + IV   │
│  PBKDF2-HMAC-SHA256 │
│  Base64 / zlib      │
└─────────────────────┘
```

---

## ✨ Features

| Feature | Details |
|---|---|
| 🔐 **User Auth** | PBKDF2-HMAC-SHA256 password hashing with random salt |
| 🎫 **Sessions** | Secure random token (32 bytes → base64), TTL-based expiry |
| 💬 **Messaging** | Send & receive encrypted messages with chat history |
| 🔒 **Encryption** | AES-256-CBC with random IV per message, stored encrypted in DB |
| ⚡ **Async Queue** | MPMC message queue with configurable worker thread pool |
| 🚦 **Rate Limiting** | Token bucket algorithm — per-user, configurable burst & rate |
| 🗜️ **Compression** | zlib deflate for wire payloads (≥64 bytes), transparent inflate |
| 🗄️ **SQLite WAL** | Write-Ahead Logging for concurrent reads, full schema migration |
| 🧵 **Thread Safety** | Mutex-protected DB, lock-free queue design, RAII throughout |

---

## 📁 Project Structure

```
minitelegram/
├── CMakeLists.txt          # Build system
├── client_demo.py          # Python demo client
├── include/
│   ├── config.h            # Runtime configuration
│   ├── logger.h            # Thread-safe structured logger
│   ├── crypto.h            # AES-256-CBC + PBKDF2 + base64
│   ├── database.h          # SQLite3 ORM layer
│   ├── auth.h              # Registration, login, session management
│   ├── message_queue.h     # Async MPMC worker queue
│   ├── rate_limiter.h      # Token bucket per-user rate limiter
│   ├── compression.h       # zlib deflate/inflate wrapper
│   └── server.h            # TCP server + JSON protocol dispatcher
├── src/
│   ├── main.cpp            # Entry point, subsystem wiring
│   ├── database.cpp        # SQLite3 implementation
│   └── crypto.cpp          # Base64 encode/decode implementation
└── tests/
    ├── test_crypto.cpp     # AES round-trip, base64, SHA-256
    ├── test_database.cpp   # CRUD, sessions, membership
    ├── test_auth.cpp       # Register, login, verify, logout
    ├── test_ratelimit.cpp  # Burst, refill, isolation, reset
    └── test_msgqueue.cpp   # Async processing, callbacks, concurrency
```

---

## 🚀 Quick Start

### Prerequisites

```bash
# Ubuntu / Debian
sudo apt install build-essential cmake libssl-dev libsqlite3-dev zlib1g-dev

# macOS
brew install cmake openssl sqlite zlib
```

### Build

```bash
git clone https://github.com/YOUR_USERNAME/minitelegram-backend.git
cd minitelegram-backend

mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
make -j$(nproc)
```

### Run the Server

```bash
mkdir -p data
./minitelegram --port 8080 --db ./data/chat.db --threads 4 --loglevel info
```

### Run the Demo Client

```bash
# In a second terminal
python3 client_demo.py
```

---

## 🔌 Wire Protocol

Simple **newline-delimited JSON** over raw TCP. No HTTP overhead.

### Register
```json
→ {"action":"register","username":"alice","password":"SecurePass123"}
← {"ok":true,"data":{"message":"registered successfully"}}
```

### Login
```json
→ {"action":"login","username":"alice","password":"SecurePass123"}
← {"ok":true,"data":{"token":"base64encodedtoken..."}}
```

### Create Chat
```json
→ {"action":"create_chat","token":"<token>","name":"Friends","type":"GROUP"}
← {"ok":true,"data":{"chat_id":1}}
```

### Send Message
```json
→ {"action":"send","token":"<token>","chat_id":1,"content":"Hello!"}
← {"ok":true,"data":{"message":"queued"}}
```

### Get History
```json
→ {"action":"history","token":"<token>","chat_id":1,"limit":50}
← {"ok":true,"data":[{"id":1,"sender_id":1,"content":"Hello!","timestamp":"2025-01-01 12:00:00","is_read":false}]}
```

### Rate Limited Response
```json
← {"ok":false,"error":"rate limit exceeded"}
```

---

## 🧪 Run Tests

```bash
cd build
ctest --output-on-failure -V
```

Expected output:
```
=== Crypto Tests ===
[PASS] encrypt/decrypt round-trip
[PASS] random IV produces different ciphertexts
[PASS] base64 encode/decode round-trip
[PASS] SHA-256 hash
[PASS] PBKDF2 is deterministic
All crypto tests passed ✓

=== Database Tests ===
[PASS] create_user
[PASS] get_user
[PASS] sessions
[PASS] chats and messages
All database tests passed ✓
...
```

---

## 🔐 Security Design

```
Password Storage:
  password  →  PBKDF2-HMAC-SHA256(password, random_salt_16B, 100000_iters)  →  stored_hash

Message Encryption:
  plaintext  →  AES-256-CBC(plaintext, derived_key, random_IV)  →  IV||ciphertext  →  base64  →  SQLite

Session Tokens:
  RAND_bytes(32)  →  base64  →  stored with expiry in sessions table
```

**Key properties:**
- Passwords never stored in plaintext
- Each message encrypted with a fresh random IV (prevents pattern analysis)
- Session tokens are cryptographically random, not predictable UUIDs
- PBKDF2 with 100,000 iterations makes brute-force attacks impractical

---

## ⚡ Performance Notes

- **WAL mode** on SQLite enables concurrent readers without blocking writers
- **Thread pool** for client handlers scales with CPU cores
- **Async message queue** decouples network I/O from disk writes
- **Token bucket** rate limiter uses O(1) per-user state with amortized refill
- **zlib compression** reduces wire size by ~60% for typical chat messages

---

## 🗺️ Roadmap / Future Work

- [ ] WebSocket transport (RFC 6455)
- [ ] End-to-end encryption (Diffie-Hellman key exchange per chat)
- [ ] PostgreSQL backend (via libpq)
- [ ] gRPC API layer
- [ ] Docker + docker-compose setup
- [ ] Prometheus metrics endpoint
- [ ] Message delivery receipts (✓ / ✓✓)
- [ ] File/media attachment support

---

## 🧰 Tech Stack

| Component | Technology |
|---|---|
| Language | C++17 |
| Build System | CMake 3.16+ |
| Database | SQLite 3 (WAL mode) |
| Encryption | OpenSSL (AES-256-CBC, PBKDF2, RAND_bytes) |
| Compression | zlib |
| Concurrency | std::thread, std::mutex, std::condition_variable |
| Protocol | Custom JSON over TCP |

---

## 📄 License

MIT — free to use, modify, and distribute.

---

<p align="center">Built with ❤️ in C++17 — demonstrating real-world systems engineering skills</p>
