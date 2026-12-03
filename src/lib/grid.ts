// Tile positions shared by the cover map and Figure 1, and arrow-key movement between tiles.

/** [column, row] of each state's tile. */
export const GRID: Record<string, [number, number]> = {
	ME: [10, 0],
	WI: [5, 1],
	VT: [9, 1],
	NH: [10, 1],
	WA: [0, 2],
	ID: [1, 2],
	MT: [2, 2],
	ND: [3, 2],
	MN: [4, 2],
	IL: [5, 2],
	MI: [6, 2],
	NY: [8, 2],
	MA: [9, 2],
	OR: [0, 3],
	NV: [1, 3],
	WY: [2, 3],
	SD: [3, 3],
	IA: [4, 3],
	IN: [5, 3],
	OH: [6, 3],
	PA: [7, 3],
	NJ: [8, 3],
	CT: [9, 3],
	RI: [10, 3],
	CA: [0, 4],
	UT: [1, 4],
	CO: [2, 4],
	NE: [3, 4],
	MO: [4, 4],
	KY: [5, 4],
	WV: [6, 4],
	VA: [7, 4],
	MD: [8, 4],
	DE: [9, 4],
	AZ: [1, 5],
	NM: [2, 5],
	KS: [3, 5],
	AR: [4, 5],
	TN: [5, 5],
	NC: [6, 5],
	SC: [7, 5],
	DC: [8, 5],
	OK: [3, 6],
	LA: [4, 6],
	MS: [5, 6],
	AL: [6, 6],
	GA: [7, 6],
	TX: [3, 7],
	FL: [8, 7]
};

const MOVES: Record<string, [number, number]> = {
	ArrowLeft: [-1, 0],
	ArrowRight: [1, 0],
	ArrowUp: [0, -1],
	ArrowDown: [0, 1]
};

/** True for the keys that move between tiles. */
export function isMoveKey(key: string): boolean {
	return key in MOVES || key === 'Home' || key === 'End';
}

/**
 * The tile an arrow key (or Home/End) moves to from `code`.
 * `codes` lists the states in reading order (alphabetical by name) for Home and End.
 */
export function nextTile(code: string, key: string, codes: string[]): string | undefined {
	if (key === 'Home') return codes[0];
	if (key === 'End') return codes[codes.length - 1];
	const move = MOVES[key];
	if (!move) return undefined;
	const [dx, dy] = move;
	const [col, row] = GRID[code];
	return codes
		.map((c) => {
			const a = GRID[c][0] - col;
			const b = GRID[c][1] - row;
			return { code: c, ahead: dx * a + dy * b, across: Math.abs(dx * b - dy * a) };
		})
		.filter((c) => c.ahead > 0)
		.sort((a, b) => a.across - b.across || a.ahead - b.ahead)[0]?.code;
}

/** Black or white text, whichever reads better on a fill colour (WCAG relative luminance). */
export function inkOn(r: number, g: number, b: number): '#070b0e' | '#fff' {
	const lin = [r, g, b].map((v) => {
		const s = v / 255;
		return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
	});
	return lin[0] * 0.2126 + lin[1] * 0.7152 + lin[2] * 0.0722 > 0.179 ? '#070b0e' : '#fff';
}
