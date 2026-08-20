<!-- KaTeX inside raw HTML.

     Slidev's markdown pipeline renders $...$ only in markdown text nodes, so
     maths written inside a <div> stays literal source. Every "broken equation"
     in this deck was that. This component renders it directly instead, so an
     expression is real typeset maths wherever it appears. -->
<script setup>
import katex from 'katex'
import 'katex/dist/katex.min.css'
import { computed } from 'vue'
const p = defineProps({ f: String, block: Boolean })
const html = computed(() =>
  katex.renderToString(p.f ?? '', {
    displayMode: !!p.block, throwOnError: false, strict: false,
  })
)
</script>
<template><span v-html="html" :class="block ? 'kt-block' : 'kt-inline'"/></template>
<style scoped>
.kt-inline :deep(.katex) { font-size: 1.02em; }
.kt-block  { display: block; margin: 6px 0; }
</style>
