---
name: Native page navigation
description: Avoid confusing the app preview's parent frame with the retired conversation-export homepage wrapper.
---

Do not use `window.parent !== window` alone to decide whether public page navigation or scrolling must be delegated to a parent.

**Why:** The ordinary public document also runs inside a parent iframe in the app preview. The old conversation export relied on a special parent message bridge; public pages do not have that bridge.

**How to apply:** Prefer native links, document hashes, local scrolling, and local viewport sizing for public pages. If an isolated legacy export needs a bridge, detect it explicitly rather than inferring it from the presence of a parent.
