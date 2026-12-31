/* Blood has no global that can change. A few things belong to the whole process all the same: the
   language everything is written in is one. */
#include <stdatomic.h>

static _Atomic(unsigned long) slots[16];

unsigned long strata_slot(unsigned n) { return atomic_load_explicit(&slots[n & 15], memory_order_acquire); }
void strata_slot_set(unsigned n, unsigned long v) { atomic_store_explicit(&slots[n & 15], v, memory_order_release); }

/* The answer of a function with 64 bits of it on every machine: the compilers for 64 and for 32 bits
   have no common way to declare that. */
void strata_wide(unsigned long f, unsigned long a, unsigned long long *out) { *out = ((unsigned long long (*)(unsigned long))f)(a); }
