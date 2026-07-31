<script setup>
import { themes, DEFAULT_THEME } from '../themes.js'

defineProps({
  modelValue: { type: String, default: DEFAULT_THEME },
})

const emit = defineEmits(['update:modelValue'])

function pick(id) {
  emit('update:modelValue', id)
}
</script>

<template>
  <div class="theme-picker" role="group" aria-label="切换视觉方案">
    <button
      v-for="t in themes"
      :key="t.id"
      type="button"
      class="theme-picker__btn"
      :class="{ active: modelValue === t.id }"
      :title="t.tagline"
      @click="pick(t.id)"
    >
      {{ t.label }}
    </button>
  </div>
</template>
