<!-- Segmented control built on native radio buttons: arrow keys, touch and screen readers work as
     usual. A thumb slides to the chosen option; before the script runs, the chosen option is
     filled instead. The thumb can also be dragged: press anywhere on the control and slide
     across the options, by mouse or finger. -->
<script lang="ts" generics="T extends string">
	import { onMount } from 'svelte';
	import { tick } from '#lib/haptics.ts';
	import { play } from '#lib/sound.svelte.ts';

	let {
		legend,
		name,
		options,
		value = $bindable()
	}: {
		legend: string;
		name: string;
		options: { value: T; label: string; disabled?: boolean }[];
		value: T;
	} = $props();

	let track: HTMLDivElement | undefined = $state();
	let box = $state<{ x: number; y: number; w: number; h: number } | null>(null);
	let ready = $state(false);

	function measure() {
		if (!track) return;
		const i = options.findIndex((o) => o.value === value);
		const el = track.querySelectorAll<HTMLElement>('.seg__opt')[i];
		box = el ? { x: el.offsetLeft, y: el.offsetTop, w: el.offsetWidth, h: el.offsetHeight } : null;
	}

	// a click as the thumb settles on a new option (with sound switched on)
	let heard: T | undefined;
	$effect(() => {
		const v = value;
		if (heard !== undefined && v !== heard) play('detent');
		heard = v;
	});

	$effect(() => {
		// re-measure whenever the choice or the options change
		void value;
		void options;
		measure();
	});

	// sliding across the options
	let dragging = false;
	let slid = false;
	let sliding = $state(false);
	function optionAt(e: PointerEvent) {
		const el = document.elementFromPoint(e.clientX, e.clientY)?.closest('.seg__opt');
		if (!el || !track?.contains(el)) return null;
		const o = options[[...track.querySelectorAll('.seg__opt')].indexOf(el)];
		return o && !o.disabled ? o : null;
	}
	function press(e: PointerEvent) {
		if (e.button !== 0) return;
		dragging = true;
		slid = false;
	}
	function slide(e: PointerEvent) {
		if (!dragging) return;
		const o = optionAt(e);
		if (!o || o.value === value) return;
		slid = true;
		sliding = true;
		value = o.value;
		if (e.pointerType === 'touch') tick();
	}
	function letGo() {
		dragging = false;
		sliding = false;
	}
	// a finger lifted after sliding would otherwise "click" the option it started on
	function swallow(e: MouseEvent) {
		if (!slid) return;
		slid = false;
		e.preventDefault();
		e.stopPropagation();
	}

	onMount(() => {
		measure();
		const ro = new ResizeObserver(measure);
		if (track) ro.observe(track);
		document.fonts?.ready.then(measure);
		// Only animate after the first placement, so the thumb never slides in on load.
		const raf = requestAnimationFrame(() => (ready = true));
		return () => {
			ro.disconnect();
			cancelAnimationFrame(raf);
		};
	});
</script>

<fieldset class="seg">
	<legend class="label">{legend}</legend>
	<!-- The radios inside stay the accessible control; sliding is a pointer shortcut on top. -->
	<!-- svelte-ignore a11y_no_static_element_interactions -->
	<div
		class="seg__track"
		class:has-thumb={box}
		class:ready
		class:sliding
		bind:this={track}
		onpointerdown={press}
		onpointermove={slide}
		onpointerup={letGo}
		onpointercancel={letGo}
		onpointerleave={letGo}
		onclickcapture={swallow}
	>
		{#if box}
			<span
				class="seg__thumb"
				aria-hidden="true"
				style="translate:{box.x}px {box.y}px; width:{box.w}px; height:{box.h}px"
			></span>
		{/if}
		{#each options as o (o.value)}
			<label class="seg__opt" class:is-on={value === o.value} class:is-off={o.disabled}>
				<input type="radio" {name} value={o.value} bind:group={value} disabled={o.disabled} />
				<span>{o.label}</span>
			</label>
		{/each}
	</div>
</fieldset>

<style>
	.seg {
		border: 0;
		margin: 0;
		padding: 0;
		min-width: 0;
	}
	legend {
		padding: 0;
		margin-bottom: 0.4rem;
	}
	.seg__track {
		position: relative;
		display: inline-flex;
		flex-wrap: wrap;
		gap: 2px;
		max-width: 100%;
		padding: 3px;
		background: var(--paper-2);
		border: 1px solid var(--rule);
		border-radius: 1.3rem;
		box-shadow: inset 0 1px 2px rgba(22, 34, 43, 0.06);
		touch-action: pan-y;
		-webkit-user-select: none;
		user-select: none;
	}
	.seg__thumb {
		position: absolute;
		left: 0;
		top: 0;
		border-radius: 999px;
		background: var(--ink);
		box-shadow:
			0 1px 1px rgba(22, 34, 43, 0.2),
			0 4px 12px -5px rgba(22, 34, 43, 0.45);
		pointer-events: none;
	}
	.ready .seg__thumb {
		transition:
			translate var(--dur-spring) var(--ease-spring),
			width var(--dur-spring) var(--ease-spring),
			height var(--dur-state) var(--ease-out),
			scale var(--dur-press) var(--ease-out);
	}
	/* pressing the chosen option squeezes the thumb with it */
	.seg__track:has(.is-on:active) .seg__thumb {
		scale: 0.96;
	}
	/* while sliding, the thumb rises a little off the track */
	.sliding .seg__thumb,
	.seg__track.sliding:has(.is-on:active) .seg__thumb {
		scale: 1.03;
		box-shadow:
			0 1px 1px rgba(22, 34, 43, 0.2),
			0 8px 18px -6px rgba(22, 34, 43, 0.5);
	}
	.seg__opt {
		position: relative;
		display: inline-flex;
		cursor: pointer;
		touch-action: pan-y;
		-webkit-tap-highlight-color: transparent;
	}
	.seg__opt input {
		position: absolute;
		inset: 0;
		opacity: 0;
		margin: 0;
		cursor: pointer;
	}
	.seg__opt span {
		position: relative;
		display: inline-flex;
		align-items: center;
		min-height: 2.15rem;
		padding: 0.38rem 0.85rem;
		font-family: var(--f-sans);
		font-size: 0.86rem;
		font-weight: 600;
		line-height: 1.2;
		color: var(--ink-2);
		border-radius: 999px;
		transition:
			color var(--dur-ui) var(--ease-out),
			background-color var(--dur-ui) var(--ease-out),
			scale var(--dur-press) var(--ease-out);
	}
	.seg__opt:not(.is-off):active span {
		scale: 0.96;
	}
	.seg__opt.is-on span {
		color: var(--paper);
	}
	/* no thumb yet (before the script runs): fill the chosen option itself */
	.seg__track:not(.has-thumb) .seg__opt.is-on span {
		background: var(--ink);
	}
	.seg__opt input:focus-visible + span {
		outline: 2.5px solid var(--focus);
		outline-offset: 1px;
	}
	.seg__opt.is-off {
		cursor: not-allowed;
	}
	.seg__opt.is-off span {
		opacity: 0.42;
	}
	@media (hover: hover) and (pointer: fine) {
		.seg__opt:not(.is-on):not(.is-off):hover span {
			color: var(--ink);
			background: rgba(22, 34, 43, 0.07);
		}
	}
</style>
