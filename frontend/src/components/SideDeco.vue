<script setup>
defineProps({
  left: { type: String, default: '' },
  right: { type: String, default: '' },
  dark: { type: Boolean, default: false },
})
</script>

<template>
  <div class="side-deco" :class="{ 'side-deco--dark': dark }" aria-hidden="true">
    <p v-if="left" class="side-deco__left">{{ left }}</p>
    <p v-if="right" class="side-deco__right">{{ right }}</p>
  </div>
</template>
