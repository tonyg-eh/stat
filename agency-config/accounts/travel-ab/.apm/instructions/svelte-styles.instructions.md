---
description: Svelte component style scoping
applyTo: "**/*.svelte"
---

# Svelte styles

- A component's styles target the markup it renders.
- A parent's layout reaches a child through a CSS custom property set in the parent's stylesheet.
- `:global` is for markup the component doesn't render, such as a third-party iframe.
