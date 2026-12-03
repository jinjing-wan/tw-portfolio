# 示例 API Reference

This is the **API reference** for the 示例 AI inference GPU software stack.
It is a separate Sphinx project from the main documentation site
(`docs/`), and the two are linked through **Intersphinx** — the main site
references the API symbols defined here by name, and Sphinx resolves them
automatically.

The stack is exposed through three layered APIs. Higher layers are built on
top of lower ones:

- **Operator Library** (`gxGemm`, `gxConv2dForward`, …) — top, NN primitives
- **Runtime Layer** (`gx*` C API) — middle, device / memory / stream / event
- **Driver Layer** (`gxDrv*`) — bottom, direct GPU + OS access

## Layers

```{toctree}
:maxdepth: 2

runtime
execution
operator
driver
```

## Runtime API vs Driver API

The two lower layers are not an arbitrary split. They exist because two
different kinds of callers need two different levels of control, and the
boundary has consequences the documentation has to state up front:

| Aspect | Runtime Layer (`gx*`) | Driver Layer (`gxDrv*`) |
|---|---|---|
| Initialization | Automatic, on first call | Explicit — `gxDrvInit` |
| Context handling | Implicit — a primary context per device | Explicit — `gxDrvCtxCreate` |
| Module loading | Automatic, from the embedded image | Manual — `gxDrvModuleLoad` |
| Typical caller | Applications, prototypes, samples | Frameworks, libraries, multi-tenant services |
| Complexity vs control | Low complexity, limited control | High complexity, full control |
| Documentation burden | Explain defaults the reader did not choose | Explain lifecycle the reader must not get wrong |

### Driver Layer — `gxDrv*`

The lowest layer. Talks directly to the GPU and the OS: driver
initialization, device enumeration, context / module management, and
device-memory allocation. Application code rarely calls it directly; the
Runtime layer wraps it.

### Runtime Layer — `gx*`

A C-style, handle-based runtime API (opaque handles, enumerations, status
codes). This is the primary surface most applications use: device
management, memory, streams, and events. It is rendered automatically from
Doxygen XML via Breathe — **zero hand-written duplication**.

### Launch & Error Handling — `gxLaunchKernel` / `gxGetLastError`

The submission and failure-reporting surface of the Runtime layer, documented
on its own page: launch geometry, the "enqueued is not succeeded" contract, and
the per-thread error slot. Symbols there are written directly in the Sphinx C++
domain, which is why that page and this one both feed the same
`objects.inv` — see [Kernel Launch & Error Handling](execution.md).

### Operator Library — `gx*Forward` / `gxGemm`

The highest layer. Performance-critical neural-network primitives
(matrix multiply, convolution, normalization, activation, pooling) built on
top of the Runtime layer. Documented with the Sphinx C++ domain so each
operator is a first-class, cross-referenceable symbol.
