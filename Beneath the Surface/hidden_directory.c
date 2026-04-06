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
// 🔑 Key check
int check_key() {
    char key[64];
    printf("Enter key: ");
    scanf("%63s", key);
    return strcmp(key, "SSCTF") == 0;
}

// ----------------------------
// 🔒 Nightmare obfuscated part1 (was ROT13+XOR)
void reconstruct_part1(char *out) {
    // bytes split across stack variables
    uint64_t partA = 0x363123276d; // 'e','s','t','a','_'
    uint16_t partB = 0x3027;
    uint8_t partC = 0x1d;          // '_'
    unsigned char *ptr = (unsigned char*)&partA;
    for(int i=0;i<7;i++) out[i] = ptr[i] ^ 0x42;
    ptr = (unsigned char*)&partB;
    for(int i=0;i<2;i++) out[5+i] = ptr[i] ^ 0x42;
    out[7] = partC ^ 0x42;
    out[8] = '\0';
}

// ----------------------------
// 🔒 Nightmare obfuscated part2 (was Base64 "bunny_")
void reconstruct_part2(char *out) {
    // hex encoded bytes scattered
    unsigned long long h1 = 0x5a4d4d5641; // 'b','u','n','n','y'
    uint8_t h2 = 0x7c;                     // '_'
    unsigned char *p = (unsigned char*)&h1;
    for(int i=0;i<5;i++) out[i] = p[i] ^ 0x23; // XOR mask
    out[5] = h2 ^ 0x23;
    out[6] = '\0';
}
// ----------------------------
// 🔒 Real part3 (hex to string)
void reconstruct_part3(char *out) {
    const char data[] = "7365637265745f627572726f77"; // "secret_burrow"
    for(int i=0;i<strlen(data)/2;i++) sscanf(data + 2*i, "%2hhx", &out[i]);
    out[strlen(data)/2] = '\0';
}

// 🔒 Decoy 1 (XOR obfuscated)
void decoy1(char *out) {
    uint64_t d = 0x6d6f63786566; // "fexcom" (fake reversed-ish)
    uint8_t tail = 0x78;         // 'x'
    
    unsigned char *p = (unsigned char*)&d;
    for(int i = 0; i < 6; i++) {
        out[i] = p[i] ^ 0x55;   // XOR mask
    }
    out[6] = tail ^ 0x55;
    out[7] = '\0';
}

// ----------------------------
// 🔒 Decoy 2 (HEX decode like real logic)
void decoy2(char *out) {
    // hex for "not_real_path"
    const char data[] = "6e6f745f7265616c5f70617468";
    
    for (int i = 0; i < strlen(data)/2; i++) {
        sscanf(data + 2*i, "%2hhx", &out[i]);
    }
    out[strlen(data)/2] = '\0';
}
// ----------------------------
// 🔒 Decoy 3 (Mixed XOR + HEX)
void decoy3(char *out) {
    // hex but still XOR’d
    const char data[] = "3b3a2f2f3c3d"; // random-looking
    
    for (int i = 0; i < strlen(data)/2; i++) {
        unsigned char tmp;
        sscanf(data + 2*i, "%2hhx", &tmp);
        out[i] = tmp ^ 0x21;   // second layer
    }
    out[strlen(data)/2] = '\0';
}
// ----------------------------
// 🌐 Build full path with shuffling
void build_full_path(char *out) {
    char parts[6][128];
    reconstruct_part1(parts[0]);
    reconstruct_part2(parts[1]);
    reconstruct_part3(parts[2]);
    decoy1(parts[3]);
    decoy2(parts[4]);
    decoy3(parts[5]);

    strcpy(out,"");
    strcat(out,parts[3]);
    strcat(out,parts[0]);
    strcat(out,parts[5]);
    strcat(out,parts[2]);
    strcat(out,parts[1]);
    strcat(out,parts[4]);
}

// ----------------------------
// 🌐 HTTP request
void send_request(int client_sock) {
    int sock = socket(AF_INET, SOCK_STREAM,0);
    if(sock<0) return;

    struct sockaddr_in server;
    server.sin_family = AF_INET;
    server.sin_port = htons(HTTP_PORT);
    inet_pton(AF_INET,TARGET,&server.sin_addr);

    if(connect(sock,(struct sockaddr*)&server,sizeof(server))<0){
        close(sock);
        return;
    }

    char p1[64], p2[64], p3[128];
    reconstruct_part1(p1);
    reconstruct_part2(p2);
    reconstruct_part3(p3);

    char real_path[256];
    snprintf(real_path,sizeof(real_path),"%s%s%s",p1,p2,p3);

    send(client_sock,"[*] Connecting to 127.0.0.1:80...\n",35,0);

    char url[256], hint[256], request[512];
    snprintf(url,sizeof(url),"http://%s:%d%s",TARGET,HTTP_PORT,real_path);
    snprintf(hint,sizeof(hint),"[*] Triggering HTTP request to %s\n",url);
    send(client_sock,hint,strlen(hint),0);

    snprintf(request,sizeof(request),
        "GET %s HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n",
        real_path);
    send(sock,request,strlen(request),0);
    send(client_sock,"[+] HTTP request sent, awaiting response...\n",45,0);

    unsigned char buf[4096];
    int bytes;
    while((bytes=recv(sock,buf,sizeof(buf)-1,0))>0){
        buf[bytes]=0;
        send(client_sock,buf,bytes,0);
    }

    close(sock);
}

// ----------------------------
// TCP listener
int start_listener() {
    int server_fd = socket(AF_INET, SOCK_STREAM,0);
    if(server_fd<0) return -1;

    struct sockaddr_in addr;
    addr.sin_family = AF_INET;
    addr.sin_port = htons(LISTEN_PORT);
    addr.sin_addr.s_addr = INADDR_ANY;

    if(bind(server_fd,(struct sockaddr*)&addr,sizeof(addr))<0){
        perror("Bind failed");
        return -1;
    }

    listen(server_fd,1);
    printf("[*] Listening on port %d...\n",LISTEN_PORT);

    socklen_t addrlen = sizeof(addr);
    int client_sock = accept(server_fd,(struct sockaddr*)&addr,&addrlen);
    if(client_sock<0) return -1;

    printf("[+] Client connected.\n");
    return client_sock;
}

// ----------------------------
// Main
int main() {
    if(!check_key()){ printf("Invalid key.\n"); return 0; }

    printf("[+] Access granted!\n");

    int client_sock = start_listener();
    if(client_sock<0){ printf("Listener failed.\n"); return 0; }

    printf("[*] Press enter to trigger HTTP request...\n");
    getchar();getchar();

    send_request(client_sock);

    close(client_sock);
    return 0;
}
