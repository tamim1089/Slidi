<!-- Aside.vue — the deliberately light beat.

     A technical deck can carry one or two of these and no more. The caption is
     the author's own commentary, never a fabricated quote, and the image must
     be one the deck is licensed to use: `credit` is printed and is required for
     the same reason Tweet.vue requires a URL. -->
<script setup>
defineProps({
  src: { type: String, required: true },
  caption: String,
  credit: { type: String, required: true },
  w: { default: 260 },
})
</script>

<template>
  <figure class="aside" :style="{ maxWidth: w + 'px' }">
    <img :src="src" alt=""/>
    <figcaption v-if="caption" class="aside-cap">{{ caption }}</figcaption>
    <div class="aside-credit">{{ credit }}</div>
  </figure>
</template>

<style scoped>
.aside { margin: 0; }
.aside img { width: 100%; height: auto; display: block;
             border: 1px solid #c8cdd4; }
.aside-cap    { font-family: var(--sans); font-size: 13px; line-height: 1.3;
                margin-top: 4px; color: #14161a; }
.aside-credit { font-family: var(--sans); font-size: 9px; color: #5b6470;
                margin-top: 2px; }
</style>
