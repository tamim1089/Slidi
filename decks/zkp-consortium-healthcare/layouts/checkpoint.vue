<!-- Retrieval slide. The answer is absent on purpose. -->
<template>
  <div class="slidev-layout k-cp">
    <div class="k-cp-tag">checkpoint</div>
    <slot />
  </div>
</template>
<style scoped>
.k-cp {
  background: var(--wash); height: 100%;
  display: flex; flex-direction: column; justify-content: center;
  padding: calc(var(--u) * 5) calc(var(--u) * 9);
}
.k-cp-tag {
  font-family: var(--mono); font-size: 16px; letter-spacing: 0.18em;
  text-transform: uppercase; color: var(--muteText);
  margin-bottom: calc(var(--u) * 3);
}
.k-cp :deep(h1) { font-size: 40px; max-width: 26ch; margin: 0; border: 0 !important; }
.k-cp :deep(p) { color: var(--muteText); font-size: 22px; margin-top: calc(var(--u)*3); }
</style>
