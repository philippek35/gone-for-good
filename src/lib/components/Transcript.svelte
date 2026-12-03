<!--
  The podcast transcript in a sheet: from the right on wide screens, from the bottom on phones.
  Chapters are headings; each recorded turn has its time, which plays from there; the turn being
  heard is lit and the text follows the voice (inside the sheet only, and only while the reader is
  following). Escape, the close button or a click outside closes it.
-->
<script lang="ts">
	import { untrack } from 'svelte';
	import { prefersReducedMotion } from 'svelte/motion';
	import {
		pod,
		duration,
		player,
		RATES,
		turnAt,
		chapterAt,
		clock,
		toggle,
		seek,
		playChapter,
		setRate
	} from '#lib/podcast.svelte.ts';

	let { sections }: { sections: { id: string; title: string }[] } = $props();

	const has = pod.audio !== null;
	const partial = pod.parts.recorded < pod.parts.total;

	let dlg: HTMLDialogElement | undefined = $state();
	let scroller: HTMLDivElement | undefined = $state();
	const cur = $derived(turnAt(player.t));
	const ch = $derived(chapterAt(player.t));

	$effect(() => {
		if (!dlg) return;
		if (player.open && !dlg.open) dlg.showModal();
		else if (!player.open && dlg.open) dlg.close();
	});

	function backdrop(e: MouseEvent) {
		if (e.target === dlg) player.open = false;
	}

	function sectionLabel(id: string) {
		const i = sections.findIndex((s) => s.id === id);
		return i < 0 ? '' : String(i + 1).padStart(2, '0');
	}

	// leave the sheet and go to the part of the page a chapter talks about
	function goTo(e: MouseEvent, id: string) {
		e.preventDefault();
		player.open = false;
		requestAnimationFrame(() => {
			history.replaceState(null, '', `#${id}`);
			document.getElementById(id)?.scrollIntoView({
				behavior: prefersReducedMotion.current ? 'auto' : 'smooth'
			});
		});
	}

	function nextRate() {
		setRate(RATES[(RATES.indexOf(player.rate) + 1) % RATES.length]);
	}

	// open at the turn being heard, then follow the voice while the reader follows: if they
	// scrolled the text away, it stays put
	let prevTurn = -1;
	let shown = false;
	$effect(() => {
		const i = cur;
		const open = player.open;
		untrack(() => {
			if (!scroller || !open) {
				prevTurn = i;
				shown = false;
				return;
			}
			const now = scroller.querySelector<HTMLElement>(`[data-i="${i}"]`);
			if (!shown) {
				shown = true;
				prevTurn = i;
				if (now && player.started) scroller.scrollTop = now.offsetTop - 48;
				return;
			}
			const before = scroller.querySelector<HTMLElement>(`[data-i="${prevTurn}"]`);
			if (now && i !== prevTurn && player.playing && (!before || visible(before))) {
				scroller.scrollTo({
					top: now.offsetTop - 48,
					behavior: prefersReducedMotion.current ? 'auto' : 'smooth'
				});
			}
			prevTurn = i;
		});
	});
	function visible(el: HTMLElement) {
		const top = el.offsetTop - scroller!.scrollTop;
		return top + el.offsetHeight > 0 && top < scroller!.clientHeight;
	}
</script>

<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_noninteractive_element_interactions -->
<dialog
	class="sheet"
	bind:this={dlg}
	aria-labelledby="tx-h"
	onclose={() => (player.open = false)}
	onclick={backdrop}
