# API Reference

The 示例 AI inference GPU software stack is exposed through **three
layered APIs**. The full API reference is maintained as a **separate Sphinx
project** (`api-docs/`) and published under `/api`. This site cross-references
its symbols by name through **Intersphinx**: write a function name such as
{cpp:func}`gxMalloc` and Sphinx resolves it to the API reference page
automatically — no hand-written URLs, and the link follows renames.

```{mermaid}
flowchart TD
    APP[User Application]
    OP[Operator Library<br/>gxGemm / gxConv2dForward / ...]
    RT[Runtime Layer<br/>gx* C API]
    DR[Driver Layer<br/>gxDrv* low-level]
    HW[示例 AI GPU]
    APP --> OP --> RT --> DR --> HW
```

## Driver Layer — `gxDrv*`

The lowest layer: driver initialization, device enumeration, context /
module management, device-memory allocation. Rarely called directly by
applications; the Runtime layer wraps it. Example entry point:
{cpp:func}`gxDrvInit`. Full list → <a href="../api/driver.html">Driver API</a>.

## Runtime Layer — `gx*`

The primary surface most applications use: a C-style, handle-based API for
device management, memory, streams, and events. Example symbols:
{cpp:func}`gxGetDeviceCount`, {cpp:func}`gxMalloc`, {cpp:func}`gxMemcpy`,
{cpp:func}`gxStreamCreate`, {cpp:func}`gxEventRecord`. These are rendered
from Doxygen XML by Breathe in the API reference project — zero hand-written
duplication. Full list → <a href="../api/runtime.html">Runtime API</a>.

## Launch & Error Handling — `gxLaunchKernel` / `gxGetLastError`

Submission and failure reporting live on their own page, because they carry the
one contract that cannot be inferred from a signature: a launch that returns
success has only been **enqueued**. Argument faults and illegal instructions
surface later, usually at the next synchronisation. Symbols:
{cpp:func}`gxLaunchKernel`, {cpp:func}`gxGetLastError`,
{cpp:func}`gxGetErrorString`. Full list →
<a href="../api/execution.html">Launch & Error Handling</a>.

:::{admonition} Why this deserves its own page
:class: note

An error-code table that lists every code but never says **when** each one is
raised leaves the reader unable to act. Splitting launch from error retrieval
forces the document to state the phase — enqueue-time, synchronisation-time, or
teardown — instead of letting a hundred codes pile up in one flat list.
:::

## Beyond signatures: what a compatibility layer's docs must carry

The symbol list is the easy part. A stack that is *compatible with* an
established API — which is the normal situation for GPU vendors entering an
ecosystem that already has one — has a second documentation obligation that no
signature table can satisfy: **the divergence list**.

The two mainstream porting strategies produce two different deliverables:

| Porting strategy | What changes at the source level | What the docs must ship |
|---|---|---|
| Symbol renaming | Every call renamed into the vendor namespace (e.g. an allocation call becomes `musaMalloc`, and the tooling ships on the order of several hundred mapping rules) | A complete old-name → new-name mapping table, plus the unsupported subset |
| Source-level bridge | Calls keep their original names; a vendor compiler and bridge layer translate them | A list of interfaces the bridge does **not** cover, plus per-interface behaviour differences |

Either way, the value of the documentation sits in the **10% that does not
carry over**, not in the 90% that does: precision differences, changed default
stream semantics, unsupported attributes, silently different error codes. That
content is written from a migration matrix and validated against real ports —
it cannot be generated from headers, and it is the part of the job that a
template-driven static site generator has no answer for either.

## Operator Library — `gxGemm` / `gxConv2dForward` / …

The highest layer: performance-critical NN primitives (matrix multiply,
convolution, normalization, activation, pooling) built on the Runtime layer.
Example: {cpp:func}`gxGemm`, {cpp:func}`gxConv2dForward`,
{cpp:func}`gxBatchNormForward`, {cpp:func}`gxSoftmaxForward`. Each is a
first-class, cross-referenceable symbol. Full list →
<a href="../api/operator.html">Operator Library</a>.

:::{admonition} Why a separate API-reference project?
:class: note

Splitting the API reference into its own Sphinx project lets the two sites
share a **single source of truth** for symbols. A rename in the API project
ripples to every cross-reference here automatically via `objects.inv` —
exactly the symbol-level, cross-project linking that template-based static
site generators (e.g. Docusaurus) lack out of the box.
:::
