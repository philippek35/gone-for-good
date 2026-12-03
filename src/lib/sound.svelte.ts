// Optional interface sounds, off until the reader switches them on in the top bar.
// Everything is synthesised with the Web Audio API (no audio files): a short filtered click for
// a step or a scrub, a soft detent with a low body for a switch, two rising notes for a right
// answer, one falling note for a wrong one. `pitch` lets a chart play its data: a scrub over
// lower values sounds lower. The choice is kept in this browser only.

// `hush`: the podcast is playing, so hover and scrub clicks stay quiet over the voices.
export const sound = $state({ on: false, hush: false });

const KEY = 'gfg-sound';
let ac: AudioContext | null = null;
let burst: AudioBuffer | null = null;
let air: AudioBuffer | null = null;
let lastTick = 0;

export type SoundKind = 'tick' | 'detent' | 'toggle' | 'ok' | 'no' | 'whoosh' | 'tap';

function context(): AudioContext | null {
	if (typeof window === 'undefined') return null;
	if (!ac) {
		const Ctor =
			window.AudioContext ??
			(window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
		if (!Ctor) return null;
		ac = new Ctor();
	}
	if (ac.state === 'suspended') void ac.resume();
	return ac;
}

// when the mouse or pen last really moved; a hover sound needs a move, so content scrolling
// under a still pointer stays silent
let lastMove = -1e9;

let installed = false;
/** Read the saved choice; browsers start audio only after a press, so wake it on the first one. */
export function loadSound() {
	try {
		sound.on = localStorage.getItem(KEY) === 'on';
	} catch {
		sound.on = false;
	}
	if (installed || typeof document === 'undefined') return;
	installed = true;
	const wake = () => {
		if (sound.on) context();
	};
	document.addEventListener('pointerdown', wake, { passive: true });
	document.addEventListener('keydown', wake);
	document.addEventListener(
		'pointermove',
		(e) => {
			if (e.pointerType !== 'touch') lastMove = performance.now();
		},
		{ passive: true }
	);
}

// A scrub or hover clicks once the pointer rests on a mark, not on every mark it crosses: a quick
// sweep across the map stays quiet, a stop on one state gives one click at that state's pitch.
let pending = 0;
export function settle(kind: SoundKind = 'tick', pitch = 1, wait = 90) {
	if (!sound.on || sound.hush || typeof window === 'undefined') return;
	clearTimeout(pending);
	pending = window.setTimeout(() => play(kind, pitch), wait);
}
export function unsettle() {
	clearTimeout(pending);
}

/** Pointing at a data mark: only when the pointer itself has just moved (not the page under it). */
export function hover(kind: SoundKind = 'tick', pitch = 1) {
	if (performance.now() - lastMove > 150) return;
	settle(kind, pitch);
}

export function setSound(on: boolean) {
	sound.on = on;
	try {
		localStorage.setItem(KEY, on ? 'on' : 'off');
	} catch {
		// private mode: the choice lasts for this visit only
	}
	if (on) play('toggle');
}

export function play(kind: SoundKind = 'tick', pitch = 1) {
	if (!sound.on) return;
	const a = context();
	if (!a) return;
	const now = a.currentTime;
	// a fast scrub would otherwise rattle
	if (kind === 'tick') {
		// wall-clock time: the audio clock stands still until the first press wakes it
		const ms = performance.now();
		if (ms - lastTick < 28) return;
		lastTick = ms;
	}
	const p = Math.min(2, Math.max(0.5, pitch));
	const t = now + 0.004;
	const out = a.createGain();
	out.gain.value = 0.55;
	out.connect(a.destination);

	if (kind === 'whoosh') {
		// air moving past: soft noise through a band that rises (pitch >= 1) or falls
		if (!air) {
			air = a.createBuffer(1, Math.round(a.sampleRate * 0.5), a.sampleRate);
			const d = air.getChannelData(0);
			for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
		}
		const src = a.createBufferSource();
		src.buffer = air;
		const band = a.createBiquadFilter();
		band.type = 'bandpass';
		band.Q.value = 1.1;
		const up = pitch >= 1;
		band.frequency.setValueAtTime(up ? 380 : 1500, t);
		band.frequency.exponentialRampToValueAtTime(up ? 1500 : 380, t + 0.38);
		const g = a.createGain();
		g.gain.setValueAtTime(0.0001, t);
		g.gain.exponentialRampToValueAtTime(0.16, t + 0.15);
		g.gain.exponentialRampToValueAtTime(0.0001, t + 0.42);
		src.connect(band).connect(g).connect(out);
		src.start(t);
		src.stop(t + 0.45);
		return;
	}
	if (kind === 'tap') {
		// a small soft pluck, one per voter who changes sides
		const o = a.createOscillator();
		o.type = 'triangle';
		o.frequency.setValueAtTime(560 * p, t);
		o.frequency.exponentialRampToValueAtTime(420 * p, t + 0.06);
		const g = a.createGain();
		g.gain.setValueAtTime(0.0001, t);
		g.gain.exponentialRampToValueAtTime(0.08, t + 0.004);
		g.gain.exponentialRampToValueAtTime(0.0001, t + 0.09);
		o.connect(g).connect(out);
		o.start(t);
		o.stop(t + 0.1);
		return;
	}

	if (kind === 'tick' || kind === 'detent' || kind === 'toggle') {
		if (!burst) {
			burst = a.createBuffer(1, Math.round(a.sampleRate * 0.03), a.sampleRate);
			const d = burst.getChannelData(0);
			for (let i = 0; i < d.length; i++) {
				d[i] = (Math.random() * 2 - 1) * Math.exp(-i / (a.sampleRate * 0.0022));
			}
		}
		const src = a.createBufferSource();
		src.buffer = burst;
		const band = a.createBiquadFilter();
		band.type = 'bandpass';
		band.frequency.value = (kind === 'tick' ? 3400 : 1800) * p;
		band.Q.value = kind === 'tick' ? 5 : 2.5;
		const g = a.createGain();
		g.gain.value = kind === 'tick' ? 0.32 : 0.55;
		src.connect(band).connect(g).connect(out);
		src.start(t);
		if (kind !== 'tick') {
			// the low body of a switch settling into its notch
			const o = a.createOscillator();
			o.type = 'sine';
			o.frequency.setValueAtTime(200 * p, t);
			o.frequency.exponentialRampToValueAtTime(120 * p, t + 0.05);
			const og = a.createGain();
			og.gain.setValueAtTime(0.0001, t);
			og.gain.exponentialRampToValueAtTime(kind === 'toggle' ? 0.3 : 0.22, t + 0.004);
			og.gain.exponentialRampToValueAtTime(0.0001, t + 0.07);
			o.connect(og).connect(out);
			o.start(t);
			o.stop(t + 0.08);
		}
		return;
	}

	const notes: [number, number][] =
		kind === 'ok'
			? [
					[660, 0],
					[990, 0.075]
				]
			: [[250, 0]];
	for (const [f, dt] of notes) {
		const o = a.createOscillator();
		o.type = kind === 'ok' ? 'sine' : 'triangle';
		o.frequency.setValueAtTime(f, t + dt);
		if (kind === 'no') o.frequency.exponentialRampToValueAtTime(175, t + dt + 0.18);
		const g = a.createGain();
		g.gain.setValueAtTime(0.0001, t + dt);
		g.gain.exponentialRampToValueAtTime(kind === 'ok' ? 0.16 : 0.13, t + dt + 0.012);
		g.gain.exponentialRampToValueAtTime(0.0001, t + dt + 0.22);
		o.connect(g).connect(out);
		o.start(t + dt);
		o.stop(t + dt + 0.25);
	}
}
