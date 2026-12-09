<script>
  import StemCard from './lib/StemCard.svelte'

  const API = 'http://localhost:8000'

  const STEPS = ['upload', 'processing', 'results']
  const STEM_LIST = [
    { key: 'vocals', label: 'Vocals', blurb: 'Lead & backing vocals', icon: 'mic' },
    { key: 'drums', label: 'Drums', blurb: 'Kicks, snares & percussion', icon: 'graphic_eq' },
    { key: 'bass', label: 'Bass', blurb: 'Sub & bassline', icon: 'equalizer' },
    { key: 'other', label: 'Other Instruments', blurb: 'Synths, guitars & keys', icon: 'piano' },
  ]

  let step = $state('upload')
  let file = $state(null)
  let result = $state(null)
  let error = $state('')
  let dragging = $state(false)
  let elapsed = $state(0)
  let fileInput = $state()
  let controller

  const songName = $derived(result ? result.filename.replace(/\.[^.]+$/, '') : '')

  function pill(i) {
    const cur = STEPS.indexOf(step)
    if (i < cur) return 'bg-stem-bass-tint text-on-stem-bass-tint'
    if (i === cur) return 'bg-light-primary text-white'
    return 'bg-light-surface-container text-light-on-surface-variant'
  }

  function pick(f) {
    if (!f) return
    if (!/\.(mp3|wav)$/i.test(f.name) && !f.type.startsWith('audio/')) {
      error = 'Please choose an MP3 or WAV file.'
      return
    }
    error = ''
    file = f
  }

  function onDrop(e) {
    e.preventDefault()
    dragging = false
    pick(e.dataTransfer.files[0])
  }

  async function split() {
    if (!file) return
    error = ''
    step = 'processing'
    controller = new AbortController()
    try {
      const form = new FormData()
      form.append('file', file)
      const res = await fetch(`${API}/upload`, {
        method: 'POST',
        body: form,
        signal: controller.signal,
      })
      if (!res.ok) throw new Error(`Server error (${res.status})`)
      result = await res.json()
      step = 'results'
    } catch (e) {
      if (e.name === 'AbortError') return
      error = `Something went wrong: ${e.message}. Is the backend running?`
      step = 'upload'
    }
  }

  function reset() {
    controller?.abort()
    file = null
    result = null
    error = ''
    step = 'upload'
  }

  function mmss(s) {
    return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`
  }

  function mb(bytes) {
    return (bytes / 1024 / 1024).toFixed(1)
  }

  $effect(() => {
    if (step !== 'processing') return
    elapsed = 0
    const id = setInterval(() => elapsed++, 1000)
    return () => clearInterval(id)
  })
</script>

<div class="flex min-h-screen flex-col bg-light-surface text-light-on-surface">
  <header class="w-full border-b border-light-outline-variant bg-light-surface-container-lowest">
    <div class="mx-auto flex max-w-4xl flex-wrap items-center justify-between gap-gutter-md px-gutter-xl py-gutter-md">
      <button type="button" onclick={reset} class="flex items-center gap-gutter-sm">
        <div class="flex h-6 items-end gap-gutter-xs" aria-hidden="true">
          <span class="h-3 w-1.5 rounded-full bg-stem-vocals"></span>
          <span class="h-6 w-1.5 rounded-full bg-stem-drums"></span>
          <span class="h-4 w-1.5 rounded-full bg-stem-bass"></span>
          <span class="h-5 w-1.5 rounded-full bg-stem-other"></span>
        </div>
        <span class="font-title text-title-md">Stem Splitter</span>
      </button>

      <nav aria-label="Workflow steps" class="flex items-center gap-gutter-sm">
        {#each ['1. Upload', '2. Processing', '3. Results'] as label, i}
          {#if i > 0}
            <span class="material-symbols-outlined text-body-md text-light-on-surface-variant">chevron_right</span>
          {/if}
          <span class="inline-flex items-center gap-gutter-xs rounded-full px-gutter-md py-gutter-xs {pill(i)}">
            {#if i < STEPS.indexOf(step)}
              <span class="material-symbols-outlined text-label-sm">check</span>
            {/if}
            <span class="font-label text-label-sm tabular-nums">{label}</span>
          </span>
        {/each}
      </nav>
    </div>
  </header>

  <main class="mx-auto flex w-full max-w-4xl flex-1 flex-col justify-center gap-gutter-xl px-gutter-xl py-section">
    {#if step === 'upload'}
      <section class="flex flex-col items-center gap-gutter-md text-center">
        <h1 class="max-w-2xl text-balance font-display text-display-lg-mobile md:text-display-lg">
          Split any song into four clean stems.
        </h1>
        <p class="max-w-prose text-pretty font-body text-body-lg text-light-on-surface-variant">
          Upload an MP3 or WAV track and our AI will separate vocals, drums, bass, and other
          instruments in about a minute or two.
        </p>
      </section>

      <div
        role="button"
        tabindex="0"
        onclick={() => fileInput.click()}
        onkeydown={(e) => (e.key === 'Enter' || e.key === ' ') && fileInput.click()}
        ondragover={(e) => {
          e.preventDefault()
          dragging = true
        }}
        ondragleave={() => (dragging = false)}
        ondrop={onDrop}
        class="flex w-full cursor-pointer flex-col items-center gap-gutter-lg rounded-xl border-2 border-dashed p-section text-center transition-colors
          {dragging
          ? 'border-light-primary bg-light-surface-container'
          : 'border-light-outline-variant bg-light-surface-container-lowest hover:border-light-primary hover:bg-light-surface-container-low'}"
      >
        <input
          type="file"
          accept=".mp3,.wav,audio/mpeg,audio/wav"
          class="sr-only"
          bind:this={fileInput}
          onchange={(e) => pick(e.target.files[0])}
        />

        <div class="flex items-center gap-gutter-sm" aria-hidden="true">
          {#each STEM_LIST as s}
            <div class="flex h-10 w-10 items-center justify-center rounded-md text-white" style:background="var(--color-stem-{s.key})">
              <span class="material-symbols-outlined text-title-md">{s.icon}</span>
            </div>
          {/each}
        </div>

        <div class="flex flex-col items-center gap-gutter-xs">
          <h2 class="font-title text-title-md break-all">{file ? file.name : 'Drop your song here'}</h2>
          <p class="font-body text-body-md text-light-on-surface-variant">
            {file ? `${mb(file.size)} MB selected · Ready to separate into 4 stems` : 'or browse from your computer to start separating'}
          </p>
        </div>

        {#if file}
          <button
            type="button"
            onclick={(e) => {
              e.stopPropagation()
              split()
            }}
            class="inline-flex items-center gap-gutter-sm rounded-full bg-light-primary px-gutter-lg py-gutter-md text-white transition hover:bg-light-primary-container active:scale-95"
          >
            <span class="material-symbols-outlined text-title-md">call_split</span>
            <span class="font-label text-label-lg">Split stems</span>
          </button>
        {:else}
          <button
            type="button"
            onclick={(e) => {
              e.stopPropagation()
              fileInput.click()
            }}
            class="inline-flex items-center gap-gutter-sm rounded-full bg-light-primary px-gutter-lg py-gutter-md text-white transition hover:bg-light-primary-container active:scale-95"
          >
            <span class="material-symbols-outlined text-title-md">upload_file</span>
            <span class="font-label text-label-lg">Choose Audio File</span>
          </button>
        {/if}

        <div class="flex flex-wrap items-center justify-center gap-gutter-sm">
          <span class="rounded-full bg-stem-vocals-tint px-gutter-md py-gutter-xs font-label text-label-sm text-on-stem-vocals-tint">MP3</span>
          <span class="rounded-full bg-stem-drums-tint px-gutter-md py-gutter-xs font-label text-label-sm text-on-stem-drums-tint">WAV</span>
          <span class="font-mono text-mono-md text-light-on-surface-variant">About 1 to 2 min</span>
        </div>
      </div>

      <section class="grid grid-cols-2 gap-gutter-md md:grid-cols-4">
        {#each STEM_LIST as s}
          <div class="flex items-center gap-gutter-sm rounded-lg bg-light-surface-container-low p-gutter-md">
            <span class="h-3 w-3 shrink-0 rounded-full" style:background="var(--color-stem-{s.key})"></span>
            <span class="font-label text-label-lg">{s.label}</span>
          </div>
        {/each}
      </section>
    {:else if step === 'processing'}
      <section class="flex flex-col gap-gutter-xl rounded-xl border border-light-outline-variant bg-light-surface-container-lowest p-gutter-xl">
        <div class="flex flex-wrap items-center justify-between gap-gutter-md rounded-lg bg-light-surface-container-low p-gutter-md">
          <div class="flex items-center gap-gutter-md">
            <div class="flex h-10 w-10 shrink-0 items-center justify-center rounded-md bg-stem-vocals-tint text-on-stem-vocals-tint">
              <span class="material-symbols-outlined text-title-md">audio_file</span>
            </div>
            <div>
              <p class="font-label text-label-lg break-all">{file.name}</p>
              <p class="font-mono text-mono-md text-light-on-surface-variant">{mb(file.size)} MB</p>
            </div>
          </div>
          <span class="inline-flex items-center gap-gutter-xs rounded-full bg-stem-other-tint px-gutter-md py-gutter-xs text-on-stem-other-tint">
            <span class="material-symbols-outlined text-label-sm">hourglass_top</span>
            <span class="font-label text-label-sm tabular-nums">{mmss(elapsed)} elapsed</span>
          </span>
        </div>

        <div class="flex flex-col gap-gutter-sm">
          <h1 class="text-balance font-display text-headline-lg-mobile md:text-headline-lg">Separating your stems...</h1>
          <p class="max-w-prose text-pretty font-body text-body-lg text-light-on-surface-variant">
            Our AI is isolating each instrument into its own clean track. This usually takes a
            minute or two. Keep this tab open while we finish.
          </p>
        </div>

        <div role="progressbar" aria-label="Separating audio stems" class="h-3 w-full overflow-hidden rounded-full bg-light-surface-container-high">
          <div class="indeterminate h-full w-1/3 rounded-full bg-light-primary"></div>
        </div>

        <div class="grid grid-cols-1 gap-gutter-md sm:grid-cols-2">
          {#each STEM_LIST as s}
            <div class="flex items-center justify-between gap-gutter-md rounded-lg bg-light-surface-container-low p-gutter-md">
              <div class="flex items-center gap-gutter-sm">
                <div class="flex h-9 w-9 shrink-0 items-center justify-center rounded-md text-white" style:background="var(--color-stem-{s.key})">
                  <span class="material-symbols-outlined text-title-md">{s.icon}</span>
                </div>
                <span class="font-label text-label-lg">{s.label}</span>
              </div>
              <span class="rounded-full bg-light-surface-container-high px-gutter-sm py-gutter-xs font-label text-label-sm text-light-on-surface-variant">Working</span>
            </div>
          {/each}
        </div>

        <div class="flex items-center justify-end border-t border-light-outline-variant pt-gutter-sm">
          <button
            type="button"
            onclick={reset}
            class="rounded-full border-2 border-light-outline-variant bg-light-surface-container-lowest px-gutter-lg py-gutter-sm font-label text-label-lg transition hover:bg-light-surface-container active:scale-95"
          >
            Cancel &amp; Upload Another
          </button>
        </div>
      </section>
    {:else}
      <section class="flex flex-wrap items-end justify-between gap-gutter-lg">
        <div class="flex flex-col gap-gutter-sm">
          <div>
            <span class="inline-flex items-center gap-gutter-xs rounded-full bg-stem-bass-tint px-gutter-md py-gutter-xs text-on-stem-bass-tint">
              <span class="material-symbols-outlined text-label-sm">check</span>
              <span class="font-label text-label-sm">4 Stems Ready</span>
            </span>
          </div>
          <h1 class="text-balance font-display text-headline-lg-mobile md:text-headline-lg break-all">{result.filename}</h1>
        </div>
        <button
          type="button"
          onclick={reset}
          class="inline-flex items-center gap-gutter-sm rounded-full border-2 border-light-outline-variant bg-light-surface-container-lowest px-gutter-lg py-gutter-md transition hover:bg-light-surface-container active:scale-95"
        >
          <span class="material-symbols-outlined text-title-md">refresh</span>
          <span class="font-label text-label-lg">Split Another Song</span>
        </button>
      </section>

      <section aria-label="Separated stems" class="flex flex-col gap-gutter-md">
        {#each STEM_LIST as s}
          <StemCard stem={s} url={API + result[s.key]} {songName} />
        {/each}
      </section>
    {/if}

    {#if error}
      <p class="rounded-lg bg-light-error-container p-gutter-md font-body text-body-md text-light-on-error-container">
        {error}
      </p>
    {/if}
  </main>
</div>

<style>
  .indeterminate {
    animation: slide 1.4s ease-in-out infinite;
  }
  @keyframes slide {
    0% { transform: translateX(-100%); }
    100% { transform: translateX(300%); }
  }
</style>