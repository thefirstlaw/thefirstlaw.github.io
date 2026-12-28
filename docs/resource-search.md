# Finding resources

How to look for new entries for `src/data/resources.yaml`.

## Search

1. **Scan papers.** Pick a start date a month or two before the last scan, since indexes lag.

   ```sh
   python3 scripts/scan.py search --since 2026-11 > candidates.tsv
   ```

   Each line has a score, date, title and link, best first. Each OpenAlex query returns its 50 best matches, so scan short periods. Papers taken to be on the site already are listed as the scan runs; check that none is a different paper with the same short name. The scan covers the full text of journal, conference and arXiv papers through [OpenAlex](https://openalex.org), and recent arXiv abstracts. Full text matters: the abstract of Fail2Drive, a driving benchmark with ten animal routes, never mentions animals. For start dates up to April 2026, the scan reports a failure if Fail2Drive doesn't turn up.

2. **Check benchmarks in full.** Titles and abstracts rarely say whether a benchmark includes animals.

   ```sh
   python3 scripts/scan.py read 2604.08535 2611.20011
   ```

   This prints the places an arXiv paper mentions common animals. Look for animals in the test cases or results; a passing mention in the introduction doesn't count. It normally stops at the reference list, so open the paper to check appendices. Don't run it during a search, because arXiv slows down parallel requests.

3. **Search the web for what papers miss:** GitHub projects, laws and standards, company policies, organizations and incidents. The [AI Incident Database](https://incidentdatabase.ai) covers incidents. Recent programs from the Animal-Computer Interaction (ACI), Human-Robot Interaction (HRI), ICRA, IROS and CoRL conferences are worth a look.

When a good resource turns up some other way, work out why the scan missed it and add a query to `scripts/scan.py`.

## Choose

- It concerns robots, drones, autonomous vehicles or other machines that act in the physical world, and what they do to animals. General AI ethics belongs only if it covers animals directly.
- Animals are affected by the machine. Leave out robots that look like animals, and animal detection with no vehicle or robot involved.
- Link to a page that anyone can open, preferring the original source. For a paper on both arXiv and a publisher's site, prefer arXiv.
- Suggest entries to the maintainer before adding them, with a line on what each says about animals.

## Add

- Read the source before describing it. Every number in a description should appear in the source.
- Use one or two plain sentences that say what it is and where animals come in.
- Date it by first publication, as `YYYY-MM`. Within a category, give every entry a date or none.
- Give papers in the research category a `source` with the authors: one name, two names, or "First et al."
- Run `npm run build`. The pull request runs the link check.
