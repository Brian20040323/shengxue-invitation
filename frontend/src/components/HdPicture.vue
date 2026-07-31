<script setup>
defineProps({
  src: { type: Object, required: true },
  alt: { type: String, default: '' },
  imgClass: { type: String, default: '' },
  loading: { type: String, default: 'lazy' },
})
</script>

<template>
  <picture>
    <source :srcset="src.webpSrcset || src.webp" type="image/webp" />
    <img
      :src="src.png"
      :srcset="src.pngSrcset"
      :alt="alt"
      :class="imgClass"
      :loading="loading"
      decoding="async"
      @error="(e) => { if (src.fallback) e.target.src = src.fallback }"
    />
  </picture>
</template>
