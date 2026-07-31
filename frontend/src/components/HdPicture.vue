<script setup>
defineProps({
  src: { type: Object, required: true },
  alt: { type: String, default: '' },
  imgClass: { type: String, default: '' },
  loading: { type: String, default: 'lazy' },
  fetchpriority: { type: String, default: 'auto' },
})
</script>

<template>
  <picture>
    <source :srcset="src.webp" type="image/webp" />
    <img
      :src="src.webp || src.png"
      :alt="alt"
      :class="imgClass"
      :loading="loading"
      :fetchpriority="fetchpriority"
      decoding="async"
      @error="(e) => {
        if (e.target.dataset.fb) return
        e.target.dataset.fb = '1'
        e.target.src = src.png || src.fallback || e.target.src
      }"
    />
  </picture>
</template>
