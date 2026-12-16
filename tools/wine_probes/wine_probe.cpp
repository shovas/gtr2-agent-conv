// Minimal Windows capability probes for standalone Wine validation.
// Build with MinGW-w64 (32-bit and 64-bit) and run through wine_runtime_probe.py.
// Keep output line-oriented and stable; the runner parses the key=value lines.

#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <objbase.h>
#include <commctrl.h>
#include <mmsystem.h>
#ifndef DIRECTSOUND_VERSION
#define DIRECTSOUND_VERSION 0x0900
#endif
#ifndef DIRECTINPUT_VERSION
#define DIRECTINPUT_VERSION 0x0800
#endif
#include <d3d9.h>
#include <dsound.h>
#include <dinput.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>

typedef int32_t VkResult;
typedef struct VkApplicationInfo {
    uint32_t sType; const void *pNext; const char *pApplicationName;
    uint32_t applicationVersion; const char *pEngineName;
    uint32_t engineVersion; uint32_t apiVersion;
} VkApplicationInfo;
typedef struct VkInstanceCreateInfo {
    uint32_t sType; const void *pNext; uint32_t flags;
    const VkApplicationInfo *pApplicationInfo; uint32_t enabledLayerCount;
    const char *const *ppEnabledLayerNames; uint32_t enabledExtensionCount;
    const char *const *ppEnabledExtensionNames;
} VkInstanceCreateInfo;
typedef struct VkQueueFamilyProperties {
    uint32_t queueFlags; uint32_t queueCount; uint32_t timestampValidBits;
    uint32_t minImageTransferGranularity[3];
} VkQueueFamilyProperties;
typedef struct VkDeviceQueueCreateInfo {
    uint32_t sType; const void *pNext; uint32_t flags;
    uint32_t queueFamilyIndex; uint32_t queueCount; const float *pQueuePriorities;
} VkDeviceQueueCreateInfo;
typedef struct VkDeviceCreateInfo {
    uint32_t sType; const void *pNext; uint32_t flags;
    uint32_t queueCreateInfoCount; const VkDeviceQueueCreateInfo *pQueueCreateInfos;
    uint32_t enabledLayerCount; const char *const *ppEnabledLayerNames;
    uint32_t enabledExtensionCount; const char *const *ppEnabledExtensionNames;
    const void *pEnabledFeatures;
} VkDeviceCreateInfo;
typedef struct VkPhysicalDeviceProperties {
    uint32_t apiVersion; uint32_t driverVersion; uint32_t vendorID; uint32_t deviceID;
    uint32_t deviceType; char deviceName[256];
    uint8_t pipelineCacheUUID[16];
    // Remaining fields are not needed for the probe.
    uint8_t tail[1024];
} VkPhysicalDeviceProperties;

typedef VkResult (__stdcall *PFN_vkCreateInstance)(const VkInstanceCreateInfo*, const void*, void**);
typedef VkResult (__stdcall *PFN_vkEnumeratePhysicalDevices)(void*, uint32_t*, void**);
typedef VkResult (__stdcall *PFN_vkEnumerateInstanceVersion)(uint32_t*);
typedef void (__stdcall *PFN_vkGetPhysicalDeviceProperties)(void*, VkPhysicalDeviceProperties*);
typedef void (__stdcall *PFN_vkGetPhysicalDeviceQueueFamilyProperties)(void*, uint32_t*, VkQueueFamilyProperties*);
typedef VkResult (__stdcall *PFN_vkCreateDevice)(void*, const VkDeviceCreateInfo*, const void*, void**);
typedef void (__stdcall *PFN_vkDestroyDevice)(void*, const void*);
typedef void (__stdcall *PFN_vkDestroyInstance)(void*, const void*);

static LRESULT CALLBACK probe_wndproc(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp) {
    if (msg == WM_PAINT) {
        PAINTSTRUCT ps;
        HDC hdc = BeginPaint(hwnd, &ps);
        HBRUSH brush = CreateSolidBrush(RGB(24, 96, 160));
        if (!brush) { EndPaint(hwnd, &ps); return 0; }
        RECT rc;
        GetClientRect(hwnd, &rc);
        FillRect(hdc, &rc, brush);
        DeleteObject(brush);
        // Exercise a second GDI path: DIB section -> BitBlt.
        HDC mem = CreateCompatibleDC(hdc);
        if (mem) {
            BITMAPINFO bmi;
            std::memset(&bmi, 0, sizeof(bmi));
            bmi.bmiHeader.biSize = sizeof(BITMAPINFOHEADER);
            bmi.bmiHeader.biWidth = 32;
            bmi.bmiHeader.biHeight = -32;
            bmi.bmiHeader.biPlanes = 1;
            bmi.bmiHeader.biBitCount = 32;
            void *bits = nullptr;
            HBITMAP dib = CreateDIBSection(hdc, &bmi, DIB_RGB_COLORS, &bits, nullptr, 0);
            if (dib && bits) {
                uint32_t *px = (uint32_t *)bits;
                for (int i = 0; i < 32 * 32; i++) px[i] = 0x00E0B040;
                HGDIOBJ old = SelectObject(mem, dib);
                BitBlt(hdc, 4, 4, 32, 32, mem, 0, 0, SRCCOPY);
                SelectObject(mem, old);
            }
            if (dib) DeleteObject(dib);
            DeleteDC(mem);
        }
        EndPaint(hwnd, &ps);
        return 0;
    }
    if (msg == WM_DESTROY) { PostQuitMessage(0); return 0; }
    return DefWindowProcA(hwnd, msg, wp, lp);
}

