<!-- Shared SVG viewport. One line weight and one arrowhead scale deck-wide
     (SCALE-55). Every figure in this deck draws inside this frame so geometry
     is comparable slide to slide. -->
<script setup>
defineProps({ w: { default: 868 }, h: { default: 330 }, pad: { default: 0 } })
</script>
<template>
  <svg :viewBox="`0 0 ${w} ${h}`" preserveAspectRatio="xMinYMin meet" :style="{width:'100%',height:'auto',maxHeight:(h)+'px'}"
       fill="none" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <marker id="ah" viewBox="0 0 10 10" refX="9.2" refY="5"
              markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M0,0.6 L10,5 L0,9.4 z" fill="#1B1B1E"/>
      </marker>
      <marker id="ah-a" viewBox="0 0 10 10" refX="9.2" refY="5"
              markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M0,0.6 L10,5 L0,9.4 z" fill="#1B1B1E"/>
      </marker>
      <marker id="ah-m" viewBox="0 0 10 10" refX="9.2" refY="5"
              markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M0,0.6 L10,5 L0,9.4 z" fill="#8D99AE"/>
      </marker>
      <marker id="ah-v" viewBox="0 0 10 10" refX="9.2" refY="5"
              markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M0,0.6 L10,5 L0,9.4 z" fill="#1B1B1E"/>
      </marker>
      <marker id="ah-w" viewBox="0 0 10 10" refX="9.2" refY="5"
              markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M0,0.6 L10,5 L0,9.4 z" fill="#FFFFFF"/>
      </marker>
    </defs>
    <slot />
  </svg>
</template>
<style scoped>
svg { font-family: var(--sans); }
svg :deep(text) { font-size: 17px; fill: #1B1B1E; }
svg :deep(text.m) { font-family: var(--mono); }
svg :deep(text.s) { font-size: 14px; fill: #4A5666; }
svg :deep(text.a) { fill: #1B1B1E; font-weight: 600; }
svg :deep(text.v) { fill: #1B1B1E; font-weight: 600; }
svg :deep(text.q) { fill: #4A5666; }
svg :deep(text.c) { fill: #1B1B1E; font-family: var(--mono); }
svg :deep(text.b) { font-weight: 600; }
svg :deep(text.w) { fill: #FFFFFF; }
</style>
