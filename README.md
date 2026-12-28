# The First Law

Source for [thefirstlaw.org](https://thefirstlaw.org), a project to make sure robotics goes well for animals.

Built with [Astro](https://astro.build) and deployed to GitHub Pages on every push to `main`.

## Development

Requires Node 24 (`nvm install` picks it up from `.nvmrc`).

```sh
npm install
npm run dev      # local server at localhost:4321
npm run build    # static output in dist/
npm run preview  # serve the built site
```

## Links

The [Links workflow](.github/workflows/links.yml) checks the external links on the built page and in this README for each pull request and once a week. Some sites refuse automated visitors, so it accepts timeouts and 403, 429 and 503 responses; open those links by hand.

## Image credits

The Shared Roads photo is cropped from [Axis axis crossing the road](https://commons.wikimedia.org/wiki/File:Axis_axis_crossing_the_road.JPG) by Chinmayisk, licensed [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