static int probe_gdi(int argc, char **argv) {
    int hold_ms = 1200;
    if (argc > 2) hold_ms = std::atoi(argv[2]);
    HINSTANCE hinst = GetModuleHandleA(nullptr);
    WNDCLASSA wc;
    std::memset(&wc, 0, sizeof(wc));
    wc.lpfnWndProc = probe_wndproc;
    wc.hInstance = hinst;
    wc.hCursor = LoadCursor(nullptr, IDC_ARROW);
    wc.hbrBackground = nullptr;
    wc.lpszClassName = "WineCapabilityProbe";
    if (!RegisterClassA(&wc)) {
        std::printf("error=RegisterClass %lu\n", GetLastError());
        return 2;
    }
    HWND hwnd = CreateWindowExA(0, wc.lpszClassName, "WineCapabilityProbe",
                                WS_OVERLAPPEDWINDOW | WS_VISIBLE,
                                100, 100, 320, 200, nullptr, nullptr, hinst, nullptr);
    if (!hwnd) {
        std::printf("error=CreateWindow %lu\n", GetLastError());
        return 3;
    }
    HGDIOBJ stock = GetStockObject(DC_BRUSH);
    HGDIOBJ pen = GetStockObject(BLACK_PEN);
    HGDIOBJ font = GetStockObject(SYSTEM_FONT);
    std::printf("arch=%u\n", (unsigned)(sizeof(void*) * 8));
    std::printf("window=%p\n", (void *)hwnd);
    std::printf("gdi_stock=%d\n", stock && pen && font ? 1 : 0);
    UpdateWindow(hwnd);
    DWORD start = GetTickCount();
    MSG msg;
    int painted = 0;
    while (GetTickCount() - start < (DWORD)hold_ms) {
        while (PeekMessageA(&msg, nullptr, 0, 0, PM_REMOVE)) {
            if (msg.message == WM_QUIT) break;
            TranslateMessage(&msg);
            DispatchMessageA(&msg);
        }
        if (!painted) {
            RECT rc;
            GetUpdateRect(hwnd, &rc, FALSE);
            InvalidateRect(hwnd, nullptr, TRUE);
            UpdateWindow(hwnd);
            painted = 1;
        }
        Sleep(10);
    }
    HDC hdc = GetDC(hwnd);
    int pixel_ok = 0;
    if (hdc) {
        COLORREF c = GetPixel(hdc, 16, 16);
        pixel_ok = (c != CLR_INVALID);
        ReleaseDC(hwnd, hdc);
    }
    std::printf("gdi_ok=%d\n", stock && pen && font && pixel_ok ? 1 : 0);
    DestroyWindow(hwnd);
    return stock && pen && font && pixel_ok ? 0 : 4;
}

