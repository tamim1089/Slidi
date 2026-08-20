<!-- Dark section divider. LOAD-76: modules separate on a #121212 canvas. -->
<template>
  <div class="slidev-layout k-divider">
    <slot />
  </div>
</template>
<style scoped>
.k-divider {
  background: var(--night);
  color: #fff;
  height: 100%;
  display: flex; flex-direction: column; justify-content: center;
  padding: calc(var(--u) * 5) calc(var(--u) * 9);
}
.k-divider :deep(h1) {
  color: #fff; font-size: 46px; max-width: 24ch; margin: 0;
  border: 0 !important;
}
.k-divider :deep(p) { color: var(--mute); font-size: 22px; margin-top: calc(var(--u)*3); }
.k-divider :deep(.k-accent) { color: var(--accentDark); }
</style>
