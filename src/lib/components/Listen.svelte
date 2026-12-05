<!--
  The audio companion under the standfirst, kept small: a round play button with "Listen · 10:03
  min". Once started, the label gives way to a thin timeline (drag it with finger or cursor, or use
  the arrow keys) with the time played and the time left. "Transcript" opens the full text in a
  sheet (Transcript.svelte); on phones under 420 px it shows as an icon while playing, so the row fits. Chapters and turns come from src/lib/data/podcast.json; the audio is
  static/podcast/companion.mp3.
-->
<script lang="ts">
	import { onMount } from 'svelte';
	import {
		pod,
		duration,
		player,
		chapterAt,
		clock,
		toggle,
		seek,
		step
	} from '#lib/podcast.svelte.ts';
	import { play } from '#lib/sound.svelte.ts';
	import { tick } from '#lib/haptics.ts';

	const has = pod.audio !== null;
	const partial = pod.parts.recorded < pod.parts.total;
	const minutes = `${clock(duration)} min`;

	let row: HTMLElement | undefined = $state();
	let track: HTMLDivElement | undefined = $state();
	let dragT: number | null = $state(null);
	let hoverT: number | null = $state(null);
	let dragging = false;
	let lastCh = 0;

	const shown = $derived(dragT ?? player.t);
	const pct = $derived(duration ? Math.min(100, (100 * shown) / duration) : 0);
	const tagT = $derived(dragT ?? hoverT);

	function tAt(e: PointerEvent) {
		const r = track!.getBoundingClientRect();
		return Math.min(1, Math.max(0, (e.clientX - r.left) / r.width)) * duration;
	}
	function down(e: PointerEvent) {
		if (e.button !== 0) return;
		dragging = true;
		track!.setPointerCapture(e.pointerId);
		dragT = tAt(e);
		lastCh = chapterAt(dragT);
	}
	function move(e: PointerEvent) {
		const t = tAt(e);
		if (dragging) {
			dragT = t;
			const c = chapterAt(t);
			if (c !== lastCh) {
				// a soft detent where the finger crosses into another chapter
				play('detent', c > lastCh ? 1.1 : 0.9);
				if (e.pointerType === 'touch') tick();
				lastCh = c;
			}
		} else if (e.pointerType !== 'touch') hoverT = t;
	}
	function up() {
		if (!dragging) return;
		dragging = false;
		if (dragT !== null) seek(dragT);
		dragT = null;
	}
	function cancel() {
		dragging = false;
		dragT = null;
	}
	function key(e: KeyboardEvent) {
		const big = e.shiftKey ? 30 : 5;
		switch (e.key) {
			case 'ArrowRight':
			case 'ArrowUp':
				seek(player.t + big);
				break;
			case 'ArrowLeft':
			case 'ArrowDown':
				seek(player.t - big);
				break;
			case 'PageUp':
				step(1);
				break;
			case 'PageDown':
				step(-1);
				break;
			case 'Home':
				seek(0);
				break;
			case 'End':
				seek(duration);
				break;
			default:
				return;
		}
		e.preventDefault();
	}

	onMount(() => {
		const io = new IntersectionObserver(([e]) => (player.inView = e.isIntersecting), {
			rootMargin: '-50px 0px 0px 0px'
		});
		if (row) io.observe(row);
		return () => io.disconnect();
	});
</script>

