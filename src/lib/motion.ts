import { prefersReducedMotion } from 'svelte/motion';
import { cubicOut } from 'svelte/easing';

/** Emil Kowalski's ease-out, cubic-bezier(0.23, 1, 0.32, 1), approximated for JS tweens. */
export function easeOut(t: number): number {
	return 1 - Math.pow(1 - t, 4.2);
}

/** cubic-bezier(0.77, 0, 0.175, 1) is close to a strong ease-in-out. */
export function easeInOut(t: number): number {
	return t < 0.5 ? 16 * t ** 5 : 1 - Math.pow(-2 * t + 2, 5) / 2;
}

/** Duration that collapses when the reader asks for reduced motion. */
export function dur(ms: number): number {
	return prefersReducedMotion.current ? 0 : ms;
}

export { cubicOut };
