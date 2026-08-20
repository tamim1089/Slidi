<!-- SPACE-09: arrowheads terminate on the border they point at. -->
<script setup>
defineProps({ x1:Number, y1:Number, x2:Number, y2:Number,
  tone:{default:'ink'}, label:String, dash:Boolean, lx:Number, ly:Number, above:{default:true} })
const c = { ink:'#1B1B1E', accent:'#1B1B1E', mute:'#8D99AE', verify:'#1B1B1E', white:'#FFFFFF' }
const m = { ink:'url(#ah)', accent:'url(#ah-a)', mute:'url(#ah-m)', verify:'url(#ah-v)', white:'url(#ah-w)' }
</script>
<template>
  <g>
    <line :x1="x1" :y1="y1" :x2="x2" :y2="y2" :stroke="c[tone]" stroke-width="1.6"
          :stroke-dasharray="dash ? '5 4' : undefined" :marker-end="m[tone]"/>
    <text v-if="label" :x="lx ?? (x1+x2)/2" :y="ly ?? ((y1+y2)/2 + (above ? -9 : 20))"
          text-anchor="middle" :class="tone==='accent' ? 'a s' : 's'">{{ label }}</text>
  </g>
</template>
