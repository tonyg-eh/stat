# On request

## Fix directions

Offer more than one, with tradeoffs; the Reviewee picks. Keep every edit inside files the PR already touches. If the real fix lies elsewhere, make it a follow-up.

Write each edit as a find/replace pair under a linked `file:line`. For several edits in one file, list them bottom to top so earlier line numbers stay correct.

> Find at [`src/lib/FoundationalMapClass.svelte.ts:597-600`](../../src/lib/FoundationalMapClass.svelte.ts):
>
> ```ts
> const listingsSource = this.map.getSource('listings') as mapboxgl.GeoJSONSource;
> if (!listingsSource) {
>   return;
> }
> ```
>
> Replace with:
>
> ```ts
> ...
> ```

## Comment for the Reviewee

Draft it in chat for the Reviewer to post. Cover the Findings the Reviewer has confirmed, each with its symptom, repro and location.
