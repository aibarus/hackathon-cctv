<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { api } from './api'
import { useSession, type ModuleView } from './stores/session'
import { useLive } from './stores/live'
import { formatDate, formatTime } from './lib/format'
import Icon from './components/Icon.vue'
import LangPicker from './components/LangPicker.vue'
import ToastHost from './components/ToastHost.vue'

const s = useSession()
const live = useLive()
const route = useRoute()
const router = useRouter()
const { t } = useI18n()
const navOpen = ref(false)
const clock = ref(Date.now() / 1000)
const tick = window.setInterval(() => (clock.value = Date.now() / 1000), 1000)
onBeforeUnmount(() => window.clearInterval(tick))

const bare = computed(() => !!route.meta.bare)
watch(() => s.loggedIn, (v) => (v ? void live.start() : live.stop()), { immediate: true })
watch(() => route.fullPath, () => (navOpen.value = false))

const modules: { key: ModuleView; label: string }[] = [
  { key: 'yellow_line', label: 'module.yellow_line' },
  { key: 'parking', label: 'module.parking' },
  { key: 'both', label: 'module.both' },
]

interface NavItem { to: string; label: string; icon: string; count?: number; exact?: boolean }
const nav = computed<{ title: string; items: NavItem[] }[]>(() => {
  const groups: { title: string; items: NavItem[] }[] = [
    { title: 'nav.g_live', items: [
      { to: '/', label: 'nav.wall', icon: 'wall', exact: true },
      { to: '/cameras', label: 'nav.cameras', icon: 'cameras' },
    ] },
  ]
  if (s.showYellow) groups.push({ title: 'module.yellow_line', items: [
    { to: '/yellow-line', label: 'nav.violations', icon: 'yellow', count: live.pending.length },
  ] })
  if (s.showParking) groups.push({ title: 'module.parking', items: [
    { to: '/parking', label: 'nav.lot', icon: 'parking', exact: true },
    { to: '/parking/sessions', label: 'nav.sessions', icon: 'receipt' },
    { to: '/parking/tariff', label: 'nav.tariff', icon: 'edit' },
    { to: '/parking/revenue', label: 'nav.revenue', icon: 'signal' },
  ] })
  groups.push({ title: 'nav.g_records', items: [
    { to: '/history', label: 'nav.history', icon: 'history' },
    { to: '/plates', label: 'nav.plates', icon: 'plates' },
  ] })
  const sys: NavItem[] = [
    { to: '/testing', label: 'nav.testing', icon: 'testing' },
    { to: '/alerts', label: 'nav.alerts', icon: 'alerts' },
  ]
  if (s.isAdmin) sys.push({ to: '/users', label: 'nav.users', icon: 'users' })
  sys.push({ to: '/settings', label: 'nav.settings', icon: 'settings' }, { to: '/system', label: 'nav.system', icon: 'system' })
  groups.push({ title: 'nav.g_system', items: sys })
  return groups
})

function logout(): void {
  s.logout()
  void router.replace({ name: 'login' })
}
</script>

<template>
  <template v-if="bare">
    <RouterView />
  </template>
  <div v-else class="shell" :class="{ 'nav-open': navOpen }">
    <nav class="nav" :aria-label="t('shell.nav')">
      <div class="brand">
        <Icon name="camera" :size="20" class="brand-mark" />
        <span class="brand-name">{{ t('login.place') }}</span>
      </div>
      <div class="nav-scroll">
        <div v-for="(g, gi) in nav" :key="g.title" class="nav-group">
          <p v-if="gi > 0" class="nav-title">{{ t(g.title) }}</p>
          <RouterLink
            v-for="it in g.items"
            :key="it.to"
            :to="it.to"
            class="nav-item"
            :class="{ exact: it.exact }"
            :exact-active-class="it.exact ? 'is-active' : ''"
            :active-class="it.exact ? '' : 'is-active'"
          >
            <Icon :name="it.icon" :size="17" />
            <span class="nav-label">{{ t(it.label) }}</span>
            <span v-if="it.count" class="count num">{{ it.count }}</span>
          </RouterLink>
        </div>
      </div>
      <div class="nav-user">
        <span class="avatar" aria-hidden="true">{{ (s.user?.username ?? '?').slice(0, 1).toUpperCase() }}</span>
        <div class="who">
          <p class="uname">{{ s.user?.username }}</p>
          <p class="role">{{ t(`enum.role.${s.user?.role ?? 'viewer'}`) }}</p>
        </div>
        <button class="btn btn-quiet btn-icon" type="button" :aria-label="t('shell.logout')" :title="t('shell.logout')" @click="logout">
          <Icon name="logout" />
        </button>
      </div>
    </nav>
    <div class="scrim" @click="navOpen = false" />

    <header class="top material">
      <button class="btn btn-quiet btn-icon only-narrow" type="button" :aria-label="t('shell.menu')" :aria-expanded="navOpen" @click="navOpen = !navOpen">
        <Icon name="menu" />
      </button>
      <div class="seg modsw" role="group" :aria-label="t('shell.modules')">
        <button v-for="m in modules" :key="m.key" type="button" :aria-pressed="s.moduleView === m.key" @click="s.moduleView = m.key">
          {{ t(m.label) }}
        </button>
      </div>
      <span v-if="api.mocked" class="chip plain mockchip" :title="t('shell.mock_hint')">{{ t('shell.mock') }}</span>
      <span class="spacer" />
      <span class="status wide-only" :class="live.socketStatus === 'open' ? 'is-live' : 'is-off'" :title="t('shell.tz')">
        <span class="dot" />
        <span class="num">{{ formatDate(clock) }}</span>
        <b class="num">{{ formatTime(clock, true) }}</b>
        <span v-if="live.socketStatus !== 'open'" class="reconn">{{ t('shell.reconnecting') }}</span>
      </span>
      <LangPicker />
      <button class="btn btn-quiet btn-icon" type="button" :aria-label="t('shell.theme')" :title="t('shell.theme')" @click="s.theme = s.theme === 'dark' ? 'light' : 'dark'">
        <Icon :name="s.theme === 'dark' ? 'sun' : 'moon'" />
      </button>
    </header>

    <main class="main">
      <RouterView />
    </main>
  </div>
  <ToastHost />
