<script setup lang="ts">
import { useToast } from '../stores/toast'

const toast = useToast()
</script>

<template>
  <div class="toasts" aria-live="polite">
    <div v-for="x in toast.items" :key="x.id" class="toast material" :class="`t-${x.tone}`">{{ x.text }}</div>
  </div>
</template>

<style scoped>
.toasts {
  position: fixed;
  left: 50%;
  bottom: 24px;
  transform: translateX(-50%);
  z-index: 50;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  max-width: min(420px, calc(100vw - 32px));
}
.toast {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  border-radius: var(--r-pill);
  box-shadow: var(--shadow-pop);
  font-size: var(--fs-m);
  font-weight: 500;
  animation: rise 200ms var(--ease);
}
.toast::before {
  content: '';
  width: 7px;
  height: 7px;
  border-radius: var(--r-pill);
  background: var(--offline);
  flex: none;
}
.t-ok::before {
  background: var(--ok-dot);
}
.t-due::before {
  background: var(--due-dot);
}
@keyframes rise {
  from {
    opacity: 0;
    transform: translateY(10px) scale(0.98);
  }
}
</style>
