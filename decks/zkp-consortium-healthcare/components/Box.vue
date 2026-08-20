<!-- A labelled block. HIER-01: it models a component, never fills space. -->
<script setup>
defineProps({
  x: Number, y: Number, w: { default: 150 }, h: { default: 56 },
  label: String, sub: String, tone: { default: 'ink' }, fs: { default: 17 }
})
const stroke = { ink:'#1B1B1E', accent:'#1B1B1E', mute:'#8D99AE', verify:'#1B1B1E', code:'#1B1B1E' }
const fill   = { ink:'#FFFFFF', accent:'#FFFFFF', mute:'#FFFFFF', verify:'#FFFFFF', code:'#FFFFFF' }
</script>
<template>
  <g>
    <rect :x="x" :y="y" :width="w" :height="h" rx="0"
          :stroke="stroke[tone]" :fill="fill[tone]" stroke-width="1.5"/>
    <text :x="x + w/2" :y="y + (sub ? h/2 - 4 : h/2 + 6)" text-anchor="middle"
          :font-size="fs" :fill="tone==='accent' ? '#1B1B1E' : '#1B1B1E'"
          :font-weight="tone==='accent' ? 600 : 500">{{ label }}</text>
    <text v-if="sub" :x="x + w/2" :y="y + h/2 + 16" text-anchor="middle"
          class="s">{{ sub }}</text>
  </g>
</template>
