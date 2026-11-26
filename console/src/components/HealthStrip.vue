<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import type { Camera } from '../api/types'
import { formatTime } from '../lib/format'

defineProps<{ cameras: Camera[] }>()
const { t } = useI18n()

function tone(c: Camera): string {
  if (!c.enabled) return 'off'
  return { online: 'ok', connecting: 'warn', offline: 'due', disabled: 'off' }[c.health.state]
}
function fresh(c: Camera): string {
  if (!c.health.last_frame_ts) return '—'
  const age = Date.now() / 1000 - c.health.last_frame_ts
  return age < 5 ? t('health.now') : formatTime(c.health.last_frame_ts, true)
}
</script>

<template>
  <ul class="strip" :aria-label="t('health.strip')">
    <li v-for="c in cameras" :key="c.id">
      <RouterLink :to="`/cameras/${c.id}`" class="cell" :class="`h-${tone(c)}`" :title="c.health.error ?? c.name">
        <span class="sq" />
        <span class="name">{{ c.name }}</span>
        <span v-if="c.enabled && c.health.state === 'online'" class="num m">{{ c.health.fps.toFixed(1) }} {{ t('health.fps') }} · {{ c.health.latency_ms }} {{ t('health.ms') }} · {{ fresh(c) }}</span>
        <span v-else class="m">{{ t(`health.${c.enabled ? c.health.state : 'disabled'}`) }}</span>
      </RouterLink>
    </li>
  </ul>
</template>

<style scoped>
.strip {
  display: flex;
  gap: 6px;
  margin: 0;
  padding: 0;
  list-style: none;
  overflow-x: auto;
  scrollbar-width: none;
}
.cell {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 5px 12px 5px 10px;
  border-radius: var(--r-pill);
  background: var(--surface);
  box-shadow: var(--shadow-card);
  font-size: var(--fs-s);
  text-decoration: none;
  white-space: nowrap;
  transition: background-color 150ms var(--ease);
}
.cell:hover {
  background: var(--surface-2);
  text-decoration: none;
}
.sq {
  width: 7px;
  height: 7px;
  border-radius: var(--r-pill);
  background: currentColor;
}
.name {
  font-weight: 500;
  color: var(--ink);
  max-width: 190px;
  overflow: hidden;
  text-overflow: ellipsis;
}
.m {
  color: var(--muted);
}
.h-ok {
  color: var(--ok-dot);
}
.h-warn {
  color: var(--warn-dot);
}
.h-due {
  color: var(--due-dot);
}
.h-off {
  color: var(--offline);
}
.h-warn .m {
  color: var(--warn);
}
.h-due .m {
  color: var(--due);
}
</style>
