<!-- Two magnitudes, and the ratio stated as a number.
     H2-88: never "much faster", always the measured multiple. -->
<script setup>
const P = defineProps({ x:{default:0}, y:{default:0}, w:{default:600},
  rows:{type:Array,default:()=>[]}, bh:{default:34}, gap:{default:34} })
const max = () => Math.max(...P.rows.map(r=>r.v))
const pitch = () => P.bh + P.gap
const bw = r => Math.max(3, r.v/max()*P.w)
</script>
<template>
  <g>
    <g v-for="(r,i) in rows" :key="i">
      <text :x="x" :y="y + i*pitch()" class="s">{{ r.label }}</text>
      <rect :x="x" :y="y + i*pitch() + 10" :width="bw(r)" :height="bh" rx="0"
            :fill="r.tone==='accent' ? '#1B1B1E' : '#1B1B1E'"/>
      <text :x="x + bw(r) + 14" :y="y + i*pitch() + 10 + bh/2 + 6"
            class="m b" font-size="18" :fill="r.tone==='accent' ? '#1B1B1E' : '#1B1B1E'">{{ r.t }}</text>
    </g>
  </g>
</template>
