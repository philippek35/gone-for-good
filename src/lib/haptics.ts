// A very short vibration under the finger on phones that support it (most Android browsers).
// Silent on desktops and on iPhones, which do not expose vibration to web pages.
export function tick(ms = 7) {
	if (typeof navigator === 'undefined' || typeof navigator.vibrate !== 'function') return;
	if (!matchMedia('(pointer: coarse)').matches) return;
	try {
		navigator.vibrate(ms);
	} catch {
		// vibration blocked: nothing to do
	}
}
