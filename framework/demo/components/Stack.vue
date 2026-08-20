<!-- HIER-10 / SEC-07: memory stacks vertically to preserve the hardware
     analogy. Also used for frames, layers and tiers. -->
<script setup>
defineProps({ x:{default:0}, y:{default:0}, w:{default:260}, ch:{default:48},
  cells:{type:Array,default:()=>[]}, addr:String })
const face = { ink:{f:'#FFFFFF',s:'#1B1B1E',t:'#1B1B1E'},
               mute:{f:'#FFFFFF',s:'#8D99AE',t:'#4A5666'},
               accent:{f:'#FFFFFF',s:'#1B1B1E',t:'#1B1B1E'},
               verify:{f:'#FFFFFF',s:'#1B1B1E',t:'#1B1B1E'},
               deep:{f:'#1B1B1E',s:'#1B1B1E',t:'#FFFFFF'} }
</script>
<template>
  <g>
    <g v-for="(c,i) in cells" :key="i">
      <rect :x="x" :y="y + i*ch" :width="w" :height="ch-4" rx="0"
            :fill="face[c.tone||'ink'].f" :stroke="face[c.tone||'ink'].s" stroke-width="1.5"/>
      <text :x="x+14" :y="y + i*ch + (ch-4)/2 + 6" :class="c.mono!==false ? 'm' : ''"
            font-size="16" :fill="face[c.tone||'ink'].t">{{ c.label }}</text>
      <text v-if="c.right" :x="x+w-14" :y="y + i*ch + (ch-4)/2 + 6" text-anchor="end"
            class="s" :fill="c.tone==='accent' ? '#1B1B1E' : '#4A5666'">{{ c.right }}</text>
      <text v-if="c.addr" :x="x-12" :y="y + i*ch + (ch-4)/2 + 5" text-anchor="end"
            class="m s">{{ c.addr }}</text>
    </g>
  </g>
</template>
