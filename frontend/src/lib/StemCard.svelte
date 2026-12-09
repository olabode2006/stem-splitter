<script>
  let { stem, url, songName } = $props()

  const BARS = [16, 28, 36, 20, 32, 40, 24, 32, 16, 28, 36, 20, 32, 24, 16, 28, 20, 36, 24, 12]

  let audio = $state()
  let paused = $state(true)
  let currentTime = $state(0)
  let duration = $state(0)
  let downloading = $state(false)

  const src = $derived(encodeURI(url))
  const progress = $derived(duration ? currentTime / duration : 0)
  const color = $derived(`var(--color-stem-${stem.key})`)
  const tint = $derived(`var(--color-stem-${stem.key}-tint)`)
  const onTint = $derived(`var(--color-on-stem-${stem.key}-tint)`)

  function fmt(s) {
    if (!s || !isFinite(s)) return '00:00'
    const m = Math.floor(s / 60)
    const sec = Math.floor(s % 60)
    return `${String(m).padStart(2, '0')}:${String(sec).padStart(2, '0')}`
  }

  function toggle() {
    if (paused) audio.play()
    else audio.pause()
  }

  function seek(e) {
    if (!duration) return
    const rect = e.currentTarget.getBoundingClientRect()
    audio.currentTime = ((e.clientX - rect.left) / rect.width) * duration
  }

  // fetch as a blob so the browser really downloads it (the plain
  // download attribute is ignored for files from another port)
  async function download() {
    downloading = true
    try {
      const res = await fetch(src)
      const blob = await res.blob()
      const a = document.createElement('a')
      a.href = URL.createObjectURL(blob)
      a.download = `${songName} - ${stem.key}.wav`
      a.click()
      URL.revokeObjectURL(a.href)
    } finally {
      downloading = false
    }
  }
</script>

<article
  class="grid grid-cols-1 md:grid-cols-12 items-center gap-gutter-md rounded-xl border-2 bg-light-surface-container-lowest p-gutter-lg transition-colors"
  style:border-color={paused ? 'var(--color-light-outline-variant)' : color}
>
  <div class="md:col-span-5 flex items-center gap-gutter-md">
    <button
      type="button"
      onclick={toggle}
      aria-label="{paused ? 'Play' : 'Pause'} {stem.label}"
      class="inline-flex h-11 w-11 shrink-0 items-center justify-center rounded-full text-white transition active:scale-95 hover:opacity-90"
      style:background={color}
    >
      <span class="material-symbols-outlined text-title-md" style="font-variation-settings: 'FILL' 1;">
        {paused ? 'play_arrow' : 'pause'}
      </span>
    </button>
    <div
      class="flex h-10 w-10 shrink-0 items-center justify-center rounded-md"
      style:background={tint}
      style:color={onTint}
    >
      <span class="material-symbols-outlined text-title-md">{stem.icon}</span>
    </div>
    <div>
      <h2 class="font-title text-title-md text-light-on-surface">{stem.label}</h2>
      <p class="font-body text-body-md text-light-on-surface-variant">{stem.blurb}</p>
    </div>
  </div>

  <button
    type="button"
    onclick={seek}
    aria-label="Seek {stem.label}"
    class="md:col-span-4 flex h-10 cursor-pointer items-center justify-between"
  >
    {#each BARS as h, i}
      <span
        class="w-1.5 rounded-full"
        style:height="{h}px"
        style:background={i / BARS.length < progress ? color : tint}
      ></span>
    {/each}
  </button>

  <div class="md:col-span-3 flex items-center justify-between gap-gutter-md md:justify-end">
    <span class="font-mono text-mono-md tabular-nums text-light-on-surface-variant">
      {fmt(currentTime)} / {fmt(duration)}
    </span>
    <button
      type="button"
      onclick={download}
      disabled={downloading}
      aria-label="Download {stem.label}"
      class="inline-flex items-center gap-gutter-xs rounded-full border border-light-outline-variant bg-light-surface-container-low px-gutter-md py-gutter-sm text-light-on-surface transition hover:bg-light-surface-container active:scale-95 disabled:opacity-50"
    >
      <span class="material-symbols-outlined text-body-lg">download</span>
      <span class="font-label text-label-sm">{downloading ? 'Saving...' : 'Download'}</span>
    </button>
  </div>

  <audio
    bind:this={audio}
    bind:paused
    bind:currentTime
    bind:duration
    {src}
    preload="metadata"
  ></audio>
</article>