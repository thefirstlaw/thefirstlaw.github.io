const list = [
	{
		id: 'benchmarks',
		title: 'Benchmarks and simulation',
		description: 'Tests and tools for measuring how robots and embodied AI treat animals.',
	},
	{
		id: 'research',
		title: 'Research',
		description: 'Studies of how robots affect animals, and frameworks for thinking about it.',
	},
	{
		id: 'vehicles',
		title: 'Autonomous vehicles',
		description: 'Data, incidents and campaigns on self-driving vehicles and animals.',
	},
	{
		id: 'law',
		title: 'Laws and standards',
		description: 'Rules that name animals, rules that leave them out, and proposals to change them.',
	},
	{
		id: 'organizations',
		title: 'Organizations',
		description: 'Groups working on AI, robotics and animals.',
	},
	{
		id: 'industry',
		title: 'Industry',
		description: 'What companies and developers are building and publishing.',
	},
	{
		id: 'language-models',
		title: 'Language models',
		description: 'Evaluations of how language models reason about animals. Most do not involve robots.',
	},
];

/** Categories in display order, lettered as subsections of § 2: (a), (b), and so on. */
export const categories = list.map((category, i) => ({
	...category,
	letter: String.fromCharCode(97 + i),
}));
