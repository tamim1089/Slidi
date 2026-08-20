<!-- One dial, two ends. Used once, for the privacy/accountability tension. -->
<script setup>
const P = defineProps({ cx:{default:300}, cy:{default:210}, r:{default:150},
  at:{default:0.5}, left:String, right:String })
const pt = t => { const a = Math.PI*(1-t); return [P.cx + P.r*Math.cos(a), P.cy - P.r*Math.sin(a)] }
</script>
<template>
  <g>
    <path :d="`M ${cx-r} ${cy} A ${r} ${r} 0 0 1 ${cx+r} ${cy}`" stroke="#8D99AE" stroke-width="2" fill="none"/>
    <line :x1="cx" :y1="cy" :x2="pt(at)[0]" :y2="pt(at)[1]" stroke="#1B1B1E" stroke-width="3"/>
    <circle :cx="cx" :cy="cy" r="7" fill="#1B1B1E"/>
    <text :x="cx-r" :y="cy+30" text-anchor="middle" class="s">{{ left }}</text>
    <text :x="cx+r" :y="cy+30" text-anchor="middle" class="s">{{ right }}</text>
  </g>
</template>
