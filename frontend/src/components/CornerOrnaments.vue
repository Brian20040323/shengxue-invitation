<script setup>
defineProps({
  dark: { type: Boolean, default: false },
})
</script>

<template>
  <div class="corners" :class="{ 'corners--dark': dark }" aria-hidden="true">
    <span class="corners__piece corners__tl" />
    <span class="corners__piece corners__tr" />
    <span class="corners__piece corners__bl" />
    <span class="corners__piece corners__br" />
  </div>
</template>
