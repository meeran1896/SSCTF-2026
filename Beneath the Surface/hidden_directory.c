/*
 * CTF Challenge Binary – Wireshark Friendly + Obfuscated
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <stdint.h>

#define HTTP_PORT 80
#define TARGET "127.0.0.1"
#define LISTEN_PORT 4444

// ----------------------------
// 🔑 Obfuscated key function
static uint8_t k3y_x() {
    uint8_t k = (0xB5 ^ 0xFF) + 0x10;
    return k; // evaluates to 0x5A
}

// ----------------------------
// 🔒 Hidden path reconstruction
static void s3cr3t_path(char *decoded) {

    uint32_t enc[] = {
        0x293b3f75,
        0x05283f2e,
        0x34342f38,
        0x3f290523,
        0x2e3f2839,
        0x282f3805,
        0x2d352828
    };

    int pos = 0;
    uint8_t key = k3y_x();

    for (int i = 0; i < sizeof(enc)/4; i++) {
        uint32_t val = enc[i];
        for (int j = 0; j < 4; j++) {
            uint8_t byte = (val >> (j * 8)) & 0xFF;
            decoded[pos++] = byte ^ key;
        }
    }
    decoded[pos] = '\0';
}

// ----------------------------
// 🌐 Fetch flag (HTTP request)
static void f3tch_r3sult(int client_sock) {
    int sock;
    struct sockaddr_in server;
    char request[512];
    char response[4096];
    int bytes;

    sock = socket(AF_INET, SOCK_STREAM, 0);
    if (sock < 0) return;

    server.sin_family = AF_INET;
    server.sin_port = htons(HTTP_PORT);
    inet_pton(AF_INET, TARGET, &server.sin_addr);

    if (connect(sock, (struct sockaddr *)&server, sizeof(server)) < 0) {
        close(sock);
        return;
    }

    char path[64];
    s3cr3t_path(path);

    // Explicit hint in cleartext to show it's hitting port 80
    send(client_sock, "[*] Connecting to 127.0.0.1:80...\n", 35, 0);

    // Build HTTP GET request in one shot
    char url[128];
    snprintf(url, sizeof(url), "http://%s:%d%s", TARGET, HTTP_PORT, path);
    // Optional: send URL to listener for hint
    char hint[128];
    snprintf(hint, sizeof(hint), "[*] Triggering HTTP request to %s\n", url);
    send(client_sock, hint, strlen(hint), 0);
    // Build actual HTTP GET request (must still use URI for HTTP)
    snprintf(request, sizeof(request),"GET %s HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n",path
    );

    send(sock, request, strlen(request), 0);

    send(client_sock, "[+] HTTP request sent, awaiting response...\n", 45, 0);

    while ((bytes = recv(sock, response, sizeof(response)-1, 0)) > 0) {
        response[bytes] = '\0';
        send(client_sock, response, bytes, 0);
    }

    close(sock);
    memset(path, 0, sizeof(path));
}

// ----------------------------
// 📡 TCP Listener
static int l1st3n_r() {
    int server_fd, client_sock;
    struct sockaddr_in addr;
    socklen_t addrlen = sizeof(addr);

    server_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (server_fd < 0) return -1;

    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = INADDR_ANY;
    addr.sin_port = htons(LISTEN_PORT);

    if (bind(server_fd, (struct sockaddr *)&addr, sizeof(addr)) < 0) {
        perror("Bind failed");
        return -1;
    }

    listen(server_fd, 1);
    printf("[*] Listening on port %d...\n", LISTEN_PORT);

    client_sock = accept(server_fd, (struct sockaddr *)&addr, &addrlen);
    if (client_sock < 0) return -1;

    printf("[+] Client connected.\n");
    return client_sock;
}

// ----------------------------
// 🚪 Main
int main() {
    char key[64];
    char input[128];

    printf("Enter key: ");
    scanf("%63s", key);

    if (strcmp(key, "SSCTF") != 0) {  // <-- updated key
        printf("Invalid key.\n");
        return 0;
    }

    printf("\n[+] Access granted!\n");

    int client_sock = l1st3n_r();
    if (client_sock < 0) {
        printf("Listener failed.\n");
        return 0;
    }

    printf("[*] Press enter to trigger action...\n");
    getchar(); // consume newline
    fgets(input, sizeof(input), stdin);

    f3tch_r3sult(client_sock);

    close(client_sock);
    return 0;
}
