/* Blood has no global that can change. A few things belong to the whole process all the same: the
   language everything is written in is one. */
#include <stdatomic.h>

static _Atomic(unsigned long) slots[16];

unsigned long strata_slot(unsigned n) { return atomic_load_explicit(&slots[n & 15], memory_order_acquire); }
void strata_slot_set(unsigned n, unsigned long v) { atomic_store_explicit(&slots[n & 15], v, memory_order_release); }