>
	<div class="sheet__in">
		<header class="head">
			<div>
				<h2 id="tx-h">Transcript</h2>
				<p class="meta">
					The audio companion{#if has}, {clock(duration)}{#if partial}&nbsp;so far (part {pod.parts
								.recorded} of {pod.parts.total} recorded){/if}{/if}
				</p>
			</div>
			<button
				type="button"
				class="x"
				aria-label="Close the transcript"
				onclick={() => (player.open = false)}
			>
				<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 4l8 8M12 4l-8 8" /></svg>
			</button>
		</header>

		{#if has}
			<div class="ctl">
				<button
					type="button"
					class="pp"
					aria-label={player.playing ? 'Pause' : 'Play'}
					onclick={toggle}
				>
					<svg viewBox="0 0 24 24" aria-hidden="true">
						{#if player.playing}
							<rect x="7" y="6" width="3.6" height="12" rx="0.8" />
							<rect x="13.4" y="6" width="3.6" height="12" rx="0.8" />
						{:else}
							<path
								d="M9 6.6v10.8a.7.7 0 0 0 1.07.6l8.4-5.4a.7.7 0 0 0 0-1.2l-8.4-5.4A.7.7 0 0 0 9 6.6z"
							/>
						{/if}
					</svg>
				</button>
				<span class="num ctl__t">{clock(player.t)} / {clock(duration)}</span>
				<span class="ctl__ch">{pod.chapters[ch].title}</span>
				<button
					type="button"
					class="rate num"
					onclick={nextRate}
					aria-label="Playback speed {player.rate} times; change"
				>
					{player.rate}×
				</button>
			</div>
		{/if}

		<div class="body" bind:this={scroller}>
			{#each pod.chapters as c, i (i)}
				<h3 class:off={c.start === null}>
					<span class="h3__n num">{String(i + 1).padStart(2, '0')}</span>
					<span class="h3__t">{c.title}</span>
					{#if c.start !== null}
						<button
							type="button"
							class="ts num"
							onclick={() => playChapter(i)}
							aria-label="Play chapter {i + 1} from {clock(c.start)}"
						>
							{clock(c.start)}
						</button>
					{:else}
						<span class="h3__off">not recorded yet</span>
					{/if}
					{#if c.anchor}
						<a
							class="go"
							href="#{c.anchor}"
							onclick={(e) => goTo(e, c.anchor!)}
							title="Go to section {sectionLabel(c.anchor)} on the page"
						>
							<span class="visually-hidden">Go to section </span>§{sectionLabel(c.anchor)}
						</a>
					{/if}
				</h3>
				{#each pod.turns as u, j (j)}
					{#if u.chapter === i}
						<p
							class="turn"
							class:now={player.started && j === cur && u.start !== null}
							class:off={u.start === null}
							data-i={j}
						>
							<span class="who" class:ana={u.who === 'Analyst'}>{u.who}</span>
							{#if u.start !== null}
								<button
									type="button"
									class="ts num"
									onclick={() => seek(u.start!, true)}
									aria-label="Play from {clock(u.start)}"
								>
									{clock(u.start)}
								</button>
							{/if}
							<span class="say">{u.text}</span>
						</p>
					{/if}
				{/each}
			{/each}
			<p class="credit">
				Both voices are generated by AI ({pod.voices.host} and {pod.voices.analyst}, made with
				<a href="https://elevenlabs.io">ElevenLabs</a>). They read a script drafted with an AI
				assistant and checked against the paper and our results.
			</p>
		</div>
	</div>
</dialog>

<style>
	/* the page behind stays still while the sheet is open */
	:global(html:has(dialog.sheet[open])) {
		overflow: hidden;
		scrollbar-gutter: stable;
	}
	.sheet {
		position: fixed;
		inset: 0 0 0 auto;
		width: min(34rem, 100vw);
		height: 100dvh;
		max-width: 100vw;
		max-height: 100dvh;
		margin: 0;
		padding: 0;
		border: 0;
		border-left: 1px solid var(--rule);
		background: var(--paper);
		color: var(--ink);
		box-shadow: -24px 0 60px -30px rgba(22, 34, 43, 0.45);
		translate: 0 0;
		transition:
			translate var(--dur-explain) var(--ease-out),
			overlay var(--dur-explain) allow-discrete,
			display var(--dur-explain) allow-discrete;
	}
	.sheet:not([open]) {
		translate: 100% 0;
	}
	@starting-style {
		.sheet[open] {
			translate: 100% 0;
		}
	}
	.sheet::backdrop {
		background: rgba(22, 34, 43, 0.2);
		transition:
			background-color var(--dur-explain) var(--ease-out),
			overlay var(--dur-explain) allow-discrete,
			display var(--dur-explain) allow-discrete;
	}
	.sheet:not([open])::backdrop {
		background: rgba(22, 34, 43, 0);
	}
	@starting-style {
		.sheet[open]::backdrop {
			background: rgba(22, 34, 43, 0);
		}
	}
	/* phones: a sheet from the bottom, the page still visible above it */
	@media (max-width: 699px) {
		.sheet {
			inset: auto 0 0 0;
			width: 100vw;
			height: 88dvh;
			border-left: 0;
			border-radius: 14px 14px 0 0;
			box-shadow: 0 -20px 50px -24px rgba(22, 34, 43, 0.45);
		}
		.sheet:not([open]) {
			translate: 0 100%;
		}
		@starting-style {
			.sheet[open] {
				translate: 0 100%;
			}
		}
	}
	.sheet__in {
		display: flex;
		flex-direction: column;
		height: 100%;
		font-family: var(--f-sans);
	}

	.head {
		display: flex;
		align-items: flex-start;
		justify-content: space-between;
		gap: 1rem;
		padding: 1.1rem 1.25rem 0.8rem;
		border-bottom: 1px solid var(--rule);
	}
	h2 {
		font-family: var(--f-serif);
		font-size: 1.35rem;
		font-weight: 560;
		line-height: 1.2;
	}
	.meta {
		margin-top: 0.15rem;
		font-size: 0.8rem;
		color: var(--ink-3);
	}
	.x {
		flex: none;
		display: grid;
		place-items: center;
		width: 2.4rem;
		height: 2.4rem;
		margin: -0.3rem -0.4rem 0 0;
		padding: 0;
		border: 0;
		border-radius: 50%;
		background: transparent;
		color: var(--ink-2);
		cursor: pointer;
	}
	.x svg {
		width: 0.95rem;
		height: 0.95rem;
		stroke: currentColor;
		stroke-width: 1.8;
		stroke-linecap: round;
	}
	@media (hover: hover) and (pointer: fine) {
		.x:hover {
			background: var(--paper-2);
		}
	}

	.ctl {
		display: flex;
		align-items: center;
		gap: 0.65rem;
		padding: 0.6rem 1.25rem;
		border-bottom: 1px solid var(--rule);
		font-size: 0.8rem;
	}
	.pp {
		flex: none;
		display: grid;
		place-items: center;
		width: 2.2rem;
		height: 2.2rem;
		padding: 0;
		border: 1px solid var(--rule-strong);
		border-radius: 50%;
		background: transparent;
		color: var(--ink);
		cursor: pointer;
		touch-action: manipulation;
		transition: transform var(--dur-press) var(--ease-out);
	}
	.pp:active {
		transform: scale(0.93);
	}
	.pp svg {
		width: 1.05rem;
		height: 1.05rem;
		fill: currentColor;
	}
	.ctl__t {
		flex: none;
		white-space: nowrap;
		color: var(--ink-2);
	}
	.ctl__ch {
		min-width: 0;
		overflow: hidden;
		white-space: nowrap;
		text-overflow: ellipsis;
		color: var(--ink-3);
	}
	.rate {
		margin-left: auto;
		min-height: 1.9rem;
		padding: 0.15rem 0.6rem;
		border: 1px solid var(--rule-strong);
		border-radius: 999px;
		background: transparent;
		color: inherit;
		font-size: 0.78rem;
		cursor: pointer;
	}

	.body {
		position: relative;
		flex: 1;
		overflow-y: auto;
		overscroll-behavior: contain;
		padding: 0.2rem 1.25rem 2rem;
	}
	h3 {
		display: flex;
		align-items: baseline;
		gap: 0.5rem;
		margin: 1.3rem 0 0.4rem;
		font-size: var(--fs-label);
		font-weight: 650;
		color: var(--ink-2);
	}
	.h3__n {
		color: var(--ink-3);
	}
	.h3__t {
		min-width: 0;
	}
	h3.off .h3__t {
		color: var(--ink-3);
	}
	.h3__off {
		font-weight: 500;
		color: var(--ink-3);
		font-size: 0.75rem;
	}
	.go {
		margin-left: auto;
		padding: 0.1rem 0.3rem;
		font-size: 0.72rem;
		font-weight: 600;
		color: var(--ink-3);
		text-decoration: none;
		border-radius: 3px;
	}
	@media (hover: hover) and (pointer: fine) {
		.go:hover {
			color: var(--ink);
			background: var(--paper-2);
		}
	}
	.turn {
		margin: 0 -0.5rem 0.2rem;
		padding: 0.35rem 0.5rem;
		border-radius: 4px;
		font-family: var(--f-serif);
		font-size: 1rem;
		line-height: 1.55;
		transition: background-color var(--dur-state) var(--ease-out);
	}
	.turn.now {
		background: color-mix(in srgb, var(--amber-soft) 55%, transparent);
	}
	.turn.off {
		color: var(--ink-2);
	}
	.who {
		margin-right: 0.35rem;
		font-family: var(--f-sans);
		font-size: 0.75rem;
		font-weight: 700;
		letter-spacing: 0.02em;
	}
	.who.ana {
		color: var(--ink-2);
	}
	.ts {
		margin-right: 0.35rem;
		padding: 0 0.38rem;
		border: 1px solid var(--rule);
		border-radius: 999px;
		background: transparent;
		color: var(--ink-3);
		font-family: var(--f-sans);
		font-size: 0.68rem;
		font-weight: 600;
		vertical-align: 0.1em;
		cursor: pointer;
		touch-action: manipulation;
	}
	@media (pointer: coarse) {
		.ts {
			padding: 0.15rem 0.5rem;
		}
	}
	@media (hover: hover) and (pointer: fine) {
		.ts:hover {
			color: var(--ink);
			border-color: var(--ink);
		}
	}
	.credit {
		margin-top: 1.6rem;
		padding-top: 0.8rem;
		border-top: 1px solid var(--rule);
		font-size: 0.78rem;
		line-height: 1.5;
		color: var(--ink-3);
	}
</style>
