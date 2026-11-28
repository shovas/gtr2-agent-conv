// Enumerate top-level windows and child controls of a running Wine process.
// Build:  wineg++ tools/ui_probe.cpp -o ui_probe.exe
// Run:    WINEPREFIX=<prefix> DISPLAY=:77 wine ui_probe.exe
//
// Used to discover GTR2's dedicated-server wizard control IDs (1, 1032, 1034)
// and the game's `CUBERealtime` window. See docs/wine-runtime-guide.md.
#include <windows.h>
#include <stdio.h>

static BOOL CALLBACK child(HWND hwnd, LPARAM) {
    char cls[128] = {0}, text[256] = {0};
    GetClassNameA(hwnd, cls, sizeof(cls));
    GetWindowTextA(hwnd, text, sizeof(text));
    RECT r;
    GetWindowRect(hwnd, &r);
    printf("  child hwnd=%p id=%d cls=%s text='%s' rect=(%d,%d,%d,%d)\n",
           (void *)hwnd, (int)GetDlgCtrlID(hwnd), cls, text,
           (int)r.left, (int)r.top, (int)r.right, (int)r.bottom);
    return TRUE;
}

static BOOL CALLBACK top(HWND hwnd, LPARAM) {
    char cls[128] = {0}, text[256] = {0};
    GetClassNameA(hwnd, cls, sizeof(cls));
    GetWindowTextA(hwnd, text, sizeof(text));
    printf("top hwnd=%p cls=%s text='%s'\n", (void *)hwnd, cls, text);
    EnumChildWindows(hwnd, child, 0);
    return TRUE;
}

int main() {
    EnumWindows(top, 0);
    return 0;
}
