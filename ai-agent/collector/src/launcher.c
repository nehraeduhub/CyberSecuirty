/*
 * TG-Collect.exe - starts the embedded forensic collector script (TG-Collect.ps1) with Windows PowerShell.
 *
 * The script is stored as resource 101 (RCDATA). It is written to a private temp file, run with
 *   powershell.exe -NoProfile -ExecutionPolicy Bypass -File <temp> <your arguments>
 * and deleted afterwards. The manifest asks for administrator rights (UAC prompt).
 * Arguments are passed through unchanged, e.g.  TG-Collect.exe -CaseRef INC-42 -Destination \\server\share
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <wchar.h>

static const wchar_t *skip_argv0(const wchar_t *cl) {
    if (*cl == L'"') {
        cl++;
        while (*cl && *cl != L'"') cl++;
        if (*cl == L'"') cl++;
    } else {
        while (*cl && *cl != L' ' && *cl != L'\t') cl++;
    }
    while (*cl == L' ' || *cl == L'\t') cl++;
    return cl;
}

int wmain(void) {
    HRSRC res = FindResourceW(NULL, MAKEINTRESOURCEW(101), MAKEINTRESOURCEW(10)); /* RT_RCDATA */
    if (!res) { fwprintf(stderr, L"Embedded collector script not found.\n"); return 2; }
    HGLOBAL h = LoadResource(NULL, res);
    DWORD size = SizeofResource(NULL, res);
    const void *data = LockResource(h);
    if (!data || !size) { fwprintf(stderr, L"Embedded collector script is empty.\n"); return 2; }

    wchar_t tmpdir[MAX_PATH], path[MAX_PATH];
    if (!GetTempPathW(MAX_PATH, tmpdir)) return 3;
    swprintf(path, MAX_PATH, L"%lsTG-Collect-%lu-%lu.ps1", tmpdir, GetCurrentProcessId(), GetTickCount());
    HANDLE f = CreateFileW(path, GENERIC_WRITE, 0, NULL, CREATE_NEW, FILE_ATTRIBUTE_TEMPORARY, NULL);
    if (f == INVALID_HANDLE_VALUE) { fwprintf(stderr, L"Cannot write %ls\n", path); return 3; }
    DWORD written = 0;
    BOOL ok = WriteFile(f, data, size, &written, NULL);
    CloseHandle(f);
    if (!ok || written != size) { DeleteFileW(path); return 3; }

    wchar_t ps[MAX_PATH];
    UINT n = GetSystemDirectoryW(ps, MAX_PATH);
    if (!n || n > MAX_PATH - 40) { DeleteFileW(path); return 4; }
    wcscat(ps, L"\\WindowsPowerShell\\v1.0\\powershell.exe");

    const wchar_t *args = skip_argv0(GetCommandLineW());
    size_t len = wcslen(ps) + wcslen(path) + wcslen(args) + 128;
    wchar_t *cmd = (wchar_t *)HeapAlloc(GetProcessHeap(), HEAP_ZERO_MEMORY, len * sizeof(wchar_t));
    if (!cmd) { DeleteFileW(path); return 5; }
    swprintf(cmd, len, L"\"%ls\" -NoProfile -NonInteractive -ExecutionPolicy Bypass -File \"%ls\" %ls", ps, path, args);

    STARTUPINFOW si; PROCESS_INFORMATION pi;
    ZeroMemory(&si, sizeof si); si.cb = sizeof si; ZeroMemory(&pi, sizeof pi);
    DWORD code = 1;
    if (CreateProcessW(ps, cmd, NULL, NULL, FALSE, 0, NULL, NULL, &si, &pi)) {
        WaitForSingleObject(pi.hProcess, INFINITE);
        GetExitCodeProcess(pi.hProcess, &code);
        CloseHandle(pi.hThread); CloseHandle(pi.hProcess);
    } else {
        fwprintf(stderr, L"Could not start Windows PowerShell (error %lu).\n", GetLastError());
    }
    DeleteFileW(path);
    HeapFree(GetProcessHeap(), 0, cmd);

    /* Started by double-click (own console window): keep it open so the result can be read. */
    DWORD procs[4];
    if (GetConsoleProcessList(procs, 4) <= 1) {
        wprintf(L"\nPress Enter to close this window.");
        getwchar();
    }
    return (int)code;
}
