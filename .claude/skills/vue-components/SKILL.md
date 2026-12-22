---
name: vue-components
description: House rules for Vue 3 components with TypeScript and Tailwind. Use when creating or reviewing a .vue file.
---

# Vue components

The house rules. Types follow the `typescript` skill, tests the `tests` skill. When the repo has a design system, use its tokens and components.

- `<script setup lang="ts">`, in this order: imports, props and emits, state and computed, methods, lifecycle hooks. Destructure props.
- Business logic lives in composables or plain functions, which can be tested without mounting anything. The component renders and handles input.
- No logic in the template beyond a condition or a loop: use a computed.
- A component past about 600 lines is doing too much. Extract functions and sub-components.
- Missing or null data shows a fallback. It never throws in render.
- Style with Tailwind utilities, responsive and dark variants included. Shared styling becomes a component, not custom CSS.
- Semantic elements first, ARIA where they are not enough, and visible, managed focus on anything interactive.
