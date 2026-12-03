import adapter from '@sveltejs/adapter-static';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

// GitHub Pages serves a project site under /<repository-name>/.
// The deploy workflow sets BASE_PATH; locally it is empty.
const base = (process.env.BASE_PATH ?? '') as '' | `/${string}`;
// OUT_DIR builds somewhere other than build/ (to test or package without replacing the existing build).
const out = process.env.OUT_DIR ?? 'build';

export default defineConfig({
	plugins: [
		sveltekit({
			compilerOptions: {
				// Force runes mode for the project, except for libraries. Can be removed in svelte 6.
				runes: ({ filename }) =>
					filename.split(/[/\\]/).includes('node_modules') ? undefined : true
			},
			adapter: adapter({ pages: out, assets: out, fallback: undefined, strict: true }),
			paths: { base }
		})
	]
});
