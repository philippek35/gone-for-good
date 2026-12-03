<!-- Segmented control built on native radio buttons: arrow keys, touch and screen readers work as usual. -->
<script lang="ts" generics="T extends string">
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
</script>

<fieldset class="seg">
	<legend class="label">{legend}</legend>
	<div class="seg__track">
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
		display: inline-flex;
		flex-wrap: wrap;
		gap: 0.3rem;
	}
	.seg__opt {
		position: relative;
		display: inline-flex;
		cursor: pointer;
		touch-action: manipulation;
	}
	.seg__opt input {
		position: absolute;
		inset: 0;
		opacity: 0;
		margin: 0;
		cursor: pointer;
	}
	.seg__opt span {
		display: inline-flex;
		align-items: center;
		min-height: 2.25rem;
		padding: 0.4rem 0.8rem;
		font-family: var(--f-sans);
		font-size: 0.86rem;
		font-weight: 600;
		line-height: 1.2;
		color: var(--ink-2);
		border: 1.5px solid var(--rule-strong);
		border-radius: 999px;
		background: var(--paper);
		transition:
			background-color var(--dur-ui) var(--ease-out),
			color var(--dur-ui) var(--ease-out),
			border-color var(--dur-ui) var(--ease-out),
			transform var(--dur-press) var(--ease-out);
	}
	.seg__opt:active span {
		transform: scale(0.97);
	}
	.seg__opt.is-on span {
		background: var(--ink);
		border-color: var(--ink);
		color: var(--paper);
	}
	.seg__opt input:focus-visible + span {
		outline: 2.5px solid var(--focus);
		outline-offset: 2px;
	}
	.seg__opt.is-off {
		cursor: not-allowed;
	}
	.seg__opt.is-off span {
		opacity: 0.45;
	}
	@media (hover: hover) and (pointer: fine) {
		.seg__opt:not(.is-on):not(.is-off):hover span {
			border-color: var(--ink);
			color: var(--ink);
		}
	}
</style>
