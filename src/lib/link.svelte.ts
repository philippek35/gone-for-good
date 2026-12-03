// The number the reader is pointing at (or has tapped) in the text. Figures light up the
// matching mark, so the sentence and the chart point at the same thing.
//   point/unpoint: a mouse passing over a number (a preview)
//   pin: a click or tap holds it; a figure in the same section may switch to the view the
//        number comes from. Clicking anywhere else, or Escape, lets go.
export const hl = $state<{ key: string | null; pinned: boolean; from: string | null }>({
	key: null,
	pinned: false,
	from: null
});

export function point(k: string) {
	if (!hl.pinned) hl.key = k;
}

export function unpoint(k: string) {
	if (!hl.pinned && hl.key === k) hl.key = null;
}

export function pin(k: string, from: string | null) {
	if (hl.pinned && hl.key === k) return unpin();
	hl.key = k;
	hl.pinned = true;
	hl.from = from;
}

export function unpin() {
	hl.key = null;
	hl.pinned = false;
	hl.from = null;
}

/** True when this number was pinned from the section that holds `node`. */
export function pinnedHere(node: Element | undefined): boolean {
	return !!node && hl.pinned && hl.from !== null && node.closest('section')?.id === hl.from;
}

let installed = false;
export function installUnpin() {
	if (installed || typeof document === 'undefined') return;
	installed = true;
	document.addEventListener('pointerdown', (e) => {
		if (hl.pinned && !(e.target as Element | null)?.closest?.('.n--link')) unpin();
	});
	document.addEventListener('keydown', (e) => {
		if (e.key === 'Escape' && hl.pinned) unpin();
	});
}