static int probe_vk(void) {
    HMODULE mod = LoadLibraryA("vulkan-1.dll");
    if (!mod) {
        std::printf("error=LoadLibrary vulkan-1.dll %lu\n", GetLastError());
        return 2;
    }
    PFN_vkCreateInstance create = (PFN_vkCreateInstance)GetProcAddress(mod, "vkCreateInstance");
    PFN_vkEnumeratePhysicalDevices enumd = (PFN_vkEnumeratePhysicalDevices)GetProcAddress(mod, "vkEnumeratePhysicalDevices");
    PFN_vkEnumerateInstanceVersion enumv = (PFN_vkEnumerateInstanceVersion)GetProcAddress(mod, "vkEnumerateInstanceVersion");
    PFN_vkGetPhysicalDeviceProperties props = (PFN_vkGetPhysicalDeviceProperties)GetProcAddress(mod, "vkGetPhysicalDeviceProperties");
    PFN_vkGetPhysicalDeviceQueueFamilyProperties qprops = (PFN_vkGetPhysicalDeviceQueueFamilyProperties)GetProcAddress(mod, "vkGetPhysicalDeviceQueueFamilyProperties");
    PFN_vkCreateDevice create_dev = (PFN_vkCreateDevice)GetProcAddress(mod, "vkCreateDevice");
    PFN_vkDestroyDevice destroy_dev = (PFN_vkDestroyDevice)GetProcAddress(mod, "vkDestroyDevice");
    PFN_vkDestroyInstance destroy = (PFN_vkDestroyInstance)GetProcAddress(mod, "vkDestroyInstance");
    if (!create || !enumd || !destroy) {
        std::printf("error=vulkan symbols\n");
        return 3;
    }
    uint32_t api = 0;
    if (enumv) { VkResult rv = enumv(&api); if (rv == 0) std::printf("vk_loader_api=%u.%u\n", (api >> 22) & 0x7f, (api >> 12) & 0x3ff); }
    VkApplicationInfo app;
    std::memset(&app, 0, sizeof(app));
    app.sType = 0; app.pApplicationName = "wine-capability-probe";
    app.applicationVersion = 1; app.pEngineName = "wine-probe"; app.engineVersion = 1;
    app.apiVersion = 0x00400000; // VK_API_VERSION_1_0
    VkInstanceCreateInfo ci;
    std::memset(&ci, 0, sizeof(ci));
    ci.sType = 1; ci.pApplicationInfo = &app;
    void *inst = nullptr;
    VkResult r = create(&ci, nullptr, &inst);
    std::printf("vk_instance_result=%d\n", r);
    if (r != 0 || !inst) return 4;
    uint32_t count = 0;
    r = enumd(inst, &count, nullptr);
    std::printf("vk_enumerate_result=%d\n", r);
    std::printf("vk_physical_devices=%u\n", count);
    int dev_ok = 0;
    if (r == 0 && count > 0) {
        std::vector<void *> devs(count);
        // Avoid <vector> dependency? Keep C++ standard library available.
        r = enumd(inst, &count, devs.data());
        if (r == 0 && count > 0) {
            void *pd = devs[0];
            if (props) {
                VkPhysicalDeviceProperties pr;
                std::memset(&pr, 0, sizeof(pr));
                props(pd, &pr);
                std::printf("vk_device_name=%s\n", pr.deviceName);
                std::printf("vk_device_api=%u.%u\n", (pr.apiVersion >> 22) & 0x7f, (pr.apiVersion >> 12) & 0x3ff);
            }
            if (qprops && create_dev && destroy_dev) {
                uint32_t qn = 0;
                qprops(pd, &qn, nullptr);
                std::printf("vk_queue_families=%u\n", qn);
                if (qn > 0) {
                    VkQueueFamilyProperties qp;
                    qprops(pd, &qn, &qp);
                    float prio = 1.0f;
                    VkDeviceQueueCreateInfo qci;
                    std::memset(&qci, 0, sizeof(qci));
                    qci.sType = 2; qci.queueFamilyIndex = 0; qci.queueCount = 1;
                    qci.pQueuePriorities = &prio;
                    VkDeviceCreateInfo dci;
                    std::memset(&dci, 0, sizeof(dci));
                    dci.sType = 3; dci.queueCreateInfoCount = 1; dci.pQueueCreateInfos = &qci;
                    void *dev = nullptr;
                    VkResult dr = create_dev(pd, &dci, nullptr, &dev);
                    std::printf("vk_device_result=%d\n", dr);
                    if (dr == 0 && dev) { dev_ok = 1; destroy_dev(dev, nullptr); }
                }
            }
        }
    }
    destroy(inst, nullptr);
    std::printf("vk_ok=%d\n", (r == 0 && count > 0 && dev_ok) ? 1 : 0);
    return (r == 0 && count > 0 && dev_ok) ? 0 : 5;
}

