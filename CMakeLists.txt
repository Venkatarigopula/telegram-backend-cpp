cmake_minimum_required(VERSION 3.16)
project(MiniTelegram VERSION 1.0.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# ── Compiler flags ─────────────────────────────────────────────────────────
set(CMAKE_CXX_FLAGS_DEBUG   "-g -O0 -fsanitize=address,undefined -Wall -Wextra")
set(CMAKE_CXX_FLAGS_RELEASE "-O3 -DNDEBUG -march=native")

if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

# ── Find dependencies ──────────────────────────────────────────────────────
find_package(OpenSSL REQUIRED)
find_package(Threads REQUIRED)
find_library(SQLITE3_LIB sqlite3 REQUIRED)
find_library(ZLIB_LIB    z       REQUIRED)

# ── Include dirs ───────────────────────────────────────────────────────────
include_directories(
    ${CMAKE_SOURCE_DIR}/include
    ${OPENSSL_INCLUDE_DIR}
)

# ── Sources ────────────────────────────────────────────────────────────────
set(SOURCES
    src/main.cpp
    src/database.cpp
    src/crypto.cpp
)

# ── Main executable ────────────────────────────────────────────────────────
add_executable(minitelegram ${SOURCES})

target_link_libraries(minitelegram
    OpenSSL::SSL
    OpenSSL::Crypto
    Threads::Threads
    ${SQLITE3_LIB}
    ${ZLIB_LIB}
)

# ── Tests ──────────────────────────────────────────────────────────────────
option(BUILD_TESTS "Build unit tests" ON)

if(BUILD_TESTS)
    enable_testing()

    add_executable(test_crypto   tests/test_crypto.cpp   src/crypto.cpp)
    add_executable(test_database tests/test_database.cpp src/database.cpp src/crypto.cpp)
    add_executable(test_auth     tests/test_auth.cpp     src/database.cpp src/crypto.cpp)
    add_executable(test_ratelimit tests/test_ratelimit.cpp)
    add_executable(test_msgqueue  tests/test_msgqueue.cpp)

    foreach(t test_crypto test_database test_auth test_ratelimit test_msgqueue)
        target_include_directories(${t} PRIVATE ${CMAKE_SOURCE_DIR}/include ${OPENSSL_INCLUDE_DIR})
        target_link_libraries(${t} OpenSSL::SSL OpenSSL::Crypto Threads::Threads ${SQLITE3_LIB} ${ZLIB_LIB})
        add_test(NAME ${t} COMMAND ${t})
    endforeach()
endif()

# ── Install ────────────────────────────────────────────────────────────────
install(TARGETS minitelegram RUNTIME DESTINATION bin)

message(STATUS "Build type  : ${CMAKE_BUILD_TYPE}")
message(STATUS "C++ standard: C++${CMAKE_CXX_STANDARD}")
message(STATUS "OpenSSL     : ${OPENSSL_VERSION}")
