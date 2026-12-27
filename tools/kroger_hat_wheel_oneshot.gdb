# Safe one-shot Kroger HAT wheel-query/reader capture.
# Set $imagebase to this process's 32-bit GTR2.exe runtime image base before use.
# Static PE ImageBase=0x400000; derive the runtime breakpoint addresses from it.
# This script detaches immediately at the first wheel query or reader event.

set pagination off
set confirm off
handle SIGUSR1 nostop noprint pass
set $imagebase = @IMAGE_BASE@
set $load_bias = $imagebase - 0x400000

# Four-wheel updater's HATManager::Query return/store (one of four wheel records).
hbreak *($load_bias + 0x57f97e)
commands 1
 silent
 printf "WHEEL_QUERY esi=%p parent_candidate=%p eax=%p slot_before_store=%p\n", $esi, ($esi - 0x3f14), $eax, *(unsigned int*)($esi+0xec)
 detach
 quit
end

# If no wheel query executes, capture the monitor reader before its null deref.
hbreak *($load_bias + 0x51d61f)
commands 2
 silent
 printf "MONITOR_READER edi=%p parent_candidate=%p edx=%p slot=%p\n", $edi, ($edi - 0x4010), $edx, *(unsigned int*)$edi
 detach
 quit
end

continue
