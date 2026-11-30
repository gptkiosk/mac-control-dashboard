<script setup lang="ts">
// A template's store-style icon (or a store-like monogram tile when no icon file exists),
// with a visual source badge across the icon showing Store vs. Local import.
import { computed } from 'vue'
import { iconFor, monogram, seriesFor } from '@/lib/templateStore'

const props = defineProps<{ id: string; title: string; source?: 'local' | 'store' }>()
const src = computed(() => iconFor(props.id))
const series = computed(() => `var(--series-${seriesFor(props.id)})`)
const seriesSoft = computed(() => `var(--series-${seriesFor(props.id)}-soft)`)
const badgeLabel = computed(() => props.source === 'local' ? 'Local' : props.source === 'store' ? 'Store' : '')
const badgeTitle = computed(() => props.source === 'local' ? 'Locally imported template' : 'Template from the signed store')
</script>

<template>
  <span class="ticon-wrap" :class="source ? `is-${source}` : ''">
    <img v-if="src" class="ticon" :src="src" alt="" aria-hidden="true" data-test="icon" />
    <span v-else class="ticon placeholder" aria-hidden="true" data-test="icon-placeholder" :title="`Icon placeholder: add assets/template-icons/${id}.webp`"
      :style="{ '--tile-accent': series, '--tile-soft': seriesSoft }">{{ monogram(title) }}</span>
    <span v-if="source" class="source-ribbon" :data-source="source" data-test="icon-source-badge" :title="badgeTitle" aria-hidden="true">
      <svg v-if="source === 'local'" class="source-glyph" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">
        <path d="M1.5 3.5h3l1 1.2h5v4.8a1 1 0 0 1-1 1h-7a1 1 0 0 1-1-1V3.5z" />
      </svg>
      <svg v-else class="source-glyph" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">
        <path d="M2 4.5h8l-.6 5.5a1 1 0 0 1-1 .9H3.6a1 1 0 0 1-1-.9L2 4.5z" />
        <path d="M4.2 4.5V3.4a1.8 1.8 0 0 1 3.6 0v1.1" />
      </svg>
      <span class="source-text">{{ badgeLabel }}</span>
    </span>
  </span>
</template>

<style scoped>
.ticon-wrap { position: relative; display: inline-grid; inline-size: var(--store-icon-size); block-size: var(--store-icon-size); flex: none; border-radius: var(--radius); overflow: hidden; box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.22), 0 1px 2px rgba(0, 0, 0, 0.16); }
.ticon-wrap.is-local { outline: 1.5px solid var(--warn); outline-offset: -1.5px; }
.ticon { inline-size: 100%; block-size: 100%; display: block; object-fit: cover; }
.placeholder { display: grid; place-items: center; padding-bottom: 0.7rem; background: linear-gradient(145deg, var(--tile-accent), color-mix(in srgb, var(--tile-accent) 62%, #0b1020)); color: #fff; font-weight: var(--font-weight-strong); font-size: var(--font-size-sm); letter-spacing: var(--nav-letter-spacing); text-shadow: 0 1px 2px rgba(0, 0, 0, 0.35); }
.source-ribbon { position: absolute; inset-inline: 0; inset-block-end: 0; display: flex; align-items: center; justify-content: center; gap: 2px; padding: 1px 3px 2px; font-size: 8.5px; font-weight: 700; line-height: 1; letter-spacing: 0.04em; text-transform: uppercase; color: #fff; backdrop-filter: blur(4px); }
.source-ribbon[data-source='store'] { background: color-mix(in srgb, var(--accent) 88%, #07111e); }
.source-ribbon[data-source='local'] { background: color-mix(in srgb, var(--warn) 92%, #1f1000); }
.source-glyph { inline-size: 9px; block-size: 9px; flex: none; }
.source-text { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
</style>
