<script lang="ts">
	import '@fontsource-variable/newsreader/opsz.css';
	import '@fontsource-variable/newsreader/opsz-italic.css';
	import '@fontsource-variable/public-sans/wght.css';
	import '@fontsource-variable/big-shoulders-display/wght';
	import '#lib/styles/tokens.css';
	import '#lib/styles/base.css';
	import favicon from '#lib/assets/favicon.svg';
	import { asset } from '$app/paths';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();
</script>

<!-- The icon: a condensed G on an amber tile, like the tiles of the state map (Figure 1).
     SVG for current browsers, ICO (16/32/48 px) for the rest, a square PNG for iPhone home screens.
     The PNG and ICO are rendered from the SVG. -->
<svelte:head>
	<link rel="icon" href={asset('favicon.ico')} sizes="48x48" />
	<link rel="icon" href={favicon} type="image/svg+xml" />
	<link rel="apple-touch-icon" href={asset('apple-touch-icon.png')} />
</svelte:head>

{@render children()}
