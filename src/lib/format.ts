export const MINUS = '−';

/** Fixed decimals, true minus sign, thousands separators. */
export function fmt(x: number | null | undefined, digits = 2): string {
	if (x === null || x === undefined || Number.isNaN(x)) return '–';
	const s = Math.abs(x).toLocaleString('en-US', {
		minimumFractionDigits: digits,
		maximumFractionDigits: digits
	});
	const zero = Number(s.replace(/,/g, '')) === 0;
	return (x < 0 && !zero ? MINUS : '') + s;
}

export function fmtSigned(x: number, digits = 2): string {
	const s = fmt(x, digits);
	return x > 0 && Number(s.replace(/,/g, '')) !== 0 ? '+' + s : s;
}

export function fmtInt(x: number | null | undefined): string {
	return x === null || x === undefined ? '–' : Math.round(x).toLocaleString('en-US');
}

/** Two-sided p-value for a normal test statistic (used only to label stars we compute). */
export function pNormal(b: number, se: number): number {
	const z = Math.abs(b / se);
	// Abramowitz-Stegun 7.1.26 erfc approximation, |error| < 1.5e-7
	const t = 1 / (1 + 0.3275911 * (z / Math.SQRT2));
	const poly =
		t *
		(0.254829592 + t * (-0.284496736 + t * (1.421413741 + t * (-1.453152027 + t * 1.061405429))));
	return poly * Math.exp(-(z * z) / 2);
}

export function stars(p: number): string {
	return p < 0.01 ? '***' : p < 0.05 ? '**' : p < 0.1 ? '*' : '';
}