static int probe_d3d9(int argc, char **argv) {
    (void)argc; (void)argv;
    HMODULE mod = LoadLibraryA("d3d9.dll");
    if (!mod) { std::printf("error=LoadLibrary d3d9.dll %lu\n", GetLastError()); return 2; }
    typedef IDirect3D9 *(WINAPI *Create9Fn)(UINT);
    Create9Fn create9 = (Create9Fn)GetProcAddress(mod, "Direct3DCreate9");
    if (!create9) { std::printf("error=Direct3DCreate9 missing\n"); return 3; }
    IDirect3D9 *d3d = create9(D3D_SDK_VERSION);
    if (!d3d) { std::printf("error=Direct3DCreate9 failed\n"); return 4; }
    UINT adapters = d3d->GetAdapterCount();
    std::printf("d3d9_adapters=%u\n", (unsigned)adapters);
    D3DADAPTER_IDENTIFIER9 ident;
    std::memset(&ident, 0, sizeof(ident));
    if (d3d->GetAdapterIdentifier(D3DADAPTER_DEFAULT, 0, &ident) == D3D_OK) {
        std::printf("d3d9_driver=%s\n", ident.Driver);
        std::printf("d3d9_description=%s\n", ident.Description);
    }
    HINSTANCE hinst = GetModuleHandleA(nullptr);
    WNDCLASSA wc;
    std::memset(&wc, 0, sizeof(wc));
    wc.lpfnWndProc = DefWindowProcA;
    wc.hInstance = hinst;
    wc.lpszClassName = "WineD3D9Probe";
    RegisterClassA(&wc);
    HWND hwnd = CreateWindowExA(0, wc.lpszClassName, "WineD3D9Probe",
                                WS_OVERLAPPEDWINDOW | WS_VISIBLE,
                                50, 50, 256, 192, nullptr, nullptr, hinst, nullptr);
    if (!hwnd) { d3d->Release(); return 5; }
    D3DPRESENT_PARAMETERS pp;
    std::memset(&pp, 0, sizeof(pp));
    pp.Windowed = TRUE;
    pp.SwapEffect = D3DSWAPEFFECT_DISCARD;
    pp.BackBufferFormat = D3DFMT_X8R8G8B8;
    pp.BackBufferWidth = 256;
    pp.BackBufferHeight = 192;
    pp.BackBufferCount = 1;
    pp.hDeviceWindow = hwnd;
    pp.PresentationInterval = D3DPRESENT_INTERVAL_IMMEDIATE;
    IDirect3DDevice9 *dev = nullptr;
    HRESULT hr = d3d->CreateDevice(D3DADAPTER_DEFAULT, D3DDEVTYPE_HAL, hwnd,
                                   D3DCREATE_SOFTWARE_VERTEXPROCESSING, &pp, &dev);
    std::printf("d3d9_create_hr=0x%08lx\n", (unsigned long)hr);
    int ok = 0;
    if (hr == D3D_OK && dev) {
        for (int i = 0; i < 3; i++) {
            hr = dev->Clear(0, nullptr, D3DCLEAR_TARGET, D3DCOLOR_XRGB(20 + i * 40, 80, 140), 1.0f, 0);
            if (hr != D3D_OK) break;
            hr = dev->BeginScene();
            if (hr == D3D_OK) { dev->EndScene(); }
            hr = dev->Present(nullptr, nullptr, nullptr, nullptr);
            if (hr != D3D_OK) break;
            Sleep(50);
        }
        std::printf("d3d9_present_hr=0x%08lx\n", (unsigned long)hr);
        ok = (hr == D3D_OK);
        dev->Release();
    }
    DestroyWindow(hwnd);
    d3d->Release();
    std::printf("d3d9_ok=%d\n", ok);
    return ok ? 0 : 6;
}

static int probe_d3dx9(int argc, char **argv) {
    const char *dll = argc > 2 ? argv[2] : "d3dx9_43.dll";
    HMODULE mod = LoadLibraryA(dll);
    if (!mod) { std::printf("error=LoadLibrary %s %lu\n", dll, GetLastError()); return 2; }
    const char *syms[] = {"D3DXCreateMatrixStack", "D3DXCreateTexture", "D3DXCreateFontA"};
    int found = 0;
    for (const char *s : syms) {
        FARPROC p = GetProcAddress(mod, s);
        if (p) found++;
    }
    std::printf("d3dx9_dll=%s\n", dll);
    std::printf("d3dx9_symbols=%d\n", found);
    std::printf("d3dx9_ok=%d\n", found > 0 ? 1 : 0);
    return found > 0 ? 0 : 3;
}

