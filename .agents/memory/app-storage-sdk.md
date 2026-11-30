---
name: App Storage SDK compatibility
description: Why the public-image server keeps the Google Cloud Storage SDK on major version 7.
---

Keep the standard Replit sidecar credentials with the v7 Google Cloud Storage SDK unless a newer major is verified.

**Why:** With the same standard credentials, v8 failed uploads because it attempted to detect a Google Project ID despite `projectId: ''`. The v7 SDK uploaded the original image bytes successfully.

**How to apply:** Before upgrading this dependency, verify a real upload and download through the site's public image route. Do not replace the managed sidecar credentials with manually supplied keys to work around project-ID detection.
