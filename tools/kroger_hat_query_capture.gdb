# One-run GTR2 HAT query/reader correlation capture.
# Before sourcing, set $imagebase to the GTR2.exe runtime image base printed by
# runtime_harness.py/gdb_capture.log for THIS process. Stock PE ImageBase=0x400000.
# The recorded sites are static PE VAs; do not reuse a prior run's absolute VAs.
# Example from nsr-105-v4: imagebase=0x740000 -> bias=0x340000.

set pagination off
set confirm off
handle SIGUSR1 nostop noprint pass
set $imagebase = 0x740000
set $load_bias = $imagebase - 0x400000
set $query_count = 0
set $query_limit = 512

# HATManager::Query return followed by mov [esi+0xec],eax.
hbreak *($load_bias + 0x58053c)
commands 1
 silent
 set $query_count = $query_count + 1
 printf "QUERY n=%d wheel=%p parent_candidate=%p result=%p stored=%p\n", $query_count, $esi, ($esi - 0x3f24), $eax, *(unsigned int*)($esi+0xec)
 if $query_count >= $query_limit
  disable 1
  printf "QUERY_LIMIT reached; query breakpoint disabled, waiting for reader\n"
 end
 continue
end

# Null/non-null wheel-slot reader that precedes the 0x51d61f access.
hbreak *($load_bias + 0x51d61f)
commands 2
 silent
 printf "MONITOR_READER query_count=%d edi=%p reader_parent_candidate=%p edx=%p slot=%p\n", $query_count, $edi, ($edi - 0x4010), $edx, *(unsigned int*)$edi
 detach
 quit
end

continue