static int probe_dsound(void) {
    HMODULE mod = LoadLibraryA("dsound.dll");
    if (!mod) { std::printf("error=LoadLibrary dsound.dll %lu\n", GetLastError()); return 2; }
    typedef HRESULT (WINAPI *DSoundCreate8Fn)(const GUID *, LPDIRECTSOUND8 *, IUnknown *);
    DSoundCreate8Fn create8 = (DSoundCreate8Fn)GetProcAddress(mod, "DirectSoundCreate8");
    if (!create8) { std::printf("error=DirectSoundCreate8 missing\n"); return 3; }
    CoInitializeEx(nullptr, COINIT_MULTITHREADED);
    LPDIRECTSOUND8 ds = nullptr;
    HRESULT hr = create8(nullptr, &ds, nullptr);
    std::printf("dsound_create_hr=0x%08lx\n", (unsigned long)hr);
    int ok = 0;
    if (hr == DS_OK && ds) {
        HINSTANCE hinst = GetModuleHandleA(nullptr);
        HWND hwnd = CreateWindowExA(0, "STATIC", "dsound", WS_OVERLAPPED, 0, 0, 10, 10,
                                    nullptr, nullptr, hinst, nullptr);
        hr = ds->SetCooperativeLevel(hwnd, DSSCL_PRIORITY);
        std::printf("dsound_coop_hr=0x%08lx\n", (unsigned long)hr);
        WAVEFORMATEX wf;
        std::memset(&wf, 0, sizeof(wf));
        wf.wFormatTag = WAVE_FORMAT_PCM;
        wf.nChannels = 2; wf.nSamplesPerSec = 44100;
        wf.wBitsPerSample = 16; wf.nBlockAlign = 4; wf.nAvgBytesPerSec = 176400;
        DSBUFFERDESC desc;
        std::memset(&desc, 0, sizeof(desc));
        desc.dwSize = sizeof(desc);
        desc.dwFlags = DSBCAPS_GLOBALFOCUS | DSBCAPS_CTRLVOLUME;
        desc.dwBufferBytes = wf.nAvgBytesPerSec / 2;
        desc.lpwfxFormat = &wf;
        LPDIRECTSOUNDBUFFER buf = nullptr;
        hr = ds->CreateSoundBuffer(&desc, &buf, nullptr);
        std::printf("dsound_buffer_hr=0x%08lx\n", (unsigned long)hr);
        if (hr == DS_OK && buf) {
            hr = buf->Play(0, 0, 0);
            std::printf("dsound_play_hr=0x%08lx\n", (unsigned long)hr);
            Sleep(100);
            buf->Stop();
            buf->Release();
            ok = 1;
        }
        if (hwnd) DestroyWindow(hwnd);
        ds->Release();
    }
    CoUninitialize();
    std::printf("dsound_ok=%d\n", ok);
    return ok ? 0 : 4;
}

static int probe_dinput(void) {
    HMODULE mod = LoadLibraryA("dinput8.dll");
    if (!mod) { std::printf("error=LoadLibrary dinput8.dll %lu\n", GetLastError()); return 2; }
    typedef HRESULT (WINAPI *DInputCreateFn)(HINSTANCE, DWORD, REFIID, LPVOID *, LPUNKNOWN);
    DInputCreateFn create = (DInputCreateFn)GetProcAddress(mod, "DirectInput8Create");
    if (!create) { std::printf("error=DirectInput8Create missing\n"); return 3; }
    HINSTANCE hinst = GetModuleHandleA(nullptr);
    IDirectInput8A *di = nullptr;
    HRESULT hr = create(hinst, DIRECTINPUT_VERSION, IID_IDirectInput8A, (LPVOID *)&di, nullptr);
    std::printf("dinput_create_hr=0x%08lx\n", (unsigned long)hr);
    int ok = 0;
    if (hr == DI_OK && di) {
        IDirectInputDevice8A *dev = nullptr;
        hr = di->CreateDevice(GUID_SysKeyboard, &dev, nullptr);
        std::printf("dinput_device_hr=0x%08lx\n", (unsigned long)hr);
        if (hr == DI_OK && dev) {
            hr = dev->SetDataFormat(&c_dfDIKeyboard);
            std::printf("dinput_format_hr=0x%08lx\n", (unsigned long)hr);
            HWND hwnd = CreateWindowExA(0, "STATIC", "dinput", WS_OVERLAPPEDWINDOW | WS_VISIBLE,
                                        50, 50, 200, 120, nullptr, nullptr, hinst, nullptr);
            ShowWindow(hwnd, SW_SHOW);
            SetForegroundWindow(hwnd);
            SetActiveWindow(hwnd);
            SetFocus(hwnd);
            MSG msg;
            for (int i = 0; i < 20; i++) {
                while (PeekMessageA(&msg, nullptr, 0, 0, PM_REMOVE)) {
                    TranslateMessage(&msg); DispatchMessageA(&msg);
                }
                Sleep(10);
            }
            int is_fg = (GetForegroundWindow() == hwnd) ? 1 : 0;
            std::printf("dinput_foreground=%d\n", is_fg);
            hr = dev->SetCooperativeLevel(hwnd, DISCL_FOREGROUND | DISCL_NONEXCLUSIVE);
            std::printf("dinput_coop_hr=0x%08lx\n", (unsigned long)hr);
            hr = dev->Acquire();
            std::printf("dinput_acquire_hr=0x%08lx\n", (unsigned long)hr);
            unsigned char state[256];
            std::memset(state, 0, sizeof(state));
            dev->Poll();
            HRESULT ghr = dev->GetDeviceState(sizeof(state), state);
            std::printf("dinput_getstate_hr=0x%08lx\n", (unsigned long)ghr);
            if (hwnd) DestroyWindow(hwnd);
            dev->Release();
            ok = (hr == DI_OK) ? 1 : 0;
        }
        di->Release();
    }
    std::printf("dinput_ok=%d\n", ok);
    return ok ? 0 : 4;
}

