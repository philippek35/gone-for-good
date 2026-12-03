import { prefersReducedMotion } from 'svelte/motion';

/**
 * Svelte action: a figure draws its marks once, the first time the reader scrolls it into view.
 * `pre` holds the marks at rest; on first view it is swapped for `drawing`, which carries the
 * slower, staggered transitions, and `drawing` is removed once they are over, so hovering later
 * reacts at full speed. Figures already on screen when the page opens, and readers who ask for
 * reduced motion, see the finished figure straight away. Without JavaScript it is simply shown.
 */
export function drawIn(node: Element) {
	if (prefersReducedMotion.current) return;
	if (node.getBoundingClientRect().top < window.innerHeight * 0.9) return;
	node.classList.add('pre');
	let timer = 0;
	const io = new IntersectionObserver(
		(entries) => {
			if (!entries.some((e) => e.isIntersecting)) return;
			io.disconnect();
			node.classList.add('drawing');
			node.classList.remove('pre');
			timer = window.setTimeout(() => node.classList.remove('drawing'), 1600);
		},
		{ threshold: 0.3 }
	);
	io.observe(node);
	return {
		destroy() {
			io.disconnect();
			clearTimeout(timer);
		}
	};
}
