<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useLive } from '../stores/live'
import { useSession } from '../stores/session'
import { formatKzt } from '../lib/format'
import LiveFrame from '../components/LiveFrame.vue'
import HealthStrip from '../components/HealthStrip.vue'
import YlLedger from '../components/YlLedger.vue'
import PkTape from '../components/PkTape.vue'
import StateBlock from '../components/StateBlock.vue'
import ReceiptSheet from '../components/ReceiptSheet.vue'
import Icon from '../components/Icon.vue'

const live = useLive()
const s = useSession()
const router = useRouter()
const { t } = useI18n()

function pref(key: string, fallback: string): string {
  try {
    return localStorage.getItem(key) ?? fallback
  } catch {
    return fallback
  }
}
const size = ref(Number(pref('console.wall.size', '4')))
const group = ref(pref('console.wall.group', ''))
const page = ref(0)
const rail = ref<'yl' | 'pk'>(s.showYellow ? 'yl' : 'pk')
const receipt = ref<number | null>(null)
watch([size, group], ([a, b]) => {
  page.value = 0
  try {
    localStorage.setItem('console.wall.size', String(a))
    localStorage.setItem('console.wall.group', b)
  } catch {
    /* storage blocked */
  }
})
watch(() => s.moduleView, () => {
  if (!s.showYellow) rail.value = 'pk'
  if (!s.showParking) rail.value = 'yl'
})

const visible = computed(() => {
  const g = live.groups.find((x) => x.name === group.value)
  return live.cameras.filter((c) => (!g || g.camera_ids.includes(c.id)) && (
    s.moduleView === 'both' || c.modules.includes(s.moduleView)))
})
const pages = computed(() => Math.max(1, Math.ceil(visible.value.length / size.value)))
const shown = computed(() => visible.value.slice(page.value * size.value, (page.value + 1) * size.value))
// Columns follow what is on screen, not only the chosen grid: one camera fills the width,
// two sit side by side, three become one large tile with two stacked beside it.
const cols = computed(() => {
  const n = shown.value.length
  const fit = n <= 1 ? 1 : n <= 4 ? 2 : n <= 9 ? 3 : 4
  return Math.min(Math.sqrt(size.value), fit)
})
const layout = computed(() => (cols.value === 2 && shown.value.length === 3 ? 'trio' : cols.value === 1 ? 'solo' : 'grid'))

function camSessions(id: number) {
  return live.openSessions.filter((x) => x.camera_id === id)
}
function camSummary(id: number): string[] {
  const out: string[] = []
  const timers = live.timers[id] ?? []
  const v = timers.filter((x) => x.state === 'violation').length
  if (s.showYellow && timers.length) out.push(t('wall.sum_timers', { n: timers.length }) + (v ? ` · ${t('wall.sum_viol', { n: v })}` : ''))
  const ss = camSessions(id)
  if (s.showParking && ss.length) out.push(`${t('wall.sum_parked', { n: ss.length })} · ${formatKzt(ss.reduce((a, x) => a + x.amount_kzt, 0))}`)
  return out
}
</script>

<template>
  <div class="wall">
    <div class="bar">
      <h1>{{ t('nav.wall') }}</h1>
      <span class="spacer" />
      <div v-if="pages > 1" class="pager">
        <button class="btn btn-s btn-icon" type="button" :disabled="page === 0" :aria-label="t('common.prev')" @click="page--"><Icon name="left" :size="14" /></button>
        <span class="num small muted">{{ page + 1 }} / {{ pages }}</span>
        <button class="btn btn-s btn-icon" type="button" :disabled="page >= pages - 1" :aria-label="t('common.next')" @click="page++"><Icon name="chevron" :size="14" /></button>
      </div>
      <label class="grp">
        <span class="sr-only">{{ t('wall.group') }}</span>
        <select v-model="group" class="select">
          <option value="">{{ t('wall.all_groups') }}</option>
          <option v-for="g in live.groups" :key="g.name" :value="g.name">{{ g.name }} ({{ g.camera_ids.length }})</option>
        </select>
      </label>
      <div class="seg sizes" role="group" :aria-label="t('wall.grid')">
        <button v-for="n in [1, 4, 9, 16]" :key="n" type="button" :aria-pressed="size === n" :title="t('wall.grid_n', { n })" @click="size = n">
          <span class="num">{{ n }}</span>
        </button>
      </div>
      <RouterLink v-if="s.isAdmin" to="/cameras/new" class="btn btn-icon" :aria-label="t('cameras.add')" :title="t('cameras.add')"><Icon name="plus" :size="16" /></RouterLink>
    </div>
    <HealthStrip v-if="live.cameras.length" :cameras="visible" class="health" />

    <div class="body">
      <section class="tiles-wrap" :aria-label="t('nav.wall')">
        <StateBlock
          :loading="live.loading && !live.loaded"
          :error="live.error"
          :empty="live.loaded && !live.cameras.length"
          shape="tiles"
          :rows="4"
          :empty-title="t('wall.no_cameras')"
          :empty-text="t('wall.no_cameras_text')"
          empty-icon="camera"
          @retry="live.loadCameras()"
        >
          <template #empty-action>
            <RouterLink to="/cameras/new" class="btn btn-primary">{{ t('cameras.add_first') }}</RouterLink>
          </template>
          <p v-if="!visible.length" class="muted">{{ t('wall.none_in_filter') }}</p>
          <div class="tiles" :class="`l-${layout}`" :style="{ '--cols': cols }">
            <article
              v-for="c in shown"
              :key="c.id"
              class="tile"
              tabindex="0"
              role="link"
              :aria-label="c.name"
              @click="router.push(`/cameras/${c.id}`)"
              @keydown.enter="router.push(`/cameras/${c.id}`)"
            >
              <LiveFrame
                :camera="c"
                :zones="live.zones[c.id] ?? []"
                :tracks="live.tracks[c.id] ?? []"
                :timers="live.timers[c.id] ?? []"
                :sessions="camSessions(c.id)"
                :show-yellow="s.showYellow"
                :show-parking="s.showParking"
                :compact="size > 1"
              >
                <footer class="caption">
                  <span class="cdot" :class="`d-${c.enabled ? c.health.state : 'disabled'}`" />
                  <span class="tname">{{ c.name }}</span>
                  <span v-for="line in camSummary(c.id)" :key="line" class="tsum num">{{ line }}</span>
                </footer>
              </LiveFrame>
            </article>
          </div>
        </StateBlock>
      </section>

      <aside class="rail" :aria-label="t('wall.ledger')">
        <div v-if="s.showYellow && s.showParking" class="tabs rail-tabs" role="tablist">
          <button type="button" role="tab" :aria-selected="rail === 'yl'" @click="rail = 'yl'">
            {{ t('module.yellow_line') }} <span class="num tcount">{{ live.pending.length }}</span>
          </button>
          <button type="button" role="tab" :aria-selected="rail === 'pk'" @click="rail = 'pk'">
            {{ t('module.parking') }} <span class="num tcount">{{ live.openSessions.length }}</span>
          </button>
        </div>
        <div class="rail-body">
          <YlLedger v-if="rail === 'yl' && s.showYellow" />
          <PkTape v-else @open="receipt = $event" />
        </div>
      </aside>
    </div>
    <ReceiptSheet v-if="receipt" :session-id="receipt" @close="receipt = null" />
  </div>