static volatile int echo_keydown = 0;
static LRESULT CALLBACK probe_dinput_echo_wndproc(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp) {
    if (msg == WM_KEYDOWN) echo_keydown++;
    if (msg == WM_DESTROY) { PostQuitMessage(0); return 0; }
    return DefWindowProcA(hwnd, msg, wp, lp);
}

static int probe_dinput_echo(int argc, char **argv) {
    int hold_ms = 3000;
    if (argc > 2) hold_ms = std::atoi(argv[2]);
    HMODULE mod = LoadLibraryA("dinput8.dll");
    if (!mod) return 2;
    typedef HRESULT (WINAPI *DInputCreateFn)(HINSTANCE, DWORD, REFIID, LPVOID *, LPUNKNOWN);
    DInputCreateFn create = (DInputCreateFn)GetProcAddress(mod, "DirectInput8Create");
    if (!create) return 3;
    HINSTANCE hinst = GetModuleHandleA(nullptr);
    WNDCLASSA wc;
    std::memset(&wc, 0, sizeof(wc));
    wc.lpfnWndProc = probe_dinput_echo_wndproc;
    wc.hInstance = hinst;
    wc.hbrBackground = (HBRUSH)(COLOR_WINDOW + 1);
    wc.lpszClassName = "WineDInputEcho";
    RegisterClassA(&wc);
    HWND hwnd = CreateWindowExA(0, wc.lpszClassName, "WineDInputEcho",
                                WS_OVERLAPPEDWINDOW | WS_VISIBLE, 100, 100, 320, 200,
                                nullptr, nullptr, hinst, nullptr);
    if (!hwnd) return 4;
    ShowWindow(hwnd, SW_SHOW);
    SetForegroundWindow(hwnd); SetActiveWindow(hwnd); SetFocus(hwnd);
    IDirectInput8A *di = nullptr;
    HRESULT hr = create(hinst, DIRECTINPUT_VERSION, IID_IDirectInput8A, (LPVOID *)&di, nullptr);
    if (hr != DI_OK || !di) { std::printf("dinput_echo_error=create 0x%08lx\n", (unsigned long)hr); return 5; }
    IDirectInputDevice8A *dev = nullptr;
    hr = di->CreateDevice(GUID_SysKeyboard, &dev, nullptr);
    if (hr != DI_OK || !dev) { std::printf("dinput_echo_error=device 0x%08lx\n", (unsigned long)hr); return 6; }
    dev->SetDataFormat(&c_dfDIKeyboard);
    hr = dev->SetCooperativeLevel(hwnd, DISCL_FOREGROUND | DISCL_NONEXCLUSIVE);
    HRESULT ahr = dev->Acquire();
    std::printf("dinput_echo_foreground=%d\n", GetForegroundWindow() == hwnd ? 1 : 0);
    std::printf("dinput_echo_coop_hr=0x%08lx\n", (unsigned long)hr);
    std::printf("dinput_echo_acquire_hr=0x%08lx\n", (unsigned long)ahr);
    unsigned char seen[256];
    std::memset(seen, 0, sizeof(seen));
    DWORD start = GetTickCount();
    MSG msg;
    int polls = 0;
    while (GetTickCount() - start < (DWORD)hold_ms) {
        while (PeekMessageA(&msg, nullptr, 0, 0, PM_REMOVE)) {
            if (msg.message == WM_QUIT) break;
            TranslateMessage(&msg); DispatchMessageA(&msg);
        }
        unsigned char state[256];
        std::memset(state, 0, sizeof(state));
        dev->Poll();
        HRESULT ghr = dev->GetDeviceState(sizeof(state), state);
        if (ghr == DI_OK) {
            polls++;
            for (int i = 0; i < 256; i++)
                if ((state[i] & 0x80) && !seen[i]) { seen[i] = 1; std::printf("dinput_echo_key=%d\n", i); }
        }
        Sleep(5);
    }
    std::printf("dinput_echo_polls=%d\n", polls);
    std::printf("dinput_echo_wm_keydown=%d\n", echo_keydown);
    dev->Release(); di->Release(); DestroyWindow(hwnd);
    return 0;
}

static int probe_shm_child(const char *name) {
    HANDLE h = OpenFileMappingA(FILE_MAP_ALL_ACCESS, FALSE, name);
    if (!h) { std::printf("error=OpenFileMapping %lu\n", GetLastError()); return 2; }
    volatile uint32_t *view = (volatile uint32_t *)MapViewOfFile(h, FILE_MAP_ALL_ACCESS, 0, 0, 4096);
    if (!view) { CloseHandle(h); std::printf("error=MapViewOfFile %lu\n", GetLastError()); return 3; }
    int ok = (view[0] == 0x13572468u);
    if (ok) view[1] = 0x24681357u;
    std::printf("shm_child_ok=%d\n", ok);
    UnmapViewOfFile((LPCVOID)view);
    CloseHandle(h);
    return ok ? 0 : 4;
}

