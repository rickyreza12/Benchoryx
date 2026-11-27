#include <stdio.h>
#include <string.h>

static int copy_text(const char *source) {
    char destination[8];
    size_t length = strlen(source);
    if (length >= sizeof destination) return 3;
    memcpy(destination, source, length);
    destination[length] = '\0';
    puts(destination);
    return 0;
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    return copy_text(argv[1]);
}