</template>

<style scoped>
.wall {
  padding: 24px 28px 40px;
}
.bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  margin-bottom: 14px;
}
.sizes button {
  min-width: 40px;
}
.grp .select {
  width: auto;
  min-height: 32px;
  max-width: 220px;
  font-size: 13px;
}
.pager {
  display: flex;
  align-items: center;
  gap: 6px;
}
.health {
  margin-bottom: 16px;
}
.body {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 340px;
  gap: 20px;
  align-items: start;
}
.tiles {
  display: grid;
  grid-template-columns: repeat(var(--cols), minmax(0, 1fr));
  gap: 14px;
}
.tiles.l-solo {
  max-width: calc((100vh - 190px) * 16 / 9);
}
.tiles.l-trio {
  grid-template-columns: 2fr 1fr;
}
.tiles.l-trio .tile:first-child {
  grid-row: span 2;
}
.tiles.l-trio .tile:first-child :deep(.frame) {
  height: 100%;
  aspect-ratio: auto;
  min-height: 100%;
}
.tile {
  cursor: pointer;
  border-radius: var(--r-m);
  box-shadow: var(--shadow-card);
  transition: transform 180ms var(--ease), box-shadow 180ms var(--ease);
}
.tile :deep(.frame) {
  border-radius: var(--r-m);
}
.tile:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 6px rgb(0 0 0 / 0.08), 0 10px 28px rgb(0 0 0 / 0.1);
}
.tile:focus-visible {
  outline: 3px solid var(--focus);
  outline-offset: 2px;
}
.caption {
  position: absolute;
  left: 8px;
  right: 8px;
  bottom: 8px;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 2px 10px;
  padding: 6px 12px;
  border-radius: var(--r-s);
  background: var(--material-dark);
  backdrop-filter: saturate(160%) blur(16px);
  -webkit-backdrop-filter: saturate(160%) blur(16px);
  color: var(--on-frame);
  font-size: 13px;
}
.cdot {
  width: 7px;
  height: 7px;
  border-radius: var(--r-pill);
  background: var(--frame-off);
  flex: none;
}
.d-online {
  background: var(--frame-ok);
}
.d-connecting {
  background: var(--frame-warn);
}
.d-offline {
  background: var(--frame-due);
}
.tname {
  font-weight: 600;
  margin-right: auto;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.tsum {
  color: rgb(255 255 255 / 0.72);
  font-size: 12px;
}
.rail {
  position: sticky;
  top: 72px;
  max-height: calc(100vh - 96px);
  display: flex;
  flex-direction: column;
  border-radius: var(--r-m);
  background: var(--surface);
  box-shadow: var(--shadow-card);
  overflow: hidden;
}
.rail-tabs {
  display: flex;
  margin: 12px 12px 0;
}
.rail-tabs button {
  flex: 1;
}
.tcount {
  color: var(--muted);
  font-weight: 500;
}
.rail-body {
  overflow-y: auto;
  padding: 16px;
}
@media (max-width: 1180px) {
  .body {
    grid-template-columns: minmax(0, 1fr) 300px;
  }
}
@media (max-width: 900px) {
  .body {
    grid-template-columns: minmax(0, 1fr);
  }
  .rail {
    position: static;
    max-height: none;
  }
  .tiles {
    grid-template-columns: repeat(min(var(--cols), 2), minmax(0, 1fr));
  }
}
@media (max-width: 560px) {
  .wall {
    padding: 16px 16px 32px;
  }
  .bar h1 {
    width: 100%;
    font-size: 26px;
  }
  .bar .spacer {
    display: none;
  }
  .tiles,
  .tiles.l-trio {
    grid-template-columns: minmax(0, 1fr);
  }
  .tiles.l-trio .tile:first-child {
    grid-row: auto;
  }
  .tiles.l-trio .tile:first-child :deep(.frame) {
    aspect-ratio: 16 / 9;
    height: auto;
  }
}
</style>
