#!/bin/bash
# setup_github.sh — Initialize git and push to GitHub
# Usage: bash setup_github.sh YOUR_GITHUB_USERNAME

set -e

USERNAME=${1:-"YOUR_USERNAME"}
REPO="minitelegram-backend"

echo "=========================================="
echo "  MiniTelegram — GitHub Setup Script"
echo "=========================================="

# Init git
git init
git add .
git commit -m "feat: initial commit — MiniTelegram C++ backend

Features:
- AES-256-CBC message encryption (OpenSSL)
- PBKDF2-HMAC-SHA256 password hashing
- SQLite3 with WAL mode + full schema
- Async MPMC message queue (worker thread pool)
- Token bucket rate limiter (per-user)
- zlib compression for wire payloads
- Multi-threaded TCP server (thread-per-client)
- Newline-delimited JSON protocol
- Full unit test suite (5 test binaries)
- CMake build system + GitHub Actions CI
- Python demo client

Bonus:
- Async message handling via MessageQueue
- zlib Compression module
- Rate limiting via token bucket algorithm"

echo ""
echo "Next steps:"
echo "  1. Create repo on GitHub: https://github.com/new"
echo "     Name: $REPO"
echo "     Description: Production-grade C++ messaging backend inspired by Telegram"
echo "     Visibility: Public"
echo ""
echo "  2. Then run:"
echo "     git remote add origin https://github.com/$USERNAME/$REPO.git"
echo "     git branch -M main"
echo "     git push -u origin main"
echo ""
echo "  3. On GitHub, go to:"
echo "     Settings → Pages → Source: main branch / root"
echo "     (optional: enable GitHub Pages for docs)"
echo ""
echo "  4. Add topics on GitHub repo page:"
echo "     cpp, cpp17, messaging, backend, sqlite, openssl,"
echo "     encryption, multithreading, telegram, systems-programming"
echo ""
echo "=========================================="
echo "  Done! Your resume project is ready. ✓"
echo "=========================================="
