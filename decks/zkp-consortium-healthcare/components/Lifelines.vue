<!-- SEC-05: numbered handshake steps. Every step carries a number because you
     will refer to it by number rather than by pointing. A message from an actor
     to itself is a local computation and draws as a loop, not as a zero-length
     arrow. -->
<script setup>
const P = defineProps({
  actors:{type:Array, default:()=>[]},        // [{name}]
  steps:{type:Array, default:()=>[]},         // [{from,to,label,tone,dash,n}]
  x:{default:130}, y:{default:26}, gap:{default:300}, rowH:{default:54}, len:{default:0}
})
const c = { ink:'#1B1B1E', accent:'#1B1B1E', mute:'#8D99AE', verify:'#1B1B1E' }
const m = { ink:'url(#ah)', accent:'url(#ah-a)', mute:'url(#ah-m)', verify:'url(#ah-v)' }
const lx = i => P.x + i * P.gap
const ry = i => P.y + 46 + i * P.rowH
// self-message: a rectangular loop off the right of the lifeline
const loop = i => {
  const s = P.steps[i], X = lx(s.from), Y = ry(i)
  return `M ${X + 4} ${Y - 12} H ${X + 74} V ${Y + 12} H ${X + 8}`
}
</script>

<template>
  <g>
    <g v-for="(a,i) in actors" :key="'a'+i">
      <text :x="lx(i)" :y="y" text-anchor="middle" class="b" font-size="17">{{ a.name }}</text>
      <line :x1="lx(i)" :y1="y + 14" :x2="lx(i)"
            :y2="y + 30 + (len || steps.length) * rowH" stroke="#8D99AE" stroke-width="1.2"/>
    </g>

    <g v-for="(s,i) in steps" :key="'s'+i">
      <!-- actor to actor -->
      <template v-if="s.from !== s.to">
        <line :x1="lx(s.from) + (s.to > s.from ? 4 : -4)" :y1="ry(i)"
              :x2="lx(s.to)   + (s.to > s.from ? -4 : 4)" :y2="ry(i)"
              :stroke="c[s.tone||'ink']" stroke-width="1.6"
              :stroke-dasharray="s.dash ? '5 4' : undefined" :marker-end="m[s.tone||'ink']"/>
        <text :x="(lx(s.from) + lx(s.to)) / 2" :y="ry(i) - 10" text-anchor="middle"
              :class="s.tone === 'accent' ? 'a s' : 's'">{{ s.label }}</text>
      </template>

      <!-- local computation -->
      <template v-else>
        <path :d="loop(i)" :stroke="c[s.tone||'ink']" stroke-width="1.6" fill="none"
              :stroke-dasharray="s.dash ? '5 4' : undefined" :marker-end="m[s.tone||'ink']"/>
        <text :x="lx(s.from) + 88" :y="ry(i) + 5"
              :class="s.tone === 'accent' ? 'a s' : 's'">{{ s.label }}</text>
      </template>

      <!-- step badge, always outside the message, never on top of a label -->
      <circle :cx="lx(s.from) + (s.from === s.to ? -22 : (s.to > s.from ? -22 : 22))"
              :cy="ry(i)" r="11" :fill="s.tone === 'accent' ? '#1B1B1E' : '#1B1B1E'"/>
      <text :x="lx(s.from) + (s.from === s.to ? -22 : (s.to > s.from ? -22 : 22))"
            :y="ry(i) + 5" text-anchor="middle" class="m w" font-size="13">{{ s.n ?? i+1 }}</text>
    </g>
  </g>
</template>
