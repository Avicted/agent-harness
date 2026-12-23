---
name: low-level
description: Rules for writing low-level code that serves the hardware - arenas, whole-file input, cache-aware data layout, hot loops, GPU memory and copies, and no abstractions the hardware does not benefit from. Use before planning, writing or reviewing systems, embedded, engine, GPU, shader, SIMD, allocator or driver code, or any code whose goal is speed, in any language.
---

# Low-level code

Write the code this way from the first version. Do not write the usual version first and offer to optimize it later.

The hardware is the platform. Most slow code waits for memory, so design the data first and the code around it.

Correct comes first, and the project's own rules win. In code that is not hot, `engineering.md` holds as it is. In a hot path, these
rules win over its "plain code beats clever code", and a short comment says why the code looks as it does.

## Measure

- Know the target: CPU or GPU, cache sizes, line size, memory and bandwidth. Do not assume a 64-byte line; ask or look it up.
- Estimate first: bytes touched, cache lines, bandwidth. Then measure an optimized build on real data, before and after.
- Report both numbers, the machine and the compiler flags. Never claim "faster" without them. If a change does not measure, take it out.

## Memory

- Never allocate or free many single objects, by any allocator or system call. Group them by lifetime in an arena and free them
  together. Use the project's own arena before writing one.
- Decide the capacity up front and handle running out. Embedded: a static buffer, no heap after start-up. With virtual memory: reserve
  the address space and commit on demand, so that pointers stay valid.
- No allocation in a hot loop. One arena per thread, not one behind a lock.
- Files: never line by line. Take the whole file as one buffer and parse in place: one large `read` into an arena for a single pass,
  `mmap` for repeated, random or shared access. A file larger than memory is read in large chunks. A mapped file that is truncated by
  someone else crashes the reader.

## Cache

- Lay data out for the loop that reads it: contiguous arrays, walked in order. Indices instead of pointers; no linked lists or trees of
  single nodes in a hot path.
- Split hot fields from cold ones. Use a struct of arrays when a loop reads few of the fields, an array of structs when it reads most.
- Shrink structs first: order the fields by size, use the smallest type that holds the range. Pad only to keep data written by
  different threads on different lines (false sharing), or where SIMD, DMA or the GPU requires an alignment.
- Work larger than the cache is done in blocks that fit in it.

## Hot loops

- Move decisions out of the loop: sort or split the data by case, and run one tight loop for each.
- Go branchless when the branch is unpredictable. A predictable branch is nearly free, and branchless code always waits for its inputs.
- Read the generated assembly: the compiler may turn a branchless expression into a branch, or the other way round, or fail to
  vectorize. Say what you found.
- Help the compiler before writing intrinsics: no aliasing, known counts, no calls it cannot inline. Break long dependency chains.

## GPU

- For every buffer and texture, say where it lives, who writes it, who reads it, how often, and how it gets there.
- Large data that stays goes to GPU-only memory through a staging copy; textures always, so that the driver can use its own layout
  and compression. Small data that changes every frame goes straight into persistently mapped memory, from a bump allocator.
- Never read from write-combined memory on the CPU. Read back through cached memory, frames later, without stalling.
- Few large allocations, divided by you. Batch the copies and the barriers.
- Neighbouring threads read neighbouring addresses, so that the hardware can merge the accesses. Align structs for wide loads: 16 bytes.
- Keep threads in one group on the same path, and count registers: divergence and spilling cost more than arithmetic.
- The layout is one definition shared by CPU and GPU code, or it is checked with static asserts.
- Architectures and APIs differ. Look up the vendor's guide for the target instead of trusting memory.

## Abstractions

- In a hot path, an abstraction must match something the hardware does: a batch, a stream, a block, a pass. One that only models the
  human view of the problem, such as an object for each thing with virtual calls, stays out.
- Handle many at a time. A function that takes one item hides the loop from the compiler and from you.
