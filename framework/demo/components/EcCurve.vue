<!-- y^2 = x^3 + ax + b, drawn as the real locus.

     The points are SOLVED, not placed. Pass the x-coordinate of P (and of Q, or
     ask for doubling) and the component runs the actual group law to find the
     third point. A figure whose job is to prove the chord rule cannot have
     points that merely sit near the curve.

     GRID-66: aspect ratio is preserved. A stretched curve lies about the group. -->
<script setup>
const P = defineProps({
  x:{default:40}, y:{default:16}, w:{default:360}, h:{default:290},
  a:{default:-2}, b:{default:3},
  px:{default:null},            // x-coordinate of P (upper branch)
  qx:{default:null},            // x-coordinate of Q; omit and set double for 2P
  double:{default:false},
  showSum:{default:true},
  labels:{type:Object, default:()=>({p:'P', q:'Q', r:'P+Q'})}
})
const X0=-2.4, X1=3.1, Y0=-4.6, Y1=4.6
const sx = v => P.x + (v - X0)/(X1-X0)*P.w
const sy = v => P.y + P.h - (v - Y0)/(Y1-Y0)*P.h
const f  = x => x*x*x + P.a*x + P.b
const up = x => Math.sqrt(Math.max(0, f(x)))

// the locus, split wherever f(x) < 0 so no false segment bridges the gap
function segments(sign){
  const segs=[]; let cur=[]
  for(let i=0;i<=600;i++){
    const xv = X0 + i*(X1-X0)/600
    if(f(xv) < 0){ if(cur.length>1) segs.push(cur); cur=[]; continue }
    const yv = sign*Math.sqrt(f(xv))
    if(yv<Y0||yv>Y1){ if(cur.length>1) segs.push(cur); cur=[]; continue }
    cur.push(`${sx(xv).toFixed(1)},${sy(yv).toFixed(1)}`)
  }
  if(cur.length>1) segs.push(cur)
  return segs.map(s=>s.join(' '))
}

// the real elliptic-curve group law
const geom = () => {
  if(P.px === null) return null
  const x1 = P.px, y1 = up(x1)
  let x2, y2, lam
  if(P.double){ x2 = x1; y2 = y1; lam = (3*x1*x1 + P.a) / (2*y1) }
  else { x2 = P.qx; y2 = up(x2); lam = (y2 - y1) / (x2 - x1) }
  const x3 = lam*lam - x1 - x2
  const y3 = lam*(x1 - x3) - y1          // third intersection
  return { x1, y1, x2, y2, x3, y3, lam } // sum is (x3, -y3)
}
const g = geom()
// the chord, extended just far enough to visibly cross all three points
const chord = () => {
  if(!g) return null
  const xs = [g.x1, g.x2, g.x3], lo = Math.min(...xs) - 0.45, hi = Math.max(...xs) + 0.45
  const at = x => g.y1 + g.lam*(x - g.x1)
  return { x1: sx(lo), y1: sy(at(lo)), x2: sx(hi), y2: sy(at(hi)) }
}
const c = chord()
</script>

<template>
  <g>
    <line :x1="x" :y1="sy(0)" :x2="x+w" :y2="sy(0)" stroke="#8D99AE" stroke-width="1"/>
    <line :x1="sx(0)" :y1="y" :x2="sx(0)" :y2="y+h" stroke="#8D99AE" stroke-width="1"/>

    <polyline v-for="(s,i) in segments(1)"  :key="'u'+i" :points="s" stroke="#1B1B1E" stroke-width="2" fill="none"/>
    <polyline v-for="(s,i) in segments(-1)" :key="'d'+i" :points="s" stroke="#1B1B1E" stroke-width="2" fill="none"/>

    <template v-if="g">
      <!-- chord (or tangent, when doubling) -->
      <line :x1="c.x1" :y1="c.y1" :x2="c.x2" :y2="c.y2"
            stroke="#1B1B1E" stroke-width="1.5" stroke-dasharray="5 4"/>
      <!-- reflection: third intersection (x3, -y3) down to the sum (x3, y3) -->
      <line :x1="sx(g.x3)" :y1="sy(-g.y3)" :x2="sx(g.x3)" :y2="sy(g.y3)"
            stroke="#1B1B1E" stroke-width="1.2" stroke-dasharray="2 4"/>

      <circle :cx="sx(g.x1)" :cy="sy(g.y1)" r="5.5" fill="#1B1B1E"/>
      <text :x="sx(g.x1)-10" :y="sy(g.y1)-11" text-anchor="end" class="m b" font-size="16">{{ labels.p }}</text>

      <template v-if="!double">
        <circle :cx="sx(g.x2)" :cy="sy(g.y2)" r="5.5" fill="#1B1B1E"/>
        <text :x="sx(g.x2)+10" :y="sy(g.y2)-11" class="m b" font-size="16">{{ labels.q }}</text>
      </template>

      <circle :cx="sx(g.x3)" :cy="sy(-g.y3)" r="4.5" fill="#8D99AE"/>
      <text :x="sx(g.x3)+11" :y="sy(-g.y3)-8" class="s">third intersection</text>
      <template v-if="showSum">
        <circle :cx="sx(g.x3)" :cy="sy(g.y3)" r="6" fill="#1B1B1E"/>
        <text :x="sx(g.x3)+11" :y="sy(g.y3)+6" class="m b" font-size="16" fill="#1B1B1E">{{ labels.r }}</text>
      </template>
    </template>
  </g>
</template>
