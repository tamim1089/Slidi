<!-- Shamir. The whole lesson is that k points leave the intercept free and
     k+1 pin it. Draw the candidate curves; do not describe them. -->
<script setup>
const P = defineProps({ x:{default:70}, y:{default:16}, w:{default:400}, h:{default:250},
  pts:{type:Array,default:()=>[]},        // [{x,y}] in data units 0..10 / 0..10
  curves:{type:Array,default:()=>[]},     // [[c0,c1,c2]] polynomial coefficients
  solid:{default:-1}, showIntercept:{default:true} })
const sx = v => P.x + v/10*P.w
const sy = v => P.y + P.h - v/10*P.h
const path = c => { const o=[]
  for(let i=0;i<=200;i++){ const xv=i/20
    let yv=0; c.forEach((k,j)=> yv += k*Math.pow(xv,j))
    if(yv<-1||yv>11) { o.push(null); continue }
    o.push(`${sx(xv).toFixed(1)},${sy(yv).toFixed(1)}`) }
  return o.filter(Boolean).join(' ') }
</script>
<template>
  <g>
    <line :x1="x" :y1="y" :x2="x" :y2="y+h" stroke="#8D99AE" stroke-width="1.3"/>
    <line :x1="x" :y1="y+h" :x2="x+w" :y2="y+h" stroke="#8D99AE" stroke-width="1.3"/>
    <polyline v-for="(c,i) in curves" :key="i" :points="path(c)" fill="none"
      :stroke="i===solid ? '#1B1B1E' : '#8D99AE'" :stroke-width="i===solid ? 2.4 : 1.2"
      :stroke-dasharray="i===solid ? undefined : '4 5'"/>
    <g v-for="(p,i) in pts" :key="'p'+i">
      <circle :cx="sx(p.x)" :cy="sy(p.y)" r="6" fill="#1B1B1E"/>
      <text v-if="p.label" :x="sx(p.x)" :y="sy(p.y)-14" text-anchor="middle" class="m" font-size="14">{{ p.label }}</text>
    </g>
    <g v-if="showIntercept">
      <circle :cx="sx(0)" :cy="sy(curves[solid]?.[0] ?? 0)" r="7"
              :fill="solid>=0 ? '#1B1B1E' : 'none'" :stroke="solid>=0 ? 'none' : '#1B1B1E'"
              stroke-width="2" stroke-dasharray="3 3"/>
      <text :x="sx(0)-14" :y="sy(curves[solid]?.[0] ?? 0)+6" text-anchor="end" class="a m" font-size="16">sk_H</text>
    </g>
    <text :x="x+w" :y="y+h+26" text-anchor="end" class="s">share index</text>
  </g>
</template>
