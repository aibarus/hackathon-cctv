<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { plateParts, NA } from '../lib/plate'

// A Kazakhstan plate as a small object: white field, thin dark rim, the blue flag strip with "KZ",
// then the number and the two-digit region. An unread plate ("NA") is a calm grey chip; `review`
// adds an orange dot when someone has to type it from the photo. `short` keeps it to "NA" on video.
const props = withDefaults(defineProps<{ plate: string; size?: 's' | 'm' | 'l'; review?: boolean; short?: boolean }>(), { size: 'm' })
const { t } = useI18n()
const parts = computed(() => plateParts(props.plate))
const isNa = computed(() => !props.plate || props.plate === NA)
</script>

<template>
  <span
    v-if="isNa"
    class="na"
    :class="[`na-${props.size}`, { review: props.review }]"
    :title="props.review ? t('plate.na_review') : t('plate.na_hint')"
  >
    <span v-if="props.review" class="na-dot" />{{ props.short ? t('plate.na') : t('plate.na_hint') }}
  </span>
  <span v-else class="plate" :class="`plate-${props.size}`" :title="props.plate">
    <svg class="flag" viewBox="0 0 10 22" preserveAspectRatio="none" aria-hidden="true">
      <rect width="10" height="22" fill="#00a3c4" />
      <circle cx="5" cy="7" r="2.2" fill="#f7d117" />
      <text x="5" y="18.6" text-anchor="middle" font-size="5.2" font-weight="700" fill="#ffffff" font-family="Inter, system-ui, sans-serif">KZ</text>
    </svg>
    <span class="main">{{ parts.main }}</span>
    <span v-if="parts.region" class="region">{{ parts.region }}</span>
  </span>
</template>

<style scoped>
.plate {
  --plate-ink: #1d1d1f;
  display: inline-flex;
  align-items: stretch;
  height: 22px;
  border: 1px solid var(--plate-ink);
  border-radius: 4px; /* the physical plate's corner, not a UI radius */
  background: #ffffff;
  color: var(--plate-ink);
  font-family: var(--font-plate);
  font-stretch: condensed;
  font-weight: 600;
  font-size: 12.5px;
  line-height: 20px;
  letter-spacing: 0.02em;
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
  vertical-align: middle;
  overflow: hidden;
  box-shadow: 0 1px 1px rgb(0 0 0 / 0.06);
}
.flag {
  width: 10px;
  height: 100%;
  flex: none;
  display: block;
}
.main {
  padding: 0 5px 0 5px;
}
.region {
  padding: 0 5px;
  border-left: 1px solid var(--plate-ink);
}
.plate-s {
  height: 19px;
  font-size: 11px;
  line-height: 17px;
}
.plate-s .flag {
  width: 9px;
}
.plate-s .main,
.plate-s .region {
  padding: 0 4px;
}
.plate-l {
  height: 36px;
  font-size: 20px;
  line-height: 34px;
  border-width: 1.5px;
}
.plate-l .flag {
  width: 15px;
}
.plate-l .main {
  padding: 0 9px 0 8px;
}
.plate-l .region {
  padding: 0 8px;
  border-left-width: 1.5px;
}

.na {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 22px;
  padding: 0 9px;
  border-radius: var(--r-pill);
  background: var(--fill);
  color: var(--muted);
  font-size: var(--fs-s);
  font-weight: 500;
  white-space: nowrap;
  vertical-align: middle;
}
.na-s {
  height: 19px;
  padding: 0 7px;
  font-size: var(--fs-xs);
}
.na-l {
  height: 36px;
  padding: 0 14px;
  font-size: 15px;
}
.na-dot {
  width: 6px;
  height: 6px;
  border-radius: var(--r-pill);
  background: var(--warn-dot);
  flex: none;
}
</style>
