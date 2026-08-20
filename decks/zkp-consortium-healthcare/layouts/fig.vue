<!-- Headline on the left, figure right. GRID-40: asymmetric split, never halves. -->
<template>
  <div class="slidev-layout k-fig">
    <slot />
  </div>
</template>
<style scoped>
.k-fig { height: 100%; display: flex; flex-direction: column; }
</style>
