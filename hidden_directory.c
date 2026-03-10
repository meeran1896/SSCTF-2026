#include <stdio.h>
#include <stdint.h>

/* ----------- DECOY ----------- */
static void bunny_logs() {
    char *fake_paths[] = {
        "/easter_bunny_logs",
        "/easter_bunny_archive",
        "/easter_bunny_hidden",
        "/easter_bunny_backup"
    };

    printf("Scanning bunny directories...\n");
    printf("Found: %s\n", fake_paths[2]);  // decoy
}

/* ----------- KEY OBFUSCATION ----------- */
static uint8_t get_key() {
    // simple obfuscation to hide 0x5A
    uint8_t k = (0xB5 ^ 0xFF) + 0x10;
    return k; // evaluates to 0x5A
}

/* ----------- REAL SECRET ----------- */
static void reveal_secret() {

    // Encoded as 32-bit integers to hide byte pattern
    uint32_t encoded[] = {
        0x293b3f75,
        0x05283f2e,
        0x34342f38,
        0x3f290523,
        0x2e3f2839,
        0x282f3805,
        0x2d352828
    };

    int pos = 0;
    char decoded[64];
    uint8_t key = get_key();

    for (int i = 0; i < sizeof(encoded)/4; i++) {
        uint32_t val = encoded[i];
        for (int j = 0; j < 4; j++) {
            uint8_t byte = (val >> (j * 8)) & 0xFF;
            decoded[pos++] = byte ^ key;
        }
    }

    decoded[pos] = '\0';
}

int main() {
    printf("Welcome to the Easter Bunny Challenge!\n");
    printf("The burrow location is hidden.\n");
    bunny_logs();   
    reveal_secret();
    return 0;
}
