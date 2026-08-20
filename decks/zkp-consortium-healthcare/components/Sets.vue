<!-- The pairing as three sets and one map. Not a padlock (IMG-06). -->
<script setup>
defineProps({ items:{type:Array,default:()=>[]}, y:{default:120}, r:{default:66} })
</script>
<template>
  <g>
    <g v-for="(s,i) in items" :key="i">
      <ellipse :cx="s.cx" :cy="y" :rx="r" :ry="r*0.78"
               :stroke="s.tone==='accent' ? '#1B1B1E' : '#1B1B1E'" stroke-width="1.6"
               :fill="s.tone==='accent' ? '#FFFFFF' : '#FFFFFF'"/>
      <text :x="s.cx" :y="y+7" text-anchor="middle" class="m b" font-size="22"
            :fill="s.tone==='accent' ? '#1B1B1E' : '#1B1B1E'">{{ s.name }}</text>
      <text v-if="s.sub" :x="s.cx" :y="y + r*0.78 + 26" text-anchor="middle" class="s">{{ s.sub }}</text>
    </g>
  </g>
</template>