<div class="listen" class:live={player.started} bind:this={row}>
	<button
		type="button"
		class="go"
		disabled={!has}
		aria-label={player.started ? (player.playing ? 'Pause' : 'Play') : undefined}
		onclick={toggle}
	>
		<span class="ring" class:wait={player.waiting && player.playing} aria-hidden="true">
			<svg viewBox="0 0 24 24">
				{#if player.playing}
					<rect x="7" y="6" width="3.6" height="12" rx="0.8" />
					<rect x="13.4" y="6" width="3.6" height="12" rx="0.8" />
				{:else}
					<path
						d="M9 6.6v10.8a.7.7 0 0 0 1.07.6l8.4-5.4a.7.7 0 0 0 0-1.2l-8.4-5.4A.7.7 0 0 0 9 6.6z"
					/>
				{/if}
			</svg>
		</span>
		{#if !player.started}
			<span class="lab">
				{#if has}Listen · {minutes}{:else}Listen · not recorded yet{/if}
			</span>
		{/if}
	</button>

	{#if player.started}
		<span class="time num" aria-hidden="true">{clock(shown)}</span>
		<div
			class="track"
			bind:this={track}
			role="slider"
			tabindex="0"
			aria-label="Position in the audio"
			aria-valuemin={0}
			aria-valuemax={Math.round(duration)}
			aria-valuenow={Math.round(shown)}
			aria-valuetext="{clock(shown)} of {clock(duration)}, {pod.chapters[chapterAt(shown)].title}"
			onpointerdown={down}
			onpointermove={move}
			onpointerup={up}
			onpointercancel={cancel}
			onpointerleave={() => (hoverT = null)}
			onkeydown={key}
		>
			<span class="rail" aria-hidden="true"></span>
			{#each pod.chapters as c, i (i)}
				{#if c.start !== null && c.start > 0}
					<span class="mark" style="left: {(100 * c.start) / duration}%" aria-hidden="true"></span>
				{/if}
			{/each}
			<span class="fill" style="transform: scaleX({pct / 100})" aria-hidden="true"></span>
			<span class="dot" class:held={dragT !== null} style="left: {pct}%" aria-hidden="true"></span>
			{#if tagT !== null}
				<span
					class="tag"
					style="left: clamp(3.5rem, {(100 * tagT) / duration}%, calc(100% - 3.5rem))"
					aria-hidden="true"
				>
					<b class="num">{clock(tagT)}</b>
					{pod.chapters[chapterAt(tagT)].title}
				</span>
			{/if}
		</div>
		<span class="time num" aria-hidden="true">-{clock(duration - shown)}</span>
	{:else if has && partial}
		<span class="parts">part {pod.parts.recorded} of {pod.parts.total} recorded</span>
	{/if}

	<button
		type="button"
		class="txbtn"
		aria-haspopup="dialog"
		aria-expanded={player.open}
		onclick={() => (player.open = true)}
	>
		<!-- on narrow screens, while the timeline shows, the button keeps only its icon -->
		<svg class="txbtn__i" viewBox="0 0 16 16" aria-hidden="true">
			<path d="M3 4h10M3 8h10M3 12h6" />
		</svg>
		<span class="txbtn__l">Transcript</span>
	</button>
</div>
{#if pod.test}
	<p class="test">Test audio: a computer voice stands in until the recording is downloaded.</p>
{/if}

<style>
	.listen {
		display: flex;
		align-items: center;
		gap: 0.7rem;
		min-height: 3.6rem;
		margin-top: 1.5rem;
		padding-top: 1rem;
		border-top: 1px solid var(--rule);
		font-family: var(--f-sans);
		font-size: 0.9rem;
		color: var(--ink);
	}
	.go {
		display: inline-flex;
		align-items: center;
		gap: 0.7rem;
		padding: 0;
		border: 0;
		background: none;
		color: inherit;
		font: inherit;
		cursor: pointer;
		touch-action: manipulation;
		-webkit-tap-highlight-color: transparent;
	}
	.go:disabled {
		cursor: default;
		color: var(--ink-3);
	}
	.ring {
		position: relative;
		display: grid;
		place-items: center;
		width: 2.5rem;
		height: 2.5rem;
		flex: none;
		border: 1px solid var(--rule-strong);
		border-radius: 50%;
		transition:
			transform var(--dur-press) var(--ease-out),
			border-color var(--dur-ui) var(--ease-out);
	}
	.ring svg {
		width: 1.2rem;
		height: 1.2rem;
		fill: currentColor;
	}
	.go:active:not(:disabled) .ring {
		transform: scale(0.93);
	}
	@media (hover: hover) and (pointer: fine) {
		.go:hover:not(:disabled) .ring {
			border-color: var(--ink);
		}
	}
	/* loading: a short arc turns round the button */
	.ring.wait::after {
		content: '';
		position: absolute;
		inset: -2px;
		border-radius: 50%;
		border: 1.5px solid transparent;
		border-top-color: var(--ink);
		animation: spin 0.9s linear infinite;
	}
	@keyframes spin {
		to {
			transform: rotate(1turn);
		}
	}
	@media (prefers-reduced-motion: reduce) {
		.ring.wait::after {
			animation: none;
		}
	}
	.lab {
		white-space: nowrap;
	}
	.parts {
		font-size: 0.8rem;
		color: var(--ink-3);
	}

	/* timeline */
	.time {
		flex: none;
		min-width: 2.4rem;
		font-size: 0.8rem;
		color: var(--ink-2);
	}
	.time:last-of-type {
		text-align: right;
	}
	.track {
		position: relative;
		flex: 1;
		min-width: 6rem;
		height: 2.2rem;
		cursor: pointer;
		touch-action: pan-y;
		-webkit-tap-highlight-color: transparent;
		user-select: none;
		-webkit-user-select: none;
		border-radius: 3px;
	}
	.rail,
	.fill {
		position: absolute;
		left: 0;
		right: 0;
		top: 50%;
		height: 2px;
		margin-top: -1px;
		border-radius: 1px;
		pointer-events: none;
	}
	.rail {
		background: #c9c3b8;
		transform-origin: 0 50%;
	}
	.fill {
		background: var(--ink);
		transform-origin: 0 50%;
	}
	/* when the timeline first appears, its line draws from the play button outwards */
	@media (prefers-reduced-motion: no-preference) {
		.live .rail {
			animation: draw 420ms var(--ease-out);
		}
	}
	@keyframes draw {
		from {
			transform: scaleX(0);
		}
	}
	.mark {
		position: absolute;
		top: 50%;
		width: 1px;
		height: 7px;
		margin: -3.5px 0 0 -0.5px;
		background: var(--ink-3);
		pointer-events: none;
	}
	.dot {
		position: absolute;
		top: 50%;
		width: 10px;
		height: 10px;
		margin: -5px 0 0 -5px;
		border-radius: 50%;
		background: var(--ink);
		pointer-events: none;
		transition: transform var(--dur-press) var(--ease-out);
	}
	.dot.held {
		transform: scale(1.35);
	}
	@media (hover: hover) and (pointer: fine) {
		.track:hover .dot {
			transform: scale(1.25);
		}
	}
	.tag {
		position: absolute;
		bottom: calc(100% + 2px);
		transform: translateX(-50%);
		padding: 0.18rem 0.45rem;
		border-radius: 4px;
		background: var(--ink);
		color: var(--paper);
		font-size: 0.72rem;
		white-space: nowrap;
		pointer-events: none;
	}
	.tag b {
		margin-right: 0.2rem;
	}

	.txbtn {
		flex: none;
		margin-left: auto;
		min-height: 2.25rem;
		padding: 0.3rem 0.85rem;
		border: 1px solid var(--rule-strong);
		border-radius: 999px;
		background: transparent;
		color: inherit;
		font: inherit;
		font-size: 0.85rem;
		cursor: pointer;
		touch-action: manipulation;
		transition:
			transform var(--dur-press) var(--ease-out),
			border-color var(--dur-ui) var(--ease-out);
	}
	.txbtn:active {
		transform: scale(0.96);
	}
	.txbtn__i {
		display: none;
		width: 1rem;
		height: 1rem;
		fill: none;
		stroke: currentColor;
		stroke-width: 1.6;
		stroke-linecap: round;
	}
	@media (hover: hover) and (pointer: fine) {
		.txbtn:hover {
			border-color: var(--ink);
		}
	}
	@media (max-width: 419px) {
		.listen {
			gap: 0.55rem;
		}
		.parts {
			display: none;
		}
		.track {
			min-width: 4.5rem;
		}
		.live .txbtn {
			display: grid;
			place-items: center;
			width: 2.5rem;
			height: 2.5rem;
			padding: 0;
			border-radius: 50%;
		}
		.live .txbtn__i {
			display: block;
		}
		.live .txbtn__l {
			position: absolute;
			width: 1px;
			height: 1px;
			overflow: hidden;
			clip-path: inset(50%);
			white-space: nowrap;
		}
	}
	.test {
		margin-top: 0.5rem;
		font-family: var(--f-sans);
		font-size: 0.75rem;
		font-weight: 650;
		color: var(--amber-deep);
	}
</style>