static int probe_shm(int argc, char **argv) {
    if (argc > 2 && std::strcmp(argv[1], "shm_child") == 0) return probe_shm_child(argv[2]);
    const char *name = "Local\\WineCapabilityProbeShm";
    HANDLE h = CreateFileMappingA(INVALID_HANDLE_VALUE, nullptr, PAGE_READWRITE, 0, 4096, name);
    if (!h) { std::printf("error=CreateFileMapping %lu\n", GetLastError()); return 2; }
    volatile uint32_t *view = (volatile uint32_t *)MapViewOfFile(h, FILE_MAP_ALL_ACCESS, 0, 0, 4096);
    if (!view) { CloseHandle(h); std::printf("error=MapViewOfFile %lu\n", GetLastError()); return 3; }
    view[0] = 0x13572468u; view[1] = 0;
    char exe[MAX_PATH];
    GetModuleFileNameA(nullptr, exe, MAX_PATH);
    char cmd[MAX_PATH + 128];
    std::snprintf(cmd, sizeof(cmd), "\"%s\" shm_child \"%s\"", exe, name);
    STARTUPINFOA si;
    PROCESS_INFORMATION pi;
    std::memset(&si, 0, sizeof(si)); si.cb = sizeof(si);
    std::memset(&pi, 0, sizeof(pi));
    BOOL created = CreateProcessA(nullptr, cmd, nullptr, nullptr, FALSE, 0, nullptr, nullptr, &si, &pi);
    if (!created) {
        std::printf("error=CreateProcess %lu\n", GetLastError());
        UnmapViewOfFile((LPCVOID)view); CloseHandle(h); return 4;
    }
    WaitForSingleObject(pi.hProcess, 5000);
    DWORD code = 0; GetExitCodeProcess(pi.hProcess, &code);
    int ok = (view[1] == 0x24681357u);
    std::printf("shm_child_exit=%lu\n", (unsigned long)code);
    std::printf("shm_ok=%d\n", ok);
    CloseHandle(pi.hThread); CloseHandle(pi.hProcess);
    UnmapViewOfFile((LPCVOID)view); CloseHandle(h);
    return ok ? 0 : 5;
}

static volatile int input_keydown = 0, input_lbuttondown = 0, input_mousemove = 0;
static LRESULT CALLBACK probe_input_wndproc(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp) {
    if (msg == WM_KEYDOWN || msg == WM_SYSKEYDOWN) { input_keydown++; }
    if (msg == WM_LBUTTONDOWN) { input_lbuttondown++; }
    if (msg == WM_MOUSEMOVE) { input_mousemove++; }
    if (msg == WM_DESTROY) { PostQuitMessage(0); return 0; }
    return DefWindowProcA(hwnd, msg, wp, lp);
}

static int probe_input(int argc, char **argv) {
    int hold_ms = 4000;
    if (argc > 2) hold_ms = std::atoi(argv[2]);
    HINSTANCE hinst = GetModuleHandleA(nullptr);
    WNDCLASSA wc;
    std::memset(&wc, 0, sizeof(wc));
    wc.lpfnWndProc = probe_input_wndproc;
    wc.hInstance = hinst;
    wc.hCursor = LoadCursor(nullptr, IDC_ARROW);
    wc.hbrBackground = (HBRUSH)(COLOR_WINDOW + 1);
    wc.lpszClassName = "WineInputProbe";
    RegisterClassA(&wc);
    HWND hwnd = CreateWindowExA(0, wc.lpszClassName, "WineInputProbe",
                                WS_OVERLAPPEDWINDOW | WS_VISIBLE,
                                100, 100, 320, 200, nullptr, nullptr, hinst, nullptr);
    if (!hwnd) { std::printf("error=CreateWindow %lu\n", GetLastError()); return 2; }
    ShowWindow(hwnd, SW_SHOW);
    SetForegroundWindow(hwnd);
    SetActiveWindow(hwnd);
    SetFocus(hwnd);
    std::printf("input_ready=1\n");
    std::printf("input_foreground=%d\n", GetForegroundWindow() == hwnd ? 1 : 0);
    DWORD start = GetTickCount();
    MSG msg;
    while (GetTickCount() - start < (DWORD)hold_ms) {
        while (PeekMessageA(&msg, nullptr, 0, 0, PM_REMOVE)) {
            if (msg.message == WM_QUIT) break;
            TranslateMessage(&msg);
            DispatchMessageA(&msg);
        }
        Sleep(5);
    }
    std::printf("input_keydown=%d\n", input_keydown);
    std::printf("input_lbuttondown=%d\n", input_lbuttondown);
    std::printf("input_mousemove=%d\n", input_mousemove);
    DestroyWindow(hwnd);
    return input_keydown > 0 ? 0 : 3;
}

