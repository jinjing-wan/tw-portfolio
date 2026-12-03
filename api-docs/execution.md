# Kernel Launch & Error Handling

This page covers the two parts of a GPU runtime that are easiest to document
badly: **how work is submitted**, and **how failures come back**.

Unlike the [Runtime layer](runtime.md) page — which is generated from Doxygen
XML by Breathe — the symbols here are written directly in the Sphinx **C++
domain**. Both mechanisms feed the same `objects.inv`, so a symbol declared
either way is equally cross-referenceable from the main site. That is the point
of the comparison: a documentation set does not have to choose between
"extracted" and "hand-written", it has to know which is which.

## Launch geometry

:::{cpp:struct} gxDim3
3-D launch geometry. The z-dimension defaults to 1, so 1-D and 2-D launches
leave it unset.
:::

## Submitting work

:::{cpp:function} gxError_t gxLaunchKernel(gxFunction_t func, gxDim3 gridDim, gxDim3 blockDim, void **kernelParams, size_t sharedMemBytes, gxStream_t stream)
Enqueue a device function onto `stream` (null selects the default stream).

* `func` — device function handle, resolved from a module already loaded
  through the Driver layer.
* `gridDim` / `blockDim` — launch geometry, in blocks and in threads.
* `kernelParams` — array of pointers to the individual arguments: entry *i*
  points to argument *i*. The array **and** the values it points to must stay
  alive until the launch has been consumed by the device. This is a
  use-after-free trap that every runtime documents, and every user hits anyway.
* `sharedMemBytes` — dynamic shared memory per block, in bytes; pass `0` when
  the kernel declares none.

:::{note}
A return value of `GX_SUCCESS` means the launch was **enqueued**, not that the
kernel ran correctly. This single sentence is the most-repeated line in any GPU
programming guide, and it is the reason the error API below exists.
:::

## Why "enqueued" is not "succeeded"

Kernel execution is asynchronous by design: the host thread hands work to the
device and moves on. Argument validation, out-of-bounds access, and illegal
instruction faults are therefore detected *later*, on the device, and are
reported to a later API call — typically the next synchronisation or the next
call that touches the same stream.

The consequence for documentation is structural, not cosmetic. An error-code
reference that lists a hundred codes but never explains **when** each one is
raised leaves the reader unable to act. Every error entry needs the phase it
belongs to: enqueue-time, synchronisation-time, or teardown.

## Retrieving errors

:::{cpp:function} gxError_t gxGetLastError(void)
Return and **clear** the last error recorded for the calling host thread.
:::

:::{cpp:function} gxError_t gxPeekAtLastError(void)
Return the last error **without** clearing it — used when the error must be
inspected more than once, for example by a diagnostic layer and then by the
caller.
:::

:::{cpp:function} const char *gxGetErrorString(gxError_t error)
Human-readable English description of an error code. Never returns null.
:::

:::{cpp:function} const char *gxGetErrorName(gxError_t error)
Symbolic name of an error code, e.g. `GX_ERROR_OUT_OF_MEMORY`. Never returns
null.
:::

:::{warning}
The "last error" slot is **per host thread**, not per stream and not per
device. Two host threads sharing one stream do not share one error slot. When
you document either function, state the scope explicitly — silently assuming a
process-wide slot is one of the most common documentation defects in this area.
:::

## What this sample deliberately does not model

The interface above is a *contract sample*, not a shipping runtime. The
following surfaces are real in vendor stacks and are intentionally absent here,
because modelling them adds no new documentation problem while tripling the
symbol count:

| Surface | Why it is absent from this sample |
|---|---|
| Graph capture and replay | Same symbol-per-call pattern; adds no new doc structure |
| Peer-to-peer access across devices | Only meaningful with multi-GPU hardware semantics |
| Unified / managed memory migration hints | Behaviour depends on hardware page-migration support |
| Texture and surface objects | Graphics-side; outside an inference-stack API |
| Stream callbacks | Host-side invocation ordering, hard to describe without real timing |
| Kernel attribute and occupancy queries | Needs a real compiler toolchain to be truthful |

The honest scope statement matters more than the count of documented symbols.
A reader who is told what is missing can calibrate; a reader who is not told
will assume the stack is complete and file a bug against the documentation.