</template>

<style scoped>
.shell {
  display: grid;
  grid-template-columns: 240px minmax(0, 1fr);
  grid-template-rows: auto minmax(0, 1fr);
  min-height: 100vh;
}
.nav {
  grid-row: 1 / -1;
  grid-column: 1;
  position: sticky;
  top: 0;
  height: 100vh;
  display: flex;
  flex-direction: column;
  padding: 14px 10px 10px;
  background: var(--material-side);
  border-right: 1px solid var(--line);
  backdrop-filter: saturate(180%) blur(20px);
  -webkit-backdrop-filter: saturate(180%) blur(20px);
}
.brand {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 4px 10px 16px;
}
.brand-mark {
  color: var(--accent);
}
.brand-name {
  font-size: 13px;
  font-weight: 600;
  line-height: 1.2;
  color: var(--ink);
}
.nav-scroll {
  flex: 1;
  overflow-y: auto;
  scrollbar-width: none;
}
.nav-group + .nav-group {
  margin-top: 16px;
}
.nav-title {
  padding: 0 10px 4px;
  font-size: var(--fs-xs);
  font-weight: 600;
  color: var(--faint);
}
.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 32px;
  padding: 0 10px;
  border-radius: var(--r-s);
  color: var(--ink);
  font-size: 13.5px;
  font-weight: 400;
  text-decoration: none;
  transition: background-color 150ms var(--ease);
}
.nav-item .icon {
  color: var(--accent);
}
.nav-item:hover {
  background: var(--fill-2);
  text-decoration: none;
}
.nav-item.is-active {
  background: var(--fill);
  font-weight: 500;
}
.nav-label {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.count {
  margin-left: auto;
  min-width: 20px;
  padding: 0 6px;
  border-radius: var(--r-pill);
  background: var(--accent);
  color: var(--accent-ink);
  font-size: var(--fs-xs);
  font-weight: 600;
  text-align: center;
  line-height: 18px;
}
.nav-user {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 8px;
  padding: 10px 4px 2px 8px;
  border-top: 1px solid var(--line);
}
.avatar {
  display: inline-grid;
  place-items: center;
  width: 28px;
  height: 28px;
  border-radius: var(--r-pill);
  background: var(--fill);
  color: var(--ink-2);
  font-size: 13px;
  font-weight: 600;
  flex: none;
}
.who {
  flex: 1;
  min-width: 0;
}
.uname {
  font-size: 13px;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.role {
  font-size: var(--fs-s);
  color: var(--muted);
}

.top {
  grid-column: 2;
  position: sticky;
  top: 0;
  z-index: 20;
  min-height: 52px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 16px 0 24px;
  border-bottom: 1px solid var(--line);
}
.modsw button {
  min-width: 84px;
}
.mockchip {
  color: var(--muted);
}
.status {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--muted);
  font-size: 13px;
  margin-right: 4px;
}
.status b {
  color: var(--ink);
  font-weight: 500;
}
.dot {
  width: 7px;
  height: 7px;
  border-radius: var(--r-pill);
  background: var(--ok-dot);
}
.is-off .dot {
  background: var(--warn-dot);
}
.reconn {
  color: var(--warn);
}
.main {
  grid-column: 2;
  min-width: 0;
}
.scrim,
.only-narrow {
  display: none;
}

@media (max-width: 900px) {
  .shell {
    grid-template-columns: minmax(0, 1fr);
  }
  .top,
  .main {
    grid-column: 1;
  }
  .only-narrow {
    display: inline-flex;
  }
  .wide-only {
    display: none;
  }
  .top {
    padding: 0 10px;
    gap: 8px;
  }
  .nav {
    position: fixed;
    top: 0;
    left: 0;
    bottom: 0;
    z-index: 40;
    width: 270px;
    height: auto;
    background: var(--surface);
    transform: translateX(-100%);
    transition: transform 220ms var(--ease);
    box-shadow: var(--shadow-pop);
  }
  .nav-open .nav {
    transform: none;
  }
  .nav-open .scrim {
    display: block;
    position: fixed;
    inset: 0;
    z-index: 35;
    background: rgb(0 0 0 / 0.25);
  }
}
@media (max-width: 560px) {
  .top {
    flex-wrap: wrap;
    padding: 8px 12px;
    row-gap: 8px;
  }
  .modsw {
    order: 10;
    width: 100%;
  }
  .modsw button {
    min-width: 0;
  }
  .mockchip {
    display: none;
  }
}
</style>
