<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import Icon from './Icon.vue'

// A side sheet on the native <dialog>: Esc, focus trapping and the backdrop come with it.
defineProps<{ title: string }>()
const emit = defineEmits<{ close: [] }>()
const dlg = ref<HTMLDialogElement | null>(null)
const { t } = useI18n()
onMounted(() => dlg.value?.showModal())
function onClick(e: MouseEvent): void {
  if (e.target === dlg.value) emit('close')
}
</script>

<template>
  <dialog ref="dlg" class="sheet" @close="emit('close')" @click="onClick">
    <div class="inner">
      <header class="sheet-head">
        <h2>{{ title }}</h2>
        <button class="btn btn-quiet btn-icon" type="button" :aria-label="t('common.close')" @click="emit('close')">
          <Icon name="x" />
        </button>
      </header>
      <div class="body">
        <slot />
      </div>
      <footer v-if="$slots.foot" class="foot">
        <slot name="foot" />
      </footer>
    </div>
  </dialog>
</template>

<style scoped>
.sheet {
  margin: 0 0 0 auto;
  height: calc(100vh - 16px);
  max-height: calc(100vh - 16px);
  width: min(460px, calc(100vw - 16px));
  margin-top: 8px;
  margin-right: 8px;
  padding: 0;
  border: 0;
  border-radius: var(--r-l);
  background: var(--surface);
  color: var(--ink);
  box-shadow: var(--shadow-pop);
  overflow: hidden;
}
.sheet::backdrop {
  background: rgb(0 0 0 / 0.2);
}
.sheet[open] {
  animation: sheet-in 220ms var(--ease);
}
@keyframes sheet-in {
  from {
    transform: translateX(32px);
    opacity: 0;
  }
}
.inner {
  display: flex;
  flex-direction: column;
  height: 100%;
}
.sheet-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 18px 16px 10px 22px;
}
.sheet-head h2 {
  font-size: 20px;
}
.body {
  flex: 1;
  overflow-y: auto;
  padding: 8px 22px 22px;
}
.foot {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 14px 22px 18px;
  border-top: 1px solid var(--line);
}
@media (max-width: 600px) {
  .sheet {
    margin: auto 0 0;
    width: 100vw;
    max-width: 100vw;
    height: 92vh;
    max-height: 92vh;
    border-radius: var(--r-l) var(--r-l) 0 0;
  }
  .sheet[open] {
    animation-name: sheet-up;
  }
}
</style>
