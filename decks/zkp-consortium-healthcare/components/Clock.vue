<!-- Modular arithmetic as wrap-around, not as division (VOICE-06). -->
<script setup>
const P = defineProps({ cx:{default:170}, cy:{default:165}, r:{default:120},
  n:{default:12}, mark:{default:-1}, from:{default:-1}, steps:{default:0}, unit:{default:''} })
const pos = i => { const a = -Math.PI/2 + 2*Math.PI*i/P.n
  return [P.cx + P.r*Math.cos(a), P.cy + P.r*Math.sin(a)] }
const inner = i => { const a = -Math.PI/2 + 2*Math.PI*i/P.n
  return [P.cx + (P.r-34)*Math.cos(a), P.cy + (P.r-34)*Math.sin(a)] }
const arc = () => { if (P.from < 0 || !P.steps) return ''
  const a0 = -Math.PI/2 + 2*Math.PI*P.from/P.n
  const a1 = -Math.PI/2 + 2*Math.PI*(P.from+P.steps)/P.n, rr = P.r - 52
  const large = P.steps/P.n > 0.5 ? 1 : 0
  return `M ${P.cx+rr*Math.cos(a0)} ${P.cy+rr*Math.sin(a0)} A ${rr} ${rr} 0 ${large} 1 ${P.cx+rr*Math.cos(a1)} ${P.cy+rr*Math.sin(a1)}` }
</script>
<template>
  <g>
    <circle :cx="cx" :cy="cy" :r="r" stroke="#8D99AE" stroke-width="1.3" fill="none"/>
    <g v-for="i in n" :key="i">
      <circle :cx="pos(i-1)[0]" :cy="pos(i-1)[1]" r="4"
              :fill="(i-1)===mark ? '#1B1B1E' : '#8D99AE'"/>
      <text :x="inner(i-1)[0]" :y="inner(i-1)[1]+6" text-anchor="middle" class="m"
            :font-size="(i-1)===mark ? 20 : 16"
            :fill="(i-1)===mark ? '#1B1B1E' : '#4A5666'"
            :font-weight="(i-1)===mark ? 700 : 400">{{ i-1 }}</text>
    </g>
    <path v-if="steps" :d="arc()" stroke="#1B1B1E" stroke-width="2" fill="none" marker-end="url(#ah-a)"/>
    <text v-if="unit" :x="cx" :y="cy+6" text-anchor="middle" class="s">{{ unit }}</text>
  </g>
</template>