static int probe_debug_child(void) {
    std::printf("debug_child_started\n");
    std::fflush(stdout);
    OutputDebugStringA("wine-capability-probe-debug-string");
    return 0;
}

static int probe_debug(int argc, char **argv) {
    if (argc > 1 && std::strcmp(argv[1], "debug_child") == 0) return probe_debug_child();
    char exe[MAX_PATH];
    GetModuleFileNameA(nullptr, exe, MAX_PATH);
    char cmd[MAX_PATH + 64];
    std::snprintf(cmd, sizeof(cmd), "\"%s\" debug_child", exe);
    STARTUPINFOA si;
    PROCESS_INFORMATION pi;
    std::memset(&si, 0, sizeof(si)); si.cb = sizeof(si);
    std::memset(&pi, 0, sizeof(pi));
    if (!CreateProcessA(nullptr, cmd, nullptr, nullptr, FALSE, DEBUG_ONLY_THIS_PROCESS,
                        nullptr, nullptr, &si, &pi)) {
        std::printf("error=CreateProcess debug %lu\n", GetLastError());
        return 2;
    }
    int events = 0, create_seen = 0, readmem = 0, output_seen = 0;
    DWORD start = GetTickCount();
    int running = 1;
    while (running && GetTickCount() - start < 5000) {
        DEBUG_EVENT ev;
        if (!WaitForDebugEvent(&ev, 250)) continue;
        events++;
        DWORD cont = DBG_CONTINUE;
        if (ev.dwDebugEventCode == CREATE_PROCESS_DEBUG_EVENT) {
            create_seen = 1;
            unsigned char byte = 0; SIZE_T n = 0;
            if (ev.u.CreateProcessInfo.lpStartAddress &&
                ReadProcessMemory(ev.u.CreateProcessInfo.hProcess,
                                  (LPCVOID)ev.u.CreateProcessInfo.lpStartAddress, &byte, 1, &n) && n == 1)
                readmem = 1;
            if (ev.u.CreateProcessInfo.hFile) CloseHandle(ev.u.CreateProcessInfo.hFile);
        } else if (ev.dwDebugEventCode == OUTPUT_DEBUG_STRING_EVENT) {
            output_seen = 1;
        } else if (ev.dwDebugEventCode == EXIT_PROCESS_DEBUG_EVENT) {
            running = 0;
        }
        ContinueDebugEvent(ev.dwProcessId, ev.dwThreadId, cont);
    }
    if (running) { TerminateProcess(pi.hProcess, 1); }
    DWORD code = 0; GetExitCodeProcess(pi.hProcess, &code);
    CloseHandle(pi.hThread); CloseHandle(pi.hProcess);
    std::printf("debug_events=%d\n", events);
    std::printf("debug_create_seen=%d\n", create_seen);
    std::printf("debug_read_memory=%d\n", readmem);
    std::printf("debug_output_seen=%d\n", output_seen);
    int ok = create_seen && readmem && !running;
    std::printf("debug_ok=%d\n", ok);
    return ok ? 0 : 3;
}

int main(int argc, char **argv) {
    setvbuf(stdout, nullptr, _IONBF, 0);
    if (argc < 2) {
        std::printf("usage: wine_probe <arch|gdi|vk|d3d9|d3dx9|dsound|dinput|shm|debug> [args]\n");
        return 1;
    }
    const char *mode = argv[1];
    if (std::strcmp(mode, "arch") == 0) {
        std::printf("arch=%u\n", (unsigned)(sizeof(void*) * 8));
        return 0;
    }
    if (std::strcmp(mode, "gdi") == 0) return probe_gdi(argc, argv);
    if (std::strcmp(mode, "vk") == 0) return probe_vk();
    if (std::strcmp(mode, "d3d9") == 0) return probe_d3d9(argc, argv);
    if (std::strcmp(mode, "d3dx9") == 0) return probe_d3dx9(argc, argv);
    if (std::strcmp(mode, "dsound") == 0) return probe_dsound();
    if (std::strcmp(mode, "dinput") == 0) return probe_dinput();
    if (std::strcmp(mode, "dinput_echo") == 0) return probe_dinput_echo(argc, argv);
    if (std::strcmp(mode, "shm") == 0 || std::strcmp(mode, "shm_child") == 0) return probe_shm(argc, argv);
    if (std::strcmp(mode, "debug") == 0 || std::strcmp(mode, "debug_child") == 0) return probe_debug(argc, argv);
    if (std::strcmp(mode, "input") == 0) return probe_input(argc, argv);
    std::printf("error=unknown mode %s\n", mode);
    return 1;
}
