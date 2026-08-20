<!-- The attribute vector. Disclosed cells read at full ink, hidden cells are
     muted, and the one under discussion is accent. This binding holds for the
     whole deck (ERGO-25). -->
<script setup>
defineProps({
  x:{default:0}, y:{default:0}, cw:{default:104}, ch:{default:52},
  attrs:{type:Array, default:()=>[]},      // [{name, state}] state: hide|show|accent
  caption:String
})
const face = { hide:{f:'#FFFFFF',s:'#8D99AE',t:'#4A5666'},
               show:{f:'#FFFFFF',s:'#1B1B1E',t:'#1B1B1E'},
               accent:{f:'#FFFFFF',s:'#1B1B1E',t:'#1B1B1E'},
               verify:{f:'#FFFFFF',s:'#1B1B1E',t:'#1B1B1E'} }
</script>
<template>
  <g>
    <g v-for="(a,i) in attrs" :key="i">
      <rect :x="x + i*cw" :y="y" :width="cw-6" :height="ch" rx="0"
            :fill="face[a.state||'show'].f" :stroke="face[a.state||'show'].s" stroke-width="1.5"/>
      <text :x="x + i*cw + (cw-6)/2" :y="y + ch/2 + 5" text-anchor="middle"
            class="m" :font-size="a.name.length > 8 ? 12 : 14"
            :fill="face[a.state||'show'].t">{{ a.name }}</text>
      <text :x="x + i*cw + (cw-6)/2" :y="y - 10" text-anchor="middle" class="s"
            :fill="a.state==='hide' ? '#8D99AE' : '#4A5666'">m{{ i+1 }}</text>
    </g>
    <text v-if="caption" :x="x" :y="y + ch + 26" class="s">{{ caption }}</text>
  </g>
</template>
