// Click a named or ID-addressed button in any Wine window.
// Build:  wineg++ tools/ui_click_id.cpp -o ui_click_id.exe
// Run:    wine ui_click_id.exe 1032          (control ID)
//         wine ui_click_id.exe --name Start  (button text)
//
// This is how the dedicated-server wizard is driven reproducibly:
//   ID 1     = Next on the mode/class page
//   ID 1032  = Next on the events page
//   text Start = start the server
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct Ctx { const char *want; int id; HWND found; };

static BOOL CALLBACK find_child(HWND hwnd, LPARAM p) {
    Ctx *c = (Ctx *)p;
    if (c->id >= 0 && GetDlgCtrlID(hwnd) == c->id) { c->found = hwnd; return FALSE; }
    if (c->want) {
        char text[256] = {0};
        GetWindowTextA(hwnd, text, sizeof(text));
        if (strcmp(text, c->want) == 0) { c->found = hwnd; return FALSE; }
    }
    return TRUE;
}

static BOOL CALLBACK find_top(HWND hwnd, LPARAM p) {
    EnumChildWindows(hwnd, find_child, p);
    return ((Ctx *)p)->found == 0;
}

int main(int argc, char **argv) {
    if (argc < 2) return 1;
    Ctx c; c.want = 0; c.id = -1; c.found = 0;
    if (strcmp(argv[1], "--name") == 0) {
        if (argc < 3) return 1;
        c.want = argv[2];
    } else {
        c.id = atoi(argv[1]);
    }
    EnumWindows(find_top, (LPARAM)&c);
    if (!c.found) { printf("control not found\n"); return 2; }
    SendMessageA(c.found, BM_CLICK, 0, 0);
    printf("clicked hwnd=%p id=%d\n", (void *)c.found, (int)GetDlgCtrlID(c.found));
    return 0;
}
