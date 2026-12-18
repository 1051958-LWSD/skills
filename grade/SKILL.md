---
name: grade
description: Review a project and report a letter grade. Use when asked to review an entire project or compare several projects.
---

Assume the project is meant to be complete and ready to ship. Review and verify the full code-base and look for mistakes and performance regressions as you go. Use subagents to parallelize if possible. Report a letter grade and points to address in the following format. For example:

***

**Arensky is currently a B+.** I verified with Node 26.15 and Rust 1.100.1 matching the CI, and then probed suspicious spots myself. All the checks passed:
|  | Check | Result |
| --: | --- | --- |
| 🟢 | `cargo` `doc`/`fmt` and `clippy` | Clean |
| 🟢 | End-to-end (`happy-dom`) | Works |
| 🟢 | `npm audit` and `tsc` | Clean |
| 🟢 | Plugin tests | 4 of 4 |
| 🟢 | Runtime tests | 35 of 35 |
| 🟢 | Rust tests | 16 of 16 |
| 🟢 | Scaffold | Works |

Specific problems I found:
1. **Module-level data leaks into the HTML.** A handler that touches a module-level const captures it, and the value is serialized into the page. I rendered a handler that used `SECRET.apiKey` and the key appeared in `data-ar-attrs`, with no diagnostic.
2. **The compiler hoists every arrow in a component, not just event handlers.** This contradicts the README and crate docs. In a real build, `nums.map(x => x * 2).filter(x => x > 2)` produced two redundant client chunks. Each runs through `wrap` on every server call.
3. **`<When>` ships the branch that isn't showing.** A component inside a `<When condition=${isAdmin()}>` ran on the server for a guest, and its markup arrived in a `<template>`.
4. **The `${n()}` → `n` rewrite also applies to component props.** The child receives the accessor, and `count + 1` printed the function's source into the page. `${n() * 2}` is silently static.
5. **Tag names aren't validated.** `<${tag}>` with `"img src=x onerror=alert(1)"` was emitted as-is, while attribute names go through `valid()`.

…and some weak spots:
* `client/core.ts`, `elements.ts` and `arrival.ts` are never loaded by any test (~1,100 lines, the whole browser half). `server/loop.ts` has ~30% line coverage and `when.ts` ~24% branch coverage.
* `start` is `vite preview`, which Vite says isn't for production. Only `GET /` is served, there's no routing or request context, and the plugin server doesn't pass the nonce like in `SECURITY.md`.

Finally, smaller mistakes:
* `npm run bump` breaks `npm test`: `cargo test --locked` failed on `Cargo.lock`.
* CI uses `npm install` rather than `npm ci`, runs `cargo test` without `--locked`, and uses unpinned `@stable` and `@v4` actions.
* The plugin's `scan()` swallows every error with `catch { continue }`, so a broken file silently loses its handlers.
* The scaffold ships no `.gitignore`.
