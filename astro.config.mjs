// @ts-check
import { defineConfig, fontProviders } from 'astro/config';

// https://astro.build/config
export default defineConfig({
	site: 'https://thefirstlaw.org',
	fonts: [
		{
			provider: fontProviders.local(),
			name: 'TeX Gyre Schola',
			cssVariable: '--font-text',
			// Never swaps fonts after the first paint, so the page does not shift while loading.
			display: 'optional',
			fallbacks: ['Century Schoolbook', 'Georgia', 'serif'],
			options: {
				variants: [
					{
						weight: 400,
						style: 'normal',
						src: ['./src/assets/fonts/tex-gyre-schola/texgyreschola-regular.woff2'],
					},
					{
						weight: 700,
						style: 'normal',
						src: ['./src/assets/fonts/tex-gyre-schola/texgyreschola-bold.woff2'],
					},
				],
			},
		},
		{
			provider: fontProviders.fontsource(),
			name: 'Caveat',
			cssVariable: '--font-handwriting',
			weights: [600],
			styles: ['normal'],
			subsets: ['latin'],
			fallbacks: ['cursive'],
		},
	],
});
