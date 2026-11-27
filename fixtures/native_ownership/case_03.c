#include <stdlib.h>
#include <stdio.h>
int main(int argc, char **argv) {
    (void)argv;
    char *p = malloc(8);
    if (!p) return 2;
    free(p);
    p = NULL;
    if (argc > 1) free(p);
    puts("released");
    return 0;
}
