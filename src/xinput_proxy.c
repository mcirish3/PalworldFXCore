/*
 * xinput1_3.dll proxy. Palworld's exe imports XInput1_3.dll, so a copy next to
 * the exe loads at startup, before the engine creates its threads. Each export
 * is a single jump to the real function, so arguments and calling convention
 * pass through untouched. XInput 1.3's exports have not changed since the
 * DirectX June 2010 release, so the same list works on Windows 10 and 11.
 *
 * The real DLL is System32\XInput1_3.dll (installed by the DirectX runtime the
 * game needs anyway). If it is missing, XInput1_4.dll, which ships with Windows,
 * stands in for every export it shares.
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>

void FXCore_Start(HMODULE self);

#define PROXY_COUNT 12
void *g_xi[PROXY_COUNT];
static const WORD g_ord[PROXY_COUNT] = { 1, 2, 3, 4, 5, 6, 7, 8, 100, 101, 102, 103 };

/* Any export the real DLL lacks: XInput reports a missing controller this way. */
static DWORD WINAPI Missing(void) { return ERROR_DEVICE_NOT_CONNECTED; }

__asm__(
    ".text\n"
    ".globl Xi_1\nXi_1: jmp *g_xi+0(%rip)\n"
    ".globl Xi_2\nXi_2: jmp *g_xi+8(%rip)\n"
    ".globl Xi_3\nXi_3: jmp *g_xi+16(%rip)\n"
    ".globl Xi_4\nXi_4: jmp *g_xi+24(%rip)\n"
    ".globl Xi_5\nXi_5: jmp *g_xi+32(%rip)\n"
    ".globl Xi_6\nXi_6: jmp *g_xi+40(%rip)\n"
    ".globl Xi_7\nXi_7: jmp *g_xi+48(%rip)\n"
    ".globl Xi_8\nXi_8: jmp *g_xi+56(%rip)\n"
    ".globl Xi_100\nXi_100: jmp *g_xi+64(%rip)\n"
    ".globl Xi_101\nXi_101: jmp *g_xi+72(%rip)\n"
    ".globl Xi_102\nXi_102: jmp *g_xi+80(%rip)\n"
    ".globl Xi_103\nXi_103: jmp *g_xi+88(%rip)\n"
);

static HMODULE LoadSystem(const wchar_t *name)
{
    wchar_t path[MAX_PATH];
    UINT n = GetSystemDirectoryW(path, MAX_PATH);
    if (!n || n + lstrlenW(name) + 2 >= MAX_PATH) return NULL;
    lstrcatW(path, L"\\");
    lstrcatW(path, name);
    return LoadLibraryW(path);
}

static void Resolve(void)
{
    HMODULE real = LoadSystem(L"XInput1_3.dll");
    if (!real) real = LoadSystem(L"XInput1_4.dll");
    for (int i = 0; i < PROXY_COUNT; i++) {
        FARPROC p = real ? GetProcAddress(real, MAKEINTRESOURCEA(g_ord[i])) : NULL;
        g_xi[i] = p ? (void *)p : (void *)Missing;
    }
}

BOOL WINAPI DllMain(HINSTANCE inst, DWORD reason, LPVOID reserved)
{
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) {
        DisableThreadLibraryCalls(inst);
        Resolve();            /* a System32 DLL: safe to load here */
        FXCore_Start(inst);   /* spawns a thread; only light kernel32 file I/O under loader lock */
    }
    return TRUE;
}
