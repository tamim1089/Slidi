<!-- Tweet.vue — a real, checkable post rendered as a quote card.

     `url` is required and is printed. A card without a resolvable source is a
     fabricated record, and this component refuses to render one: if `url` is
     missing it draws the failure instead of the quote, so the mistake is
     visible on the slide rather than in the audience's memory. -->
<script setup>
const p = defineProps({
  name: String, handle: String, date: String, text: String,
  url: { type: String, required: false },
})
</script>

<template>
  <blockquote v-if="url" class="tw">
    <div class="tw-body"><slot>{{ text }}</slot></div>
    <div class="tw-meta">
      <span class="tw-name">{{ name }}</span>
      <span class="tw-handle">{{ handle }}</span>
      <span class="tw-date">{{ date }}</span>
    </div>
    <div class="tw-src">{{ url }}</div>
  </blockquote>
  <div v-else class="tw tw-bad">
    quote withheld: no source URL supplied
  </div>
</template>

<style scoped>
.tw { margin: 6px 0; padding: 8px 0 8px 14px;
      border-left: 2px solid #14161a; max-width: 62ch; }
.tw-body   { font-size: 17px; line-height: 1.38; }
.tw-meta   { margin-top: 5px; font-family: var(--sans); font-size: 12.5px; }
.tw-name   { font-weight: 600; }
.tw-handle { color: #5b6470; margin-left: 6px; }
.tw-date   { color: #5b6470; margin-left: 10px; }
.tw-src    { font-family: var(--sans); font-size: 9.5px; color: #5b6470;
             margin-top: 3px; word-break: break-all; }
.tw-bad    { border-left-color: #A81A1A; color: #A81A1A;
             font-family: var(--sans); font-size: 13px; }
</style>
