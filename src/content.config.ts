import { defineCollection } from 'astro:content';
import { file } from 'astro/loaders';
import { z } from 'astro/zod';
import { categories } from './data/categories';

const ids = categories.map((category) => category.id) as [string, ...string[]];

export const collections = {
	resources: defineCollection({
		loader: file('src/data/resources.yaml'),
		schema: ({ image }) => z.object({
			title: z.string(),
			url: z.url({ protocol: /^https?$/ }),
			category: z.enum(ids),
			/** When it was published, or last updated if the page gives no publication date. */
			date: z
				.string()
				.regex(/^\d{4}(-(0[1-9]|1[0-2]))?$/)
				.optional(),
			source: z.string().optional(),
			description: z.string(),
			/** Lists the entry under Projects instead of Resources. */
			project: z.boolean().default(false),
			/** Who a project is shared with, if anyone. */
			partner: z.string().optional(),
			/** A 16:9 picture shown beside a project. */
			image: z
				.object({
					src: image(),
					alt: z.string(),
					credit: z
						.object({ author: z.string(), url: z.url(), license: z.string(), licenseUrl: z.url() })
						.optional(),
				})
				.optional(),
		}),
	}),
};
