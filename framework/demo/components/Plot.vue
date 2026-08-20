<!-- ERGO-32: axes are one desaturated weight, no highlighted intersections.
     CHART-04: features are labelled on the curve, never in a legend. -->
<script setup>
defineProps({
  x:{default:70}, y:{default:20}, w:{default:520}, h:{default:250},
  xlab:String, ylab:String, xticks:{type:Array,default:()=>[]}, yticks:{type:Array,default:()=>[]}
})
</script>
<template>
  <g>
    <line :x1="x" :y1="y" :x2="x" :y2="y+h" stroke="#8D99AE" stroke-width="1.3"/>
    <line :x1="x" :y1="y+h" :x2="x+w" :y2="y+h" stroke="#8D99AE" stroke-width="1.3"/>
    <text v-if="xlab" :x="x+w" :y="y+h+34" text-anchor="end" class="s">{{ xlab }}</text>
    <text v-if="ylab" :x="x-6" :y="y-6" text-anchor="end" class="s">{{ ylab }}</text>
    <g v-for="(t,i) in xticks" :key="'x'+i">
      <line :x1="x + t.at*w" :y1="y+h" :x2="x + t.at*w" :y2="y+h+5" stroke="#8D99AE" stroke-width="1.2"/>
      <text :x="x + t.at*w" :y="y+h+22" text-anchor="middle" class="s">{{ t.label }}</text>
    </g>
    <g v-for="(t,i) in yticks" :key="'y'+i">
      <line :x1="x-5" :y1="y+h - t.at*h" :x2="x" :y2="y+h - t.at*h" stroke="#8D99AE" stroke-width="1.2"/>
      <text :x="x-10" :y="y+h - t.at*h + 5" text-anchor="end" class="s">{{ t.label }}</text>
    </g>
    <slot />
  </g>
</template>
