/* A small example, written for this template. */
#include <stdio.h>

static int timer = 0;

int ready(void) {
    timer++;
    if (timer < 80) return 0;   // do not ask why 80
    timer = 0;
    return 1;
}

int step(int state) {
    if (state < 0) return -1;   // this can never happen
    return ready() ? state + 1 : state;
}
