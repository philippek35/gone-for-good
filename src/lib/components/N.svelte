<!-- An inline number from the registry (src/lib/data/site.json). Hover shows its source. -->
<script lang="ts">
	import { numbers } from '#lib/data.ts';

	let { k }: { k: string } = $props();
	const e = $derived(numbers[k]);
	$effect.pre(() => {
		if (!e) throw new Error(`Unknown number key: ${k}`);
	});
</script>

<span class="n" title={`${e.source}. ${e.locator}`} data-k={k}>{e.display}</span>

<style>
	.n {
		font-variant-numeric: lining-nums tabular-nums;
		white-space: nowrap;
	}
</style>
