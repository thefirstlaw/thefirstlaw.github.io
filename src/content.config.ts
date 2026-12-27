import { defineCollection } from 'astro:content';
import { file } from 'astro/loaders';
import { z } from 'astro/zod';
import { categories } from './data/categories';

const ids = categories.map((category) => category.id) as [string, ...string[]];

export const collections = {
	resources: defineCollection({
		loader: file('src/data/resources.yaml'),
		schema: z.object({
			title: z.string(),
			url: z.url({ protocol: /^https?$/ }),
			category: z.enum(ids),
			date: z
				.string()
				.regex(/^\d{4}(-(0[1-9]|1[0-2]))?$/)
				.optional(),
			source: z.string().optional(),
			description: z.string(),
			featured: z.boolean().default(false),
			/** Lists the entry under Projects on the home page. */
			project: z.boolean().default(false),
			/** Who a project is shared with, if anyone. */
			partner: z.string().optional(),
		}),
	}),
};
