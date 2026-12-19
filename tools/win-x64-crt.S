// Windows x64 cross-link CRT shim (only linked when cross-compiling from macOS/Linux).
// Provides the two compiler-emitted MSVC symbols missing without a Windows SDK:
//   - _fltused: marker symbol emitted when floating-point is used
//   - __chkstk: standard x86-64 Windows 4KB stack guard-page prober (preserves RAX/R10/R11)

.section .data
.globl _fltused
.align 4
_fltused:
    .long 1

.section .text
.globl __chkstk
.align 16
__chkstk:
    pushq   %rcx
    pushq   %rax
    cmpq    $0x1000, %rax
    lea     24(%rsp), %rcx
    jb      1f
2:
    subq    $0x1000, %rcx
    testq   %rcx, (%rcx)
    subq    $0x1000, %rax
    cmpq    $0x1000, %rax
    ja      2b
1:
    subq    %rax, %rcx
    testq   %rcx, (%rcx)
    popq    %rax
    popq    %rcx
    ret
