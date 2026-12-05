# PROMPTS.md — AI Usage Log

This file is the record of AI use on this codebase. At the end of every
agent session, direct the agent to write the session log with this prompt:

> Append a session log to PROMPTS.md at the repo root, under today's date,
> newest entry at the top. Record every prompt I gave you this session, in
> order, including any corrections. End the entry with a short summary:
> the outcome, any places where I deviated from a recommended answer or
> asked follow-up questions, and anything that went sideways.

Two rules:

- Entries are added only by that prompt, never unprompted.
- New entries go at the top. Never rewrite or delete an old entry — the
  log is part of your work, and an honest log of a session that went
  sideways is worth more than a tidy one.

Each entry has this shape:

    ## YYYY-MM-DD — <one-line summary>

    ### Prompts
    1. ...

    ### Summary
    - **Outcome:** what was built and what was kept
    - **Deviations:** recommendations overridden, follow-up questions asked
    - **Sideways:** failures, wrong turns, and how they were caught

## 2026-12-05 — Implemented UI improvements Phase 7: the home page's newest set

### Prompts
1. `/implement @project-two-weather-bot-32 @plans/ui-improvements.md implement phase 7`
2. "yes, go ahead with all three" (approved the three TDD behaviors: the newest-set selection rules, the home page section, and the outage path)
3. "Yes, go ahead" (approved test 1: Pocket and promo sets skipped, card count from `cardCount.total`, cached)
4. "yes, go ahead with behavior 2"
5. "Yes, go ahead" (approved test 2: the first 12 cards in number order, with card and "See all" links)
6. "yes, go ahead with behavior 3" (also approved the root `conftest.py` that blocks requests a test hasn't faked)
7. "Yes, go ahead" (approved test 3: the home page still loads during an outage, with a message and retry)
8. "yes, go ahead" (the remaining tests: caching, the sign-in redirect, and the retry fragment)
9. "It works but the UI looks bad. The cards are huge and the hint to sign in s off centered and awkawrd. Let's work on the UI"
   - Clarifying answers: the off-centered text was the welcome banner's tagline; cards should be 6 per row.
10. "Its all worse now. The card takes up the whole ppage. Try making it more like the search page"
11. "all is good"
12. Chose to add both proposed lines to CLAUDE.md and to update PROMPTS.md.

### Summary
- **Outcome:** `tcgdex.newest_set()` picks the newest set from the cached set groups, skipping the TCG Pocket series (`tcgp`) and sets named "promo". `tcgdex.set_detail()` fetches the set's release date and total card count and caches them for 24 hours. Set groups now carry each series' `id`. `/` became a public `HomeView` that shows the newest set's first 12 cards in card-number order (from the cached search by set), with card links to the card page and "See all N cards" linking to search filtered by the set. During an outage the section shows a message, a countdown, an automatic retry of the section alone, and a Retry button that sends `X-User-Retry`. The search page's countdown ticker moved to `base.html` so both pages share it. 7 new tests were added, and all 295 pass. All six acceptance criteria are ticked, and CLAUDE.md gained two lines.
- **Deviations:**
  - The first argument to `/implement` (`@project-two-weather-bot-32`) wasn't a file in this repo, so Claude used `prd/ui-improvements.md` (the plan's source PRD) instead.
  - Claude chose `cardCount.total` over `official` for "See all N cards", because search returns every card in the set, including secret rares. The user accepted it.
  - The user's 6-per-row card choice was dropped in favor of the search page's layout (4 per row) after the user asked for the home page to look more like search.
- **Sideways:**
  - **Tests calling the real API:** after the home page started calling TCGdex, four existing tests that load `/` were quietly calling the real TCGdex, and a fifth failed. A root `conftest.py` now blocks any request a test hasn't faked. The nav-count test in `collection/tests/test_wishes.py` reads the nav from the account page instead, because the home page tripped the circuit breaker before its tile wish.
  - **TDD scaffolding:** test 3 first failed on an unhandled `ProviderUnavailable` rather than an assertion. A bare `except` that only recorded the outage was added so the test failed on the missing message.
  - **Sign-in redirect test:** it first compared the whole redirect URL and failed, because Django leaves `/` unescaped in `next`. It was changed to compare the decoded `next` value instead.
  - **UI rework:** the first layout had oversized cards (4 per row at laptop width) and a centered hero whose tagline looked awkward. The second try (a 6-per-row grid and a left-aligned banner card) looked worse to the user, with a card taking the whole page. The new classes were confirmed in the built stylesheet, so a cached older stylesheet was the likely cause. The final version reuses the search page's heading style, tile markup and grid, and the user approved it after a hard refresh.

## 2026-11-17 — Implemented Phase 14: the app's own REST API

### Prompts
1. `/implement @prd/pokedex-card-collection.md @plans/pokedex-card-collection.md Implement phase 14`
2. "I approve" (approved the three TDD behaviors: create fulfills a wish and returns the full entry, PATCH quantity 0 deletes, and 503/400 for an unstored card)
3. "Yes, proceed" (approved test 1: create fulfills the matching wish and returns the documented shape)
4. "Yes, proceed" (moved on to test 2: PATCH quantity 0)
5. "go ahead" (approved test 2, with a 204 and no body)
6. "go ahead" (moved on to test 3: the error mapping)
7. "go ahead" (approved test 3)
8. "go ahead" (implement and test the rest of the phase)
9. "There is no API link, and I cannot run the curl -H command in teh terminal. It gives a Invoke-WebRequest : Cannot bind parameter 'Headers'. ..."
10. "what card id and variant should I use in step 5"
11. "Everything works, verify the acceptance criteria"
12. "Update CLAUDE.md. Then update PROMPTS.md and commit and push"

### Summary
- **Outcome:** Django REST Framework was added with Token and Session authentication, IsAuthenticated, and pagination of 24 per page. `/api/collection/` and `/api/wishlist/` support list, create, retrieve, PATCH and delete, scoped to the requesting user (404 for anyone else). Both go through `collection/services.py`:
  - `add_copy` now takes a quantity and notes.
  - `add_wish` now takes notes.
  - `update_entry` and `update_wish` are new.
  - `wish_entries(include_fulfilled=True)` lists fulfilled wishes too.

  `card_errors()` maps errors: an unknown card returns 400 on `card_id`, an unsupported variant returns 400 on `variant`, and TCGdex being down returns 503. A PATCH that sends anything besides quantity and notes (wishes: notes only) returns 400, and PUT returns 405. The Account page shows the API token, with "Open the API" and "Regenerate token" buttons, and the README has a new API section. 44 new API tests were added, and all 287 tests pass. All nine acceptance criteria are ticked, and CLAUDE.md gained four lines.
- **Deviations:**
  - The user asked a follow-up question: which card and variant to use for the wish-fulfillment check. Claude looked up a free variant (Ivysaur `sv03.5-002` reverse) in the local database.
  - Claude's own design choices were left as they were: a blank note clears it through the API, creating a duplicate wish returns the existing one with 200, and lowering quantity by PATCH does not restore a wish the way "−" does.
- **Sideways:**
  - **TDD scaffolding:** test 1 first failed with a 404 because the route had no `create` method yet. A 501 stub was added so the test failed on its assertion. Test 3 first failed on unhandled exceptions, so the API test client was set to `raise_request_exception = False` to get a real 500 assertion failure.
  - **Shell heredocs:** two Bash commands failed to parse because an apostrophe inside a heredoc broke the shell, so nothing in them ran. The files were then written with the Write and Edit tools.
  - **API link:** the API link on the Account page was only the word "API" inside a sentence, and the user couldn't find it. It became an "Open the API" button.
  - **Verification commands:** the manual steps used `curl -H`, which fails in Windows PowerShell because `curl` is `Invoke-WebRequest` there. PowerShell `Invoke-RestMethod` commands were given and added to the README.

## 2026-11-17 — Implemented UI improvements Phase 6: card page links from collection and wishlist

### Prompts
1. `/implement @prd/ui-improvements.md @plans/ui-improvements.md implement phase 6`
2. "yes, go ahead" (approved the two TDD behaviors: entry links and wish links)
3. "yes, go ahead" (approved test 1: a collection entry links its image and name to the card page)
4. "yes, go ahead" (moved on to test 2: wishes)
5. "yes, it all works" (confirmed the manual verification)
6. "No, just update prompts then commit and push"

### Summary
- **Outcome:** On collection entries and wishes, the image and name now link to the card detail page, following the search tile pattern. The image link is skipped by Tab and hidden from screen readers. Buttons, steppers and notes controls stay outside the links. `collection/tests/test_card_links.py` covers both pages and the HTMX swaps after "+" and Got it. All 243 tests pass, and all four acceptance criteria are ticked.
- **Deviations:**
  - The user declined a CLAUDE.md update.
  - The swap tests check a wish that stays on the list after Got it, so they remain valid once phase 8 removes the Got it section.
- **Sideways:**
  - The first test run used the wrong URL name (`collection:collection` instead of `collection:index`). This was a mechanical fix with no change to what the test asserts.
  - Claude wrote both TDD tests at once, then presented them one cycle at a time as the skill requires.
  - The first PROMPTS.md edit failed to match because of Windows line endings, and the phase was committed and pushed without it. The entry went in as a follow-up commit.

## 2026-11-16 — Implemented UI improvements Phase 5: card detail notes

### Prompts
1. `/implement @prd/ui-improvements.md @plans/ui-improvements.md Implement phase 5`
2. "yes, go ahead" (approved the three TDD behaviors and the `?from=card` approach)
3. "yes, go ahead" (approved test 1: the card page shows entry and wish notes with their controls)
4. "yes, go ahead" (approved test 2: saving from the card page returns just the note area)
5. "yes, go ahead" (approved test 3: without HTMX, save and delete return to the card page)
6. "proceed" (build and test the rest of the phase normally)
7. "Quick detour - can we make the card name and set name in the detail page left-aligned, similarly to the wishlist and collections pages"
8. "All pass. One quick note -- when I add a note to a card in my wishlist or collection, then click back, then click forward again, the note no longer appears"
9. "Yes, it works. Update CLAUDE.md and PROMPTS.md then commit and push"

### Summary
- **Outcome:** Each variant on the card detail page shows a "Collection note" when owned and a "Wishlist note" when wished, each with Add/Edit/Delete note (`catalog/_card_note.html`). The existing notes actions are reused: with `?from=card` they answer with just that note area (`NotesView.render_item`), and without HTMX they redirect to the card page (`NotesView.return_url`), including the no-JavaScript note form page's Cancel and Delete. A new `services.wished_entries` gives each variant row its active wish. Cancel in `_notes.html` no longer breaks on a URL that already has a query string. The card page now puts its name and set across the top of the card, above the image and variants, matching collection and wishlist cards. A new `SignedInNoStoreMiddleware` marks signed-in pages `no-store`. 13 new tests (11 in `catalog/tests/test_card_notes.py`, 2 in `catalog/tests/test_htmx_caching.py`); all 239 pass and every Phase 5 criterion is ticked. CLAUDE.md gained the two suggested rules.
- **Deviations:**
  - The card page layout change was outside Phase 5's scope and was added on request. "Left-aligned" was read as moving the header above the image, since nothing was centering the text.
  - The Back/Forward fix was also outside the phase. It was a bug the user found during manual testing.
- **Sideways:**
  - Back then Forward showed the browser's stored copy of a page from before a note was added (the same applied to "+", "−" and Remove). Signed-in pages now send `Cache-Control: no-store`. An existing assertion in `test_htmx_caching.py` that required signed-in full pages *not* to be `no-store` was removed, because the fix reverses it.
  - One follow-up test expected `&amp;cancel=1` in the Cancel URL, but the template writes a bare `&`; the expected string was corrected.
  - The first full test run went past the 2-minute tool timeout and finished in the background (227 passed).

## 2026-11-16 — Implemented UI improvements Phase 4: card detail actions

### Prompts
1. `/implement @prd/ui-improvements.md @plans/ui-improvements.md Implement phase 4`
2. "yes, go ahead" (approved the three TDD behaviors and the `?q=<name>&set=<set id>` link approach)
3. "write tests 2 and 3 with the same check" (after test 1 passed without first failing)
4. "yes, go ahead" (build the rest of the phase normally)
5. "Manual verification passes. Really quickly, let's update the UI for cards in our collection and on our wishlist so they mirror the way cards appear in the card detail page. I think that UI looks more polished."
6. "This looks better. The only thing is that the  photo should either be centered in the tile or resized to match the tile's height"
7. "Make sure to center the card vertically on the wishlist as well. Also, on the collection and wishlist page, can we have the title and set for the card left aligned? I think that might look better."
8. "I like this better, but I actually don't like the vertical centering on the image. Is there any way we can make the image the same size as the details box?"
   - Answer to the follow-up question: **Top-align, box matches** (recommended)
9. "yes, go ahead with the acceptance criteria"
10. "add only the second rule then proceed" (CLAUDE.md)
11. "yes, update PROMPTS.md then commit and push"

### Summary
- **Outcome:** Each variant on the card detail page now shows Add to collection or a "− N owned +" stepper, and "On your wishlist" or Add to wishlist. New POST URLs `catalog:card_add`, `card_remove` and `card_wish` reuse the search tile actions and shared services. They swap only the new variants section (`catalog/_card_variants.html`), which is drawn from the stored Card, and update the nav wish count out of band. "View in my collection" and "View on my wishlist" appear only when the user has a matching entry, and link to those pages filtered by `q` (card name) and `set`. An unsupported variant shows its error above the rows. An outage shows the message with a Retry that repeats the action as a user retry. There is no automatic retry, so nothing is added without a click. Tile Add and Add to wishlist now pass `probe` on a user retry. 11 new tests in `catalog/tests/test_card_actions.py`; all 226 tests pass and every Phase 4 criterion is ticked. Collection and wishlist cards were restyled to match the detail page, with a shared colored badge (`includes/variant_badge.html`), the title and set across the top, and the image beside a bordered details box. CLAUDE.md gained one line on the card page's filtered links.
- **Deviations:**
  - The collection and wishlist restyle was outside Phase 4's scope and was added on request. It took three rounds: image vertically centered, then the title moved above the image row, then the image top-aligned with the box stretched to at least the image's height.
  - Only one of the two suggested CLAUDE.md rules was added.
- **Sideways:**
  - All three TDD tests passed on their first real run, because the scaffolding (reused tile actions, the variant-rows helper and the section template) already implemented them. None was ever RED. Each was instead checked by temporarily breaking the code (wished status always false, wishes from every user, links always shown), confirming the test failed, then restoring it.
  - Test 1 first failed only on a wrongly guessed notice text, fixed to match the existing shared notice. Two later tests failed because messages from the view are HTML-escaped (`doesn&#x27;t`); they now unescape before matching.
  - A long Bash heredoc for the restyle failed with an unexpected-EOF error and wrote nothing; the script was saved to the scratchpad and run from there.
  - Making the image exactly as tall as the details box isn't reliably possible in CSS, since the image's width would depend on the box's height. The user picked a top-aligned image with the box stretched to match instead.

## 2026-11-16 — Implemented UI improvements Phase 3: card detail page

### Prompts
1. `/implement @prd/ui-improvements.md @plans/ui-improvements.md Implement phase 3`
2. "I do not want to display any errors, only friendly user messages" (reply to the three proposed TDD behaviors; taken as approval with the not-found page reworded)
3. "go ahead" (approved the cycle 1 test: the page shows the card and every variant's price and date)
4. "go ahead" (moved on to cycle 2)
5. "go ahead" (approved the cycle 2 test: a stored card is shown during an outage)
6. "go ahead" (moved on to cycle 3)
7. "yes" (approved the cycle 3 test: an unknown card gets a friendly not-found page)
8. "go ahead" (build the rest of the phase normally)
9. "manual verification passed, but the card detail page looks ood. It should mirror what the card looks like on the collection page with the card displayed on the left. The card name should be at the top, followed by the set and rarity, the price, total value of the card if it is in your collection, your notes, and the number of cards owned"
10. "This is an improvement, but the spacing looks very awkward. Try making the font bigger and spacing elements out more so they are not bunched together. Also try giving the variant badge a color."
11. "Let'd do a different badge color for each variant. You can choose the colors. Put more space between the total value, the note, and the number of cards owned."
12. "That looks a lot better. One issue I did notice -- after clicking a card detail page and going back, the search page does not load up correctly. The stylizing is gone, and all of the cards are in a big vertical list"
13. "that fixed it, go ahead and verify the acceptance criteria"
14. "both" (add both suggested lines to CLAUDE.md)
15. "yes, update PROMPTS then commit and push"

### Summary
- **Outcome:** Added the card detail page at `/card/<card_id>/` (`catalog:card_detail`). It shows a large image, the name, set, rarity and number, and one box per variant with a colored badge, the price and its "as of" date. For variants the user owns, it also shows the total value, the collection note and the owned count, all read-only for now. When TCGdex is down, a stored card is shown from the database with a note that prices may be out of date. A card that isn't stored shows a friendly message with a countdown, an automatic retry and a Retry button. An unknown card ID shows a friendly "We couldn't find that card" page that still returns HTTP 404. Search tile images and names now link to the page as full page loads. The helper for a price's "as of" date became public (`services.price_time`), `Card.as_detail()` now includes each variant's price date, and a new `services.owned_entries()` was added. Three behaviors were built test-first. All 215 tests pass, and every Phase 3 criterion is ticked. CLAUDE.md gained two lines: one on the HTMX caching middleware and one on the detail page's fallback to the stored card.
- **Deviations:**
  - The user asked for friendly messages only, with no error pages. The not-found case became a styled page that keeps the 404 status behind the scenes.
  - The user rejected the first layout and asked for one that mirrors a collection entry. It now shows owned count, total value and notes read-only, ahead of Phases 4 and 5, which add the buttons and note editing.
  - Two more rounds of visual changes followed: bigger text, more spacing, a separate badge color for each variant (Claude chose the colors), and more space between Total Value, the note and the owned count.
- **Sideways:**
  - Two TDD tests first failed on uncaught exceptions rather than assertions. Minimal scaffolding was added before they counted as RED.
  - Python edit scripts used Windows' default cp1252 encoding, which corrupted `…` in the two new templates and broke every page test. This was caught by the test run and repaired byte-safe. After that, all edits passed `encoding="utf-8"`.
  - A string replacement matched more than one `{% endif %}` and duplicated the outage block in the template. It was spotted on review and the partial was rewritten cleanly.
  - The user found that pressing Back from a card page showed the search page unstyled, as a vertical list. The cause was that the browser reused the cached HTMX fragment for the search URL. This is fixed by `pokedex/middleware.py`, which adds `Vary: HX-Request` and never caches fragments, with a regression test (`catalog/tests/test_htmx_caching.py`). The user confirmed the fix.

## 2026-11-16 — Implemented UI improvements Phase 2: typeable Set and Rarity filters

### Prompts
1. `/implement @prd/ui-improvements.md @plans/ui-improvements.md Implement phase 2`
2. "yes, go ahead" (approved building without TDD cycles, and the combobox design)
3. "yes, all steps worked" (confirmed the manual verification)
4. "Skip claude, update PROMPTS" (no CLAUDE.md change; asked for this log)

### Summary
- **Outcome:** Added `static/js/combobox.js`, a dependency-free script that turns any
  `<select data-combobox>` into a typeable combobox (ARIA combobox/listbox pattern,
  case-insensitive contains match, series headings kept as group labels, "Any set"/"Any
  rarity" always present). The real select stays hidden in the form and is what gets
  submitted, so URLs and server code are unchanged; without JavaScript the plain select
  shows. It re-initializes on HTMX swaps and history restores. Applied to Set and Rarity on
  the search, collection and wishlist pages; Variant and Sort stay plain. Tailwind now
  scans `static/js`. Added one markup test per page. All 7 acceptance criteria ticked
  (204 tests passing).
- **Deviations:** The TDD step found no candidates: the behavior is all client-side and the
  project has no JavaScript test runner, so verification was manual plus markup tests. The
  user approved that. The suggested CLAUDE.md line was declined.
- **Sideways:** Text appended to the test files from the shell had LF line endings, so
  the formatter flagged one file; `ruff format` fixed it.

## 2026-11-16 — Implemented UI improvements Phase 1: search auto-retry

### Prompts
1. `/implement @prd/ui-improvements.md @plans/ui-improvements.md Implement phase 1`
2. "yes, go ahead with both" (approved the two TDD behaviors)
3. "yes" (approved behavior 1's test)
4. "Yes" (go on to behavior 2)
5. "yes" (approved behavior 2's test)
6. "yes" (continue with the countdown script, full suite, linter and formatter)
7. "yes, all steps worked" (confirmed the manual verification)
8. "yes, add that line" (approved the CLAUDE.md line)
9. "yes, update PROMPTS.md, then commit and push. Please also add a note that I forgot to add the UI-Improvements Grill-Me Session to PROMPTS.md when you update that file."

### Summary
- **Outcome:** A failed search, or failed Set/Rarity lists, now shows a "Trying again in Ns…" countdown next to Retry. At zero, a hidden HTMX element in the search panel re-sends the form as it currently stands, plus the failed page number. It sends no user-retry header and replaces the history entry instead of adding one. The search page's countdown script now also counts these down. Two TDD tests were added in `catalog/tests/test_search_view.py`, one per behavior. The full suite (201 tests), Ruff lint and Ruff format pass. All seven manual checks passed, and all seven acceptance criteria are ticked in the plan. `CLAUDE.md` gained one line about the automatic search retry.
- **Deviations:** Every recommendation was accepted, with no follow-up questions.
- **Sideways:**
  - `catalog/views.py` already had uncommitted work for this phase (`add_retry_context`) from before the session. It was kept as it was and built on.
  - Behavior 1's first RED run failed with a `ValueError` from list unpacking, not an assertion. It was changed to an explicit length assertion before asking for approval.
  - Behavior 2's RED test failed only on the countdown text, because behavior 1's retry element already covered failed filter lists.
  - Ruff format flagged the new tests (written through a shell heredoc), and `ruff format` fixed them.
  - The user forgot to log the UI-improvements grill-me session, which produced `prd/ui-improvements.md` and `plans/ui-improvements.md`, in PROMPTS.md. That session has no entry here.

## 2026-11-16 — Implemented Phase 13: price refresh

### Prompts
1. `/implement @prd/pokedex-card-collection.md @plans/pokedex-card-collection.md Implement phase 13`
2. "yes, go ahead with all three" (approved the three TDD behaviors)
3. "yes, make it pass" (approved behavior 1's test)
4. "yes, go on to behavior 2"
5. "yes, make it pass" (approved behavior 2's test)
6. "yes, go on to behavior 3"
7. "yes, make it pass" (approved behavior 3's test)
8. "yes, go ahead with the rest of the phase"
9. "manual verification passed, go ahead"
10. "yes to both" (update CLAUDE.md and PROMPTS.md)

### Summary
- **Outcome:** When a search tile loads details for a stored card, its stored card data,
  variant prices and "as of" dates are updated in the same step. The collection page got a
  Refresh prices button that refreshes one distinct owned card per HTMX request, skipping the
  24-hour card cache, and shows "Refreshing N of M…"; at the end it swaps in the new value
  summary and the entries on screen with their new prices. If TCGdex fails partway, the refresh
  stops with "Refreshed X of M cards…" and a Try again button (a user retry from the failed
  card), and the cards not reached keep their prices. When TCGplayer sends no price date, the
  "as of" date is when the card was fetched, so cached details don't move it to today. Three
  behaviors were built test-first; 199 tests pass.
- **Deviations:** None. Every proposed behavior, test and next step was accepted as offered.
- **Sideways:**
  - Behavior 2 first failed with NoReverseMatch, not an assertion; a stub URL and empty view were
    added so it failed on the missing progress text.
  - Behavior 3 first crashed with an uncaught `ProviderUnavailable`; the test client was set not to
    re-raise server errors so it failed on the 500 status instead.
  - The outage message wrapped across a template line, so the test's text check failed once until
    the sentence was put on one line.
  - Known limitation: an inline note edit that is open when a refresh finishes is redrawn and its
    unsaved text is lost.

## 2026-11-16 — Implemented Phase 12: notes

### Prompts
1. `/implement @prd/pokedex-card-collection.md @plans/pokedex-card-collection.md Implement phase 12`
2. "You should not be able to save a blank note. It needs context or can be deleted" (correction
   to the proposed TDD behavior 2, which had treated saving a blank note as clearing it)
3. "yes go ahead" (approved the revised three TDD behaviors)
4. "yes go ahead" (approved behavior 1's test)
5. "yes go ahead" (move on to behavior 2)
6. "Yes" (approved behavior 2's test)
7. "yes go ahead" (move on to behavior 3)
8. "This is not a real TDD test, so I don't want to treat it as such. If there is another true
   TDD test we can run, let's do that. If not, proceed with the phase"
9. "When we click edit note, can the delete button be an option under the text box as well?"
10. "Manual verification passed"
11. "yes to both" (update CLAUDE.md and PROMPTS.md)

### Summary
- **Outcome:** Collection entries and wishes (active and fulfilled) got Add note, Edit note and
  Delete note. The note form opens in place through HTMX, with Save, Cancel and (when a note
  exists) Delete note under the text box; without HTMX the same URL is a full page. A shared
  `NotesForm` rejects notes over 500 characters ("Notes can be at most 500 characters; this one
  has N.") and blank or whitespace-only notes ("Write a note, or use Delete note to remove it.").
  Notes are escaped plain text, and other users' items return 404. Two behaviors were built
  test-first; 188 tests pass.
- **Deviations:** The user overrode the proposed behavior that saving an empty note clears it:
  blank saves are rejected and clearing is its own Delete note action. The user rejected
  behavior 3 (owner-only 404) as a TDD test because it passed on first run, and it was kept as
  an ordinary regression test; no other true TDD candidate was left. The user asked for Delete
  note inside the edit form as well.
- **Sideways:**
  - The first form draft was a ModelForm that swapped its `_meta.model` per instance, which would
    have changed the class for every request; it was replaced with a plain Form before any test
    ran.
  - Behavior 3 went green immediately because the scaffolding already scoped lookups to the user.
    A temporary unscoped lookup made it fail (200 instead of 404) to show the test could catch a
    leak, and the views were restored.
  - When Delete note was added to the edit form, a new test check was placed after the delete
    and failed; it was moved to run after the save.

## 2026-11-16 — Implemented Phase 11: wishlist search, filter, sort and pagination

### Prompts
1. `/implement @prd/pokedex-card-collection.md @plans/pokedex-card-collection.md Implement phase 11`
2. "yes, go ahead with both" (approved the two TDD behaviors: price sort puts unpriced wishes
   last, and filter options come only from the user's own wishes)
3. "Yes" (approved behavior 1's test)
4. "yes" (move on to behavior 2)
5. "Any fulfilled but not dismissed cards should not be sorted."
6. "A" (fulfilled wishes are filtered but not sorted, so their values count toward the
   dropdowns; approved behavior 2's test as written)
7. "Proceed" (build the rest of the phase)
8. "verified, all steps work"
9. "Yes, update CLAUDE.md and PROMPTS.md"

### Summary
- **Outcome:** The wishlist page got the collection's controls: a name/notes search, set, rarity
  and variant dropdowns drawn from the user's own wishes, a sort by date added, name or price
  (unpriced last), and 24-per-page numbered pagination that keeps the query string. Search and
  filters also narrow the Got it section, which always stays most recently fulfilled first. Got
  it, Keep and OK read the page's URL so the redrawn list keeps its filters, sort and page. The
  collection's filter, sort and dropdown code became shared helpers in the services module. Two
  behaviors were built test-first; 177 tests pass.
- **Deviations:** none from the recommendations. The user added that fulfilled wishes must not
  be sorted, and when asked whether that also meant unfiltered, chose filtered but not sorted.
- **Sideways:** one Phase 10 test failed after the wish count line was split across template
  lines; the template was put back on one line instead of changing the test.

## 2026-11-16 — Implemented Phase 10: wish fulfillment

### Prompts
1. `/implement @prd/pokedex-card-collection.md @plans/pokedex-card-collection.md Implement phase 10`
2. "Yes" (approved the three TDD behaviors and the two decisions: Undo re-fulfills a wish that
   "−" restored, and a restore never makes a second active wish)
3. "Yes" (approved behavior 1's test)
4. "Yes" (move on to behavior 2)
5. "Yes" (approved behavior 2's test)
6. "Yes" (move on to behavior 3)
7. "Yes" (approved behavior 3's test)
8. "Yes" (build the rest of the phase)
9. "When I click view on wishlist, the wishlist partially opens up on the card I just added and
   stays on the search cards screen. refreshing the page pulls up the wishlist, though. How do we
   fix this?"
10. "When I press the button to keep the card on my wishlist, the card stays under the got it
    section and still shows the message instructing the user to keep wishing or press got it. If I
    select keep it on my wishlist, the card should just go back in the list"
11. "yes, make Got it and OK reload the lists too"
12. "everything works, check the acceptance criteria"
13. "Remove the note. Update CLAUDE.md with your suggestions"
14. "yes, update PROMPTS.md then commit and push"

### Summary
- **Outcome:** `add_copy` fulfills the active wish for the exact variant and links it to the
  OwnedCard; "−" restores the most recently fulfilled wish (also on the last copy); Keep reopens a
  fulfilled wish, OK deletes it, Got it adds a copy through the same logic. Collection Undo
  fulfills a restored wish again. The wishlist shows a crossed-out Got it section, the nav has a
  fulfilled-wish badge, and tile and collection notices link to the wishlist. Three behaviors were
  built test-first (exact-variant fulfillment, restore on "−", Keep/OK); 169 tests pass.
- **Deviations:** none from the recommendations. The user asked for Got it, Keep and OK to move
  the wish between sections live instead of re-rendering it in place, and the open-question note
  in the plan was removed once Undo was decided.
- **Sideways:** "View on wishlist" swapped the wishlist page into the tile because the search
  page's boosted wrapper captured the link (the Phase 9 "On your wishlist" badge had the same
  bug); fixed with `hx-boost="false"` on the tile. Keep first left the wish under Got it, which
  the user caught in manual testing. Behavior 3's first run failed with an AttributeError, not an
  assertion, so stubs were added to get a real RED. A Phase 9 test that asserted fulfilled wishes
  were hidden was updated for the new behavior. A shell heredoc failed on quoting, so edit scripts
  were moved to the scratchpad.

## 2026-11-15 — Implemented Phase 9: wishlist basics (and dropped "Any variant" wishes)

### Prompts
1. `/implement @prd/pokedex-card-collection.md @plans/pokedex-card-collection.md Implement phase 9`
2. "yes, approved" (approved the three TDD behaviors, including the one-active-wish-per-variant
   rule)
3. "Yes" (approved behavior 1's test)
4. "yes, go ahead" (move on to behavior 2)
5. "Since this never ran a real red, is there another TDD test we can run instead?"
6. "yes, swap it in" (replaced behavior 2 with the nav's active wish count)
7. "yes, go ahead" (approved the nav count test)
8. "yes, go ahead" (move on to behavior 3)
9. "yes, go ahead" (approved behavior 3's test)
10. "yes, go ahead" (build the rest of the phase)
11. "the seed did not work"
12. "all passes. One note - the wish for any variant button is awkward and the words are cut off.
    What other style choices do we have?"
13. (Rejected the multiple-choice question to clarify first.)
14. `/prototype prototype the ui for these options`
15. "I like C, but I honestly don't like the wish for any variant feature. I say we make it so that
    the user has to choose their variant just like for the collection."
16. "yes, go ahead with all of it"
17. "Everything works. One note - when you remove a wish from your list, there should be an undo
    button"
18. "Yes, it works"
19. "Update CLAUDE.md with these"
20. "Yes" (write this log, then commit and push)

### Summary
- **Outcome:** Wish model (one CardVariant per wish, one active wish per user and variant enforced
  in the database), wish services, a full-width "♡ Add to wishlist" button and "On your wishlist"
  badge on search tiles, a `/wishlist/` page that works offline with Remove and Undo, an active
  wish count in the nav that updates out of band, and demo wishes in `seed_demo`. All six phase 9
  criteria ticked; 158 tests pass. Prototype `prototypes/tile-wish-buttons.html` records the
  button decision.
- **Deviations:** The user asked for a replacement TDD behavior when the duplicate-wish test passed
  on its first run; the nav wish count took its place and the duplicate test stayed as a regular
  test. The user chose option C of four button layouts but without its "any variant" link, and
  then dropped "Any variant" wishes altogether: PRD stories 33 and 38 were marked removed, stories
  54 and 90 and the related decisions were updated, and phases 9, 10, 11 and 14 of the plan were
  reworded. Approved TDD test 1's assertions changed with that scope change. The user also asked
  for Undo on wish removal, which follows the collection's session-based Undo.
- **Sideways:** The duplicate-wish test never went red, because behavior 1's `get_or_create`
  already covered it (shown by temporarily breaking the code). `seed_demo` failed with "no such
  table: collection_wish" because the new migration was never applied to the dev database; the
  tests use their own database, so they missed it. The seed message also said "1 wishes". The
  multiple-choice question about button layouts was rejected so the user could clarify. A long
  inline edit script failed to parse in the shell and was rerun from a scratch file. Two
  assertions failed on HTML-escaped apostrophes. A full test run passed the 2-minute shell limit
  and finished in the background.

## 2026-11-15 — Implemented Phase 8: collection search, filter, sort and pagination

### Prompts
1. `/implement @prd/pokedex-card-collection.md @plans/pokedex-card-collection.md Implement phase 8`
2. "yes, go ahead" (approved the three TDD behaviors: name/notes search, unpriced entries last
   for price and value sorts, filter options from the user's own rows)
3. "proceed" (approved behavior 1's test)
4. "Yes" (move on to behavior 2)
5. "Yes" (approved behavior 2's test)
6. "Yes" (move on to behavior 3)
7. "Make it pass" (approved behavior 3's test)
8. "Yes, continue with the rest of the phase"
9. "Can we seed the database with demo data and user credentials so that it is easier to test these features?"
10. "Everything works. One question -- if card quantity is changed, can we reload the page immediately to update its place in the sort?"
11. "Go with option 1, the Re-sort prompt"
12. "This does work, but if you are further down on the page, you don't notice the banner. Is there a fix for this? Also quick side note, please store the demo credentials somewhere in our codebase so I can access them later"
13. "It works now, verify the acceptance criteria"
14. "Update CLAUDE.md with both. Add the session to PROMPTS.md. Then commit and push"

### Summary
- **Outcome:** The collection page got a name/notes search, set, rarity and variant dropdowns
  drawn only from the user's own rows, and a sort dropdown (name, price, value, quantity, date
  added, both directions, unpriced last for price and value). It pages at 24 entries with
  numbered links that keep the query string, and it says "No entries match these filters"
  rather than calling a filtered collection empty. The filtering and sorting live in
  `services.collection_entries()` and `services.collection_filter_options()`, so the API can
  reuse them in phase 14. Added a `seed_demo` command (users `demo` and `misty`, password
  `pokedex-demo`, DEBUG only, no TCGdex calls), documented in the README. Added a Re-sort toast
  that appears when "+", "−" or Undo moves an entry in a quantity or value sort. 146 tests pass;
  all five acceptance criteria were ticked. Two lines were added to CLAUDE.md.
- **Deviations:**
  - The user asked for demo seed data, which wasn't part of the phase.
  - The user asked for an immediate re-sort after quantity changes. Claude warned that live
    reordering would move cards under the cursor and recommended a Re-sort prompt instead
    (option 1 of 3); the user took the recommendation.
  - The user found the prompt easy to miss when scrolled down, so it became a toast pinned to
    the bottom of the screen.
- **Sideways:**
  - Behavior 2's first RED was too weak: two of the four sort cases passed by coincidence
    because creation order matched the expected order. The setup was reordered so all four
    failed on assertions before the fix.
  - The first Re-sort test had a wrong expectation: tied quantities sort newest first, so the
    newer card moved ahead on the first "+". The test's starting quantity was corrected.
  - One seed test assertion (a stale user instance failing the password check) was wrong and
    was removed before it ran.
  - In the manual check steps, Claude's first instructions for the Re-sort banner were muddled
    about when Psyduck would pass Magikarp.

## 2026-11-15 — Implemented Phase 7: collection page, stepper and collection value

### Prompts
1. `/implement @prd/pokedex-card-collection.md @plans/pokedex-card-collection.md Implement phase 7`
2. "Yes" (approved the three TDD behaviors: value aggregate, 404 for others' entries, offline page)
3. "Yes" (approved behavior 1's test: the value total skips unpriced entries and counts them)
4. "Yes" (move on to behavior 2)
5. "Yes" (approved behavior 2's test: actions on another user's entry return 404)
6. "Continue" (move on to behavior 3)
7. "Since this did not truly run as red, is there another TDD test we could run?"
8. "Yes, go ahead with your suggestion"
9. "Yes, it behaves as expected, except the value on each card is listed as a float with a lot of decimal places instead of formatted as currency. I also want this to read "Value of cards owned:" instead of just value. Additionally, when a card is removed from your collection with the "-" or remove button, I want there to be an "undo" option that appears."
10. "Actually, can we make it read "Total Value:". Also, I want the placeholder card to be the same size as the other cards on this page."
    - Clarifying question answered: the placeholder meant was the **missing-image box**, not the "Removed…" box.
11. "Yes, it looks great"
12. "Add both, then update PROMPTS.md"

### Summary
- **Outcome:** Built the `/collection/` page from local data only: one entry per OwnedCard,
  newest first, with image, name, set, rarity, variant, price with its "as of" date or
  "No price", per-entry "Total Value:" and notes. Each entry has a "− N owned +" stepper, a
  Remove button and, after "−" or Remove, an Undo that puts the copies back (a deleted entry
  returns with its notes and original date). A summary shows the collection value (database
  aggregate, rounded to cents), "N cards have no price" and the oldest "as of" date, and it
  updates out of band after every action. Every entry action is scoped to the user (404 for
  others). Added `collection_entries`, `collection_value`, `delete_entry`, `removal_record`
  and `undo_removal` to the services module. 131 tests pass. Two lines were added to CLAUDE.md:
  unrounded SQLite decimals, and Undo records kept in the session.
- **Deviations:**
  - The user asked whether another TDD test could get a true RED for behavior 3. Claude said no,
    since the whole phase was already built, and recommended keeping it as a regression test
    plus adding normal stepper/Remove tests; the user accepted.
  - After manual verification the user asked for currency formatting, a "Value of cards owned:"
    label (then changed to "Total Value:"), an Undo option that the PRD had dropped in favour of
    the stepper, and a same-size missing-image placeholder. Claude asked which placeholder was
    meant.
- **Sideways:**
  - Behavior 3 (offline page) never ran red: the page was fully built while making behavior 2
    pass. It was checked by temporarily restoring the old placeholder template, which failed
    with a ValueError rather than an assertion.
  - The new stepper tests caught a crash: `{{ notice|default:error }}` raised when `error` was
    missing, so deleting the last copy or pressing Remove failed. Fixed before manual testing.
  - Per-entry values showed as long floats because SQLite returns calculated decimals unrounded;
    the earlier tests had only checked the total.
  - The missing-image box was taller than real images because DaisyUI's `card-side` sets
    `height: 100%` on figure children, overriding the 63:88 aspect ratio. Fixed with `h-auto`.
  - Open question for phase 10: whether Undo should re-fulfill a wish that "−" restored.

## 2026-11-15 — Implemented Phase 6: add to collection and the stepper

### Prompts
1. `/implement @prd/pokedex-card-collection.md @plans/pokedex-card-collection.md Implement phase 6`
2. "I like this except for cards where certain variants are not available, I don't think they should even be an option in the dropdown menu. Can we make that happen?"
3. "Go ahead with the TDD cycle"
4. "Go ahead" (approved behavior 1's test: first add stores the card, second add increments)
5. "Go to cycle 2"
6. "Yes" (approved behavior 2's test: unsupported variant is rejected)
7. "Yes, proceed" (move on to cycle 3)
8. "Yes" (approved behavior 3's test: the last "−" deletes the entry but keeps the card)
9. "Yes, go ahead" (build the rest of the phase)
10. "Can you create the superuser and give me the credentials? If not, walk me through the steps."
11. "Manual verification passed, everything works. The only thing is that card prices are not shown in the admin page."
12. "Update CLAUDE.md as suggested. Please also list the admin credentials somewhere so I can easily access them when I need to. After that, ask me if I want to update PROMPTS.md"
13. "Yes, update PROMPTS.md then commit and push"

### Summary
- **Outcome:** Added the Card, CardVariant and OwnedCard models; `collection/services.py` with
  `add_copy` (fetches and stores the card if new, rejects unsupported variants), `remove_copy`
  (deletes the entry at zero, keeps the Card) and `owned_quantities`; tile Add button,
  "− N owned +" stepper, "You own: …" summary and confirmation, via new add/remove POST views
  that redraw the tile from the stored Card so they work while TCGdex is down. Three behaviors
  were built test-first; 114 tests pass. Admin registration with price columns, a local
  superuser (login kept in the git-ignored `.env`), and a CLAUDE.md line about tiles being drawn
  from the stored Card after an action.
- **Deviations:** Asked to hide variants a card doesn't come in from the dropdown; this already
  happened since phase 5 (only true TCGdex flags are listed), so no change was made, and keeping
  unpriced variants (shown as "No price") was recommended. Asked for the superuser to be created
  and its credentials recorded somewhere easy to find.
- **Sideways:** The first runs of TDD tests 1 and 2 failed with exceptions (`DoesNotExist`, then
  a NOT NULL `IntegrityError`) instead of assertions, so the test lookup and a stub guard were
  adjusted to get a true RED. Prices were stored but not visible on the admin list pages until
  price columns were added; a first check of those pages returned 400 because the script's test
  client used a hostname not in `ALLOWED_HOSTS`, not because of the app.

## 2026-11-15 — Implemented Phase 5: lazy tile details

### Prompts
1. `/implement @prd/pokedex-card-collection.md @plans/pokedex-card-collection.md Implement phase 5`
2. "yes, approved" (approved the three TDD behaviors)
3. "Yes" (behavior 1: variant-flag mapping)
4. "Is there a chance we are going to run into a card with no variants? If so, can we make it so that the variant defaults to normal? I do not want users to run into any erros."
5. "yes, approved" (behavior 2: price extraction)
6. "Yes, move on" (move on to behavior 3)
7. `/prototype` can you please prototype the ui? I am curios to see what each card showing its own retry will look like to the user and what other options we have
8. "I like option C, but I think it would be good if we also added a banner at the top similarly to option B."
9. "yes, approved" (revised behavior 3 test for option D)
10. "In f, why does try now fail if the countdown is still running? Isn't that pretty inconvenient to the user?"
11. "yes, go ahead with the bypass and make the other changes you suggested"
12. "Yes" (approved the user-retry tests)
13. "yes, everything checks out. Can we make it so that the retry button also loads the real card images as well rather than the placeholder images if the request is successful?"
14. "The real images did not come back"
15. "No, they did not"
16. "Yes" (the real images come back)
17. "Add it to CLAUDE.md"
18. "Yes, update PROMPTS.md then commit and push"

### Summary
- **Outcome:**
  - The new `tcgdex.card_detail(card_id)` returns a card's set, rarity, image and variants, cached for 24 hours. Variants follow TCGdex's flags in a fixed order (Normal, Reverse holo, Holo, 1st Edition, W Promo). A card with no flags, `null` flags or all flags false gets Normal instead of an error.
  - Each variant gets its TCGplayer `marketPrice` as a `Decimal` (built from the number's string form, rounded to cents) or `None` for "No price". Live checks showed the price keys vary, so each variant tries several: Normal tries `normal` then `unlimited`; Holo tries `holofoil` then `unlimited-holofoil`; 1st Edition tries `1st-edition-holofoil` then `1st-edition`; W Promo has none.
  - Each search tile's lower half loads from `/search/card/<id>/` through HTMX: set · rarity, a variant dropdown (disabled when the card has one variant) and the price. Changing the variant reloads that half.
  - Failed tiles follow prototype option D (`prototypes/tile-failure-retry.html`): "Details unavailable", a live countdown to when the circuit breaker closes, an automatic retry spread by 0–3 s, and a "Try now" link. A banner above the grid counts the failed tiles and offers "Retry all now".
  - The breaker flag now stores its expiry time (`outage_seconds_left()`). Retries the user asks for (`X-User-Retry: 1` → `probe=True`) send one real request even while the breaker is open, and clear it if they work. This applies to the search Retry, the filter Retry, "Try now" and "Retry all now" (which checks with one tile first). A successful "Try now" sends `HX-Trigger: tcgdex-back`, so the other failed tiles retry too. The PRD, the plan and CLAUDE.md were updated to match.
  - Card images that failed are marked and retried by a script in `base.html` when the browser comes back online, after a Back-button restore, and after a tile's details load. They load eagerly, because browsers never load a hidden lazy image.
  - TDD covered variant mapping (plus the Normal default), price extraction and per-tile failure, and the breaker bypass was also written test-first. Normal tests cover the tile view, caching, unknown cards, sign-in, the search wiring and the image markup. 99 tests pass; Ruff is clean.
  - All six Phase 5 acceptance criteria are ticked in the plan, backed by tests and the user's manual checks.
- **Deviations:**
  - The user asked for a Normal default for cards without variant flags, which wasn't in the plan.
  - Instead of approving the per-tile Retry test, the user asked for a UI prototype, then picked a combination of options C and B (option D) rather than Claude's suggested A-plus-B hybrid. The behavior 3 test was rewritten and re-approved.
  - The user questioned why "Try now" failed while the breaker was open. That led to the user-retry bypass, which changes the PRD's "every call fails immediately" rule to "automatic calls".
  - The user asked for real images to come back after a successful retry, which was added to this phase.
- **Sideways:**
  - The first behavior 3 test assumed one failed tile wouldn't affect the others. Claude pointed out that the breaker makes every tile not yet fetched fail fast for 60 s, and the test was written around that.
  - The user's manual check showed "Try now" was useless during the countdown: the breaker refused every call, including the one the user asked for.
  - The `advance_clock` test fixture moved only the clock the DB cache uses to read expiry times, not the one it uses to write them (`time.time()`), so a flag set "in the future" looked expired. The fixture now moves both, plus the client's clock.
  - Full test runs seemed to hang. Claude found that untouched account tests stalled too and the machine had slowed down for a few minutes. Two copies of the dev server were also running. A later run took the usual 40 s.
  - One new test used `responses.replace` on a URL that wasn't registered. It was fixed to register the URL directly.
  - Bringing images back took three tries. The first fix reset `src`, but a hidden lazy image never loads. The second added `loading="eager"`, but still only ran when a tile's details had to be retried, and page 3's details were already cached. Claude then reproduced it in headless Edge (offline, then online), which confirmed the eager reload works and that the `online` event alone restores the images, before asking the user to re-test.

## 2026-11-15 — Implemented Phase 4: set and rarity filters

### Prompts
1. `/implement @prd/pokedex-card-collection.md @plans/pokedex-card-collection.md Implement phase 4`
2. "Yes" (approved the three TDD behaviors)
3. "Yes" (behavior 1: set and rarity filters are exact, and each combination is cached separately)
4. "Yes" (move on to behavior 2)
5. "Yes" (behavior 2: set options grouped by series, newest first, and cached)
6. "Yes" (move on to behavior 3)
7. "Yes" (behavior 3: the dropdowns show the unavailable message when their options can't load)
8. "Yes" (all manual verification steps check out)
9. "Yes to all" (add the `eq:` note to CLAUDE.md, correct the PRD, update PROMPTS.md)

### Summary
- **Outcome:**
  - `search_cards(name, set_id, rarity)` sends only the filters that are filled in: the trimmed, lowercased name, plus `set.id=eq:<id>` and `rarity=eq:<rarity>`. Each combination has its own 24-hour cached list of results.
  - The new `set_groups()` fetches `/series` and then each series' details at the same time (8 threads that only make HTTP requests), because the set list doesn't say which series a set belongs to. Series are sorted by `releaseDate` and sets reversed so both are newest first. The new `rarities()` sorts alphabetically, ignoring case. Both are cached for 24 hours.
  - The circuit breaker moved into `_guarded(work)` so a job made of several requests shares it. `_fetch` now calls it. A 404 on a series that was in the list counts as the provider being unavailable.
  - The search form has Set (grouped under series headings) and Rarity dropdowns. Set alone, rarity alone, or a combination counts as a search, and the page links keep all the filters. If the option lists can't load, the filter area shows a warning with Retry, the name box stays, and any chosen set and rarity are kept as hidden inputs.
  - TDD covered three behaviors: building the filter query and caching it, set groups, and the dropdown fallback. Normal tests cover alphabetical rarities, option-list failures tripping the breaker, a failed series detail, the rendered optgroups, set-only, rarity-only and combined searches, and selections kept in page links. 72 tests pass; Ruff is clean.
  - All five Phase 4 acceptance criteria are ticked in the plan, backed by tests and the user's manual checks.
  - CLAUDE.md got one line on the `eq:` prefix. The PRD's "Facts verified" note was corrected.
- **Deviations:**
  - Every recommendation was accepted without changes.
- **Sideways:**
  - Live checks showed that the PRD's note was wrong: TCGdex's `set.id` and `rarity` filters are contains matches (`set.id=sv0` returned 2,825 cards, `sv03` returned 437 and `eq:sv03` returned 230). This was caught before the client was written, so the `eq:` prefix went into the first TDD test.
  - Behaviors 1 and 2 first failed with a `TypeError` and a `NotImplementedError`, not real REDs. Claude added the parameters to the signature and made the stub return `[]`, then re-ran to get assertion failures.
  - Adding the option lists to the view broke 9 existing view tests: requests nobody had faked tripped the breaker, so every search failed. An autouse fixture now fakes `/series` and `/rarities`, and the "no TCGdex call" assertions count only `/cards` searches.
  - The first version of the fallback test sliced the page from the first `<form>`, which is the sign-out form in the navigation. It was changed to slice from the search form.
  - During an outage while loading the options, the page shows two warnings, one for the filters and one for the search. Claude left this as is, because they describe two different things.

## 2026-11-15 — Implemented Phase 3: name search through a fail-safe TCGdex client

### Prompts
1. `/implement @prd/pokedex-card-collection.md @plans/pokedex-card-collection.md Implement phase 3`
2. "Yes" (approved the three TDD behaviors)
3. "yes, make it pass" (behavior 1: one failure trips the circuit breaker until it expires)
4. "yes, move on to behavior 2"
5. "yes, make it pass" (behavior 2: search IDs are fetched once, then paginated from the cache)
6. "Yes" (move on to behavior 3: an empty search asks for a filter and makes no TCGdex call)
7. "Yes" (continue with the rest of the phase)
8. "All steps check out. For step 10, the back button does display earlier searches, but the search word does not appear in the text box. Additionally, I do want to note that if the interent is out, the search button warning should not read "This is not a problem on your end." I also want to add a placeholder image to cards that are missing images. I have an image in mind."
9. "The path is static/images/placeholder_image. The card name and number should still appear. It should be used for both cases with no image and when the image fails to load."
10. "Yes, these all pass"
11. "Please write 1 to 2 sentences that you think could be included in CLAUDE.md"
12. "add both to CLAUDE.md. Then let's update PROMPTS.md"

### Summary
- **Outcome:**
  - `catalog/tcgdex.py` is the TCGdex client. Every request uses a 3 s connect / 5 s read timeout with no retries.
  - Any failure (timeout, connection error, 5xx, invalid JSON, wrong-shaped data) sets a 60-second "TCGdex down" flag in the cache. While it is set, calls raise `ProviderUnavailable` without a request. A 404 raises `NotFound` and doesn't trip the flag.
  - The full list of results for each search is cached for 24 hours. The cache key is a hash of the trimmed, lowercased name.
  - `/search/` (signed-in only, with a "Search" nav link) shows "N cards found", 24 tiles per page with the image and name, and numbered page links that keep the query string (Django's `{% querystring %}`).
  - HTMX swaps the search panel with a loading indicator. An empty search shows "Pick a name, set or rarity to start." with no call. A failed search shows the unavailable message and a Retry link that repeats the same query.
  - Tiles use `…/low.webp` images. A reusable card-image snippet shows the user's placeholder card back, with the card's name and number, when a card has no image or its image fails to load.
  - TDD covered three behaviors: the circuit breaker, cached pagination and the empty search. Normal tests cover each failure type, the timeout values, 404 handling, name normalization, the Retry link, page links, HTMX fragments, the search box after Back, sign-in and the placeholder. 58 tests pass; Ruff is clean.
  - A real search for "PIKA" against live TCGdex returned 246 cards in 0.53 s, and the cached repeat took 0.001 s.
  - All seven Phase 3 acceptance criteria are ticked in the plan, backed by tests and the user's manual checks.
  - Two general rules were added to CLAUDE.md: error messages don't assume whose fault a failure is, and HTMX views and fragments keep the Back button working.
- **Deviations:**
  - Claude made search sign-in only, based on the PRD's Solution section. The user didn't comment on it.
  - The user's manual check found that the search box stayed blank after pressing Back. It was fixed by moving the form inside the swapped panel, and a test was added.
  - The user rejected the warning line "This isn't a problem on your end" because it is wrong when the user's own internet is out. It now reads "We couldn't reach TCGdex, the card database. Check your internet connection, or try again in a minute."
  - The user added a placeholder image, which isn't in the plan. It was applied both to cards without an image and to images that fail to load. The second case was planned for Phase 5 but was built now at the user's request, with the name and number shown over it.
  - The user asked Claude to propose CLAUDE.md sentences and accepted both.
- **Sideways:**
  - Behavior 3 had no real RED. The empty-search check was already part of the view scaffolding built for behavior 2, so its test passed the first time it ran. Claude said so and proved the test works by removing the check temporarily, watching both cases fail, and restoring it.
  - Behavior 1 at first only tripped the breaker on transport and HTTP failures; data with the wrong shape would have raised `KeyError`/`TypeError`. Claude pointed this out after GREEN, and the restructure moved parsing inside the breaker.
  - One test first expected the apostrophe in the warning to be HTML-escaped. Literal template text isn't escaped, so the assertion was corrected.
  - The first placeholder tests matched exact whitespace inside the HTML tag. They were replaced with a regex check for the `hidden` attribute.
  - The placeholder image is the official Pokémon card back, taken from an eBay listing. Claude noted the trademark in case the app is ever deployed publicly.
  - The first edit to PROMPTS.md failed because its anchor text didn't match the file's indentation, and was redone with a different anchor.

## 2026-11-15 — Implemented Phase 2: Account page

### Prompts
1. `/implement @prd/pokedex-card-collection.md @plans/pokedex-card-collection.md Implement phase 2`
2. "yes, approved" (approved the two TDD behaviors)
3. "yes, make it pass" (behavior 1: a signed-in user can update their username and email)
4. "yes, move on to behavior 2"
5. "yes, make it pass" (behavior 2: a taken username or email, ignoring case, is rejected and nothing is saved)
6. "yes, continue with the rest of the phase"
7. "what is the username/password for user A?"
8. "all manual steps check out"
9. "Is this a  feature-specific business rules or does it predict commands or  project structure? We don't want anything like that in CLAUDE.md, and we want to keep this file very straightforward without verbose explanations."

### Summary
- **Outcome:**
  - `/account/` is now an edit form for the signed-in user's username and email. It always edits `request.user` (there's no id in the URL), and it shows "Your details were saved." after a save. A "Change password" card links to Django's password-change flow, which got its own DaisyUI templates (`password_change_form.html`, `password_change_done.html`) instead of the admin-styled defaults.
  - The case-insensitive email check is now shared by sign-up and the Account page (`ensure_email_available`). On the Account page it ignores the user's own row, so the error appears under the Email field.
  - TDD covered two behaviors: updating username and email, and rejecting a taken username or email. Normal tests cover keeping your own email (or changing its case), showing only your own details, ignoring another user's id in the POST, the save confirmation, a successful password change that keeps you signed in, a wrong old password, and sign-in being required for password change. 30 tests pass; Ruff is clean.
  - All four Phase 2 acceptance criteria are ticked in the plan, backed by tests and the user's manual checks. CLAUDE.md was not changed.
- **Deviations:**
  - The user asked which username and password "user A" meant in the manual steps. Claude explained there was no preset account, found the existing local `example` user, and gave three options: sign in as it, reset its password with `changepassword`, or sign up a new account.
  - Claude suggested adding the case-insensitive email rule to CLAUDE.md. The user asked whether it was a feature-specific rule; Claude agreed it was and added nothing.
- **Sideways:**
  - Behavior 2's RED failed for two different reasons. The username error was already caught but not shown, because the Account template still had the placeholder and didn't render the form. The case-insensitive email error landed in the non-field errors (from the expression constraint) instead of under Email. Both were fixed by the same GREEN step.
  - The "keep your own email" test first expected `Ash@Example.com` to be saved as typed. Django lowercases the domain part on save, so the expected value was corrected to `Ash@example.com`.

## 2026-11-15 — Implemented Phase 1: project skeleton and sign up / sign in / sign out

### Prompts
1. `/implement @prd/pokedex-card-collection.md @plans/pokedex-card-collection.md Implement Phase 1`
2. "yes, go ahead with those three" (approved the three TDD behaviors)
3. "yes, make it pass" (behavior 1: duplicate email rejected, ignoring case)
4. "add the model-level fix now, then move to behavior 2"
5. "yes, make it pass" (behavior 2: anonymous visitors redirected to sign-in)
6. "yes, move on to behavior 3"
7. "yes, make it pass" (behavior 3: valid sign-up signs the user in and redirects)
8. "yes, continue with the rest of Phase 1"
9. "Evrything passes except I don't understand the instructions in step 7"
10. "step 7 passes too, both files load"
11. "Are any of these  feature-specific business rules or predict commands or project structure? We don't want anything like that in CLAUDE.md, and we want to keep this file very straightforward without verbose explanations."
12. "write the PROMPTS.md entry now, then commit and push"

### Summary
- **Outcome:**
  - Built the `pokedex` project with the `accounts`, `catalog`, `collection` and `api` apps. Settings come from environment variables (`.env`, git-ignored; `.env.example` committed). Also set up the database cache, Tailwind + DaisyUI through django-tailwind-cli, HTMX 2.0.4 from a CDN, and pytest and Ruff configuration in `pyproject.toml`.
  - The custom User model is in the first migration. Email is required and unique ignoring case, enforced by the sign-up form and a database constraint.
  - Built sign-up (signs the user in and goes to the collection), Django's sign-in and sign-out, and placeholder Collection, Wishlist and Account pages behind sign-in. The base layout's navigation changes when signed in.
  - TDD covered three behaviors: duplicate email rejected ignoring case, anonymous redirects to sign-in, and valid sign-up signing the user in. Normal tests cover duplicate usernames, sign-in and sign-out, the layout and nav, and environment-based settings. 20 tests pass; Ruff is clean.
  - The README has setup steps. All seven Phase 1 acceptance criteria are ticked in the plan, backed by tests and the user's manual checks. CLAUDE.md was not changed.
- **Deviations:**
  - After behavior 1, Claude pointed out that the email check only lived in the form. The user asked for the database-level fix right away instead of waiting for Phase 2.
  - The user didn't understand manual step 7 (Network tab check). Claude re-explained it with a simpler "view page source" method plus step-by-step dev-tools instructions.
  - Claude offered five possible CLAUDE.md additions. The user asked whether they were feature rules, commands or project structure; Claude agreed they all were (or were tooling notes) and added none.
  - The implement skill says to update PROMPTS.md, but PROMPTS.md says entries are added only by its own prompt. Claude asked, and the user said to write the entry.
- **Sideways:**
  - A Bash `cd` into `.venv/.../django_tailwind_cli` to inspect the package carried over as the working directory. It was caught and reset before creating the project.
  - The Grep tool found nothing in `.venv` (it's git-ignored), so Bash `grep` was used to find the DaisyUI setting.
  - `ruff format .` reformatted the earlier `scripts/tcgdex_check.py`, which also has lint errors. The change was reverted and `scripts/` was excluded from Ruff.
  - The first migration was regenerated, not added to, when the case-insensitive email constraint was introduced, since nothing had been committed or shared.
  - Emptying the app stub files with `Set-Content -Encoding utf8NoBOM` failed on Windows PowerShell 5.1; the fallback `WriteAllText` did the job.
  - In the server smoke test, PowerShell couldn't read the `/collection/` redirect header. The redirect was already covered by tests and later confirmed manually.

## 2026-11-15 — Turned the PRD into a 14-phase tracer-bullet plan

### Prompts
1. `/prd-to-plan`
2. "I'm okay with th4 granularity and order. If we combined 14 and 15, would that make 14 a lot heavier than it is now?"
3. "yes, merge them and write the plan"
4. "Log this session to PROMPTS.md and commit and push changes to GitHub with the message "Made plan with prd-to-plan skill""

### Summary
- **Outcome:**
  - Claude read `prd/pokedex-card-collection.md` and checked the repo, which has no Django code yet. It proposed the durable decisions and 15 vertical-slice phases, each mapped to PRD user stories.
  - The user accepted the granularity and order. The two API phases (token + collection API, wishlist API) were merged into one, giving 14 phases.
  - The plan was written to `plans/pokedex-card-collection.md`. Its header records the stack, the four apps, the models and how they relate, the URL patterns, sign-in and per-user data ownership, the TCGdex client rules and the shared services module. Each phase has its user stories, a description of what to build and acceptance criteria.
- **Deviations:**
  - The user asked whether merging Phases 14 and 15 would make Phase 14 much heavier. Claude estimated about 20–30% more work, because the wishlist API reuses Phase 14's setup, and recommended the merge. The user accepted.
  - Claude's other suggested options were not taken: merging Phases 3+4 or 7+8, moving notes earlier, and splitting wish fulfillment into two phases.
- **Sideways:**
  - Nothing went wrong.
  - The URL paths in the plan header (such as `/search/card/<tcgdex_id>/` and `/account/`) were proposed by Claude. The PRD doesn't specify them.

## 2026-11-14 — Grilled the Pokedex design (30 questions, 3 prototypes) and wrote the PRD

### Prompts
1. `/grill-me @project-idea.md`
   - Q1, how a card is stored locally: "a" (a shared Card table plus a per-user link table, which was recommended)
   - Q2, collection vs. wishlist: "Option A and we'll explore the second copy more in the next question" (one model with a status field, which was recommended)
2. `/prototype let's prototype the logic from this question and from the previous question, which asked about having a card just in the wishlist and just in the saved collection, not in both. I want to compare these features to see what makes the most user friendly experience to collectors`
3. "I like option C the most, but I do have some questions. Does every card in the API come preloaded with a variant, or is this something the user would have to input themselves?" (Q3: picked one entry per copy with a variant)
4. "Let's go with option A. I do also have a quick side note that I forgot to add in to project-idea.md -- I want card price to be a detail that we show for the cards, user collections, etc. I also want them to be able to track the total value of their card collection using our web application. We don't have to stop and address this right now, but I do want it to be added to project-idea.md and addressed during this grill-me session." (Q4: the simple five variant types, limited to what each card supports)
5. "Let's go with option B" (Q5: optional condition field)
6. "Let's go with option B, no condition on wishes" (Q6: a wish names a variant or "Any variant")
7. "I like option A with the Undo link. Is there also a way we can add a message to let the user know the card was removed from their wishlist since it was added to their collection?" (Q7: automatic wish fulfillment)
8. `/prototype prototype the UI for these options for me` (Q8: what Undo undoes)
9. "The search is not working"
10. "no cards are being displayed, so I cannot add them to the collection or wishlist"
11. "I like placement 3, inline on the wishlist row, and option C" (Q8: notice inline on the wishlist row, with both Undo and "Keep it on my wishlist" links)
12. `/prototype prototype the ui for these options` (Q9: what the user sees when adding from a page that doesn't show the wishlist)
13. "I like option B, but I do have one suggestion. I don't like the undo button too much. I like everything else we have decided as far as the "keep on wishlist" option. Instead of the undo button, can we have an add to collection button that shows the quantity that we own on the card. Like a plus/minus situation that keeps count and easily let's us remove something if we didn't mean to add it?"
14. "I like option B. One quick note, I don't like that the card condition does not change the price. Since we can't really calculate this, I think we should just get rid of the condition placeholder altogether." (Q10: which copy "−" removes)
15. "B, and keep them as two models" (Q11: one row per user, card and variant, with a quantity)
16. "Option A" (Q12: TCGplayer USD prices only)
17. "Option B" (Q13: stored prices, refreshed when a card is fetched, plus a Refresh button)
18. "Option A" (Q14: a CardVariant model holding prices)
19. "Option C" (Q15: search tiles load their details through HTMX)
20. "I like option A, and I'm okay with rule #2. Would rule #1 make our application very slow?" (Q16: set and rarity dropdowns)
21. "What I really meant in my last question is would it make our application very slow if we did not implement rule #1? For this question, I do like option B if it is actually viable and does not slow down our app." (Q17: search pagination)
22. "Let's just implement rule #1 so our application does not slow down and use our original option B with the cache."
23. "I no longer want to have the public sharing feature as it seems too broad for the scope of this project. Let's remove that requirement from project.idea.md." (asked in reply to Q18, what users can make public)
24. "If I go with your recommendation for now, can I add the email verification later?" (Q19: sign-up and sign-in method)
25. "Option B" (Q20: username, email and password at sign-up)
26. "Option B" (Q21: account info plus notes on cards)
27. "Option A" (Q22: one collection tile per card and variant)
28. "Option A and change the default." (Q23: sort options, with the default changed to date added)
29. "Option B, same controls on wishlist" (Q24: collection and wishlist filters)
30. "Option A" (Q25: Django REST Framework)
31. "Option A" (Q26: DRF token authentication)
32. "Option A, and the rules are fine" (Q27: API endpoints and create behavior)
33. "Option C" (Q28: timeouts plus a 60-second "TCGdex down" flag)
34. "Let's go with your recommendation" (Q29: hotlinked images with a placeholder)
35. "Option C" (Q30: local now, but deploy-ready)
36. `/to-prd`
37. "update PROMPTS.md"

### Summary
- **Outcome:**
  - A 30-question grill-me session settled the full Pokedex design:
    - **Data model:** custom User, Card, CardVariant (with stored TCGplayer USD prices), OwnedCard (with quantity) and Wish (with "Any variant" and `fulfilled_at`).
    - **Wishlist and collection behavior:** automatic wish fulfillment, plus a − N owned + stepper on search cards.
    - **Search:** works through HTMX, with cached lists of result IDs for real page numbers. A search needs at least one filter.
    - **Collection and wishlist pages:** filter and sort on local data.
    - **API:** Django REST Framework with token authentication.
    - **Failure handling:** a TCGdex circuit breaker.
    - **Setup:** deploy-ready settings.
  - `project-idea.md` was edited twice. Card prices and collection value were added as a new requirement. Public sharing was removed, and the requirements were renumbered #1–#12.
  - Three throwaway prototypes were built in `prototypes/`:
    - `collection-wishlist-models.html`: a logic comparison of three data models.
    - `wish-fulfilled-notice.html`: notice placements and link options.
    - `add-from-anywhere-notice.html`: multi-page navigation, later updated with the stepper.
  - The PRD was written to `prd/pokedex-card-collection.md`. It has 92 user stories, the implementation decisions, an out-of-scope list and a table mapping requirements to user stories.
  - Several design facts were checked against the live TCGdex API instead of assumed:
    - variant flags and per-variant prices exist on every sampled card
    - search results contain only ID, name and image
    - the set, rarity and pagination filters work, but responses include no total count
    - there are 221 sets, 21 series and 44 rarities
    - response sizes and times for broad and blank searches
  - Nothing was committed.
- **Deviations:**
  - **Q3:** after the logic prototype, the user picked per-copy entries with variants (C) over the recommended quantity field (B).
  - **Q5:** the condition field (B) was chosen, then removed entirely in prompt 14 because it couldn't affect price.
  - **Q8–Q9:** the recommended options were accepted (both links, then the card note plus the persistent wishlist row). The user then replaced Undo with a − N owned + stepper.
  - **Q10:** B was picked over the recommended A. Removing condition then made the question moot.
  - **Q16–Q17:** the user asked whether rule #1 would slow the app. Claude first answered a slightly different question, then re-answered with measured numbers. The user kept rule #1 and the cached page-number pagination.
  - **Q18:** the user dropped public sharing from the requirements instead of choosing an option.
  - **Q19:** the user asked whether email verification could be added later before accepting the recommendation.
  - **Q23:** A was chosen over the conditional recommendation B, and the user accepted Claude's suggested change of default to "Date added."
  - Every other question took the recommended option.
- **Sideways:**
  - **Prototype 2 search box:** it was a read-only placeholder, so the user reported search as "not working." Claude made it a working local filter.
  - **Prototype 2 rendered no cards at all.** The Tailwind browser CDN script declares a global named `go`, which collided with the prototype's own `go` function and threw a SyntaxError, so the whole script failed. This was also the real reason search looked broken. It was found by loading the page in headless Edge and reading the console errors, then fixed by wrapping the script in its own scope. Later prototypes were checked in headless Edge before hand-off.
  - **Headless Edge setup:** the first two attempts returned no output because Edge's output can't be captured directly in PowerShell. Redirecting output through `Start-Process` fixed it.
  - **TCGdex outage:** TCGdex returned "no available server" on all requests during a timing test, then recovered within a minute. The incident was used to justify the circuit-breaker design (Q28).
  - **Result counts:** in two PowerShell checks the counts printed wrong (as 1) because of a display quirk. The byte sizes were used instead, and a later check counted IDs with a regex.
  - **Outdated prototype:** `add-from-anywhere-notice.html` still shows the condition dropdown, which was removed from the design after the prototype was built.
  - **Undiscussed PRD details:** the PRD includes three details that were never asked about directly, and they were flagged for review: wishlist sort options, search results not creating Card rows, and showing only the oldest "as of" date on the collection total.

## 2026-11-14 — Researched free APIs, picked TCGdex, built and verified a console check script

Session started 2026-11-12 (research) and continued 2026-11-14.

### Prompts
1. `/research` Research free external API providers that I could use for a Django project where users can search and save items and add notes or ratings to them. Some ideas for the project include games, movies, books, tv shows, recipes, music, and the like. I have a particular interest in games, especially Pokemon, if there are any APIs that would allow us to build a project around that. However, I am also open to any of the other topics listed or similar topics that would work well for this project. Compare the API providers using official documentation, including available data, free limits, and signup requirements.
2. `/grill-me` I want to use the TCGdex. Please write a short console script that makes a real request to this provider so we can verify access to the API before we start building the project. The script needs to fulfill the following requirements: Accept user input, such as a search phrase or item identifier; Make a meanigful request to the external API; Use my own credentials if the provider requires it; Display selected results clearly in the console; Handle unsuccessful requests and empty results with meaningful messages. For example, the script might allow us to enter the title or number of a Pokemon card and receive matches and details about the card. Something along those lines. This script belongs to a future Django project that will use uv and Python.
   - Grill-me answers, one question at a time:
     1. Input flow: **Search, then pick** (recommended)
     2. HTTP library: **requests** (recommended)
     3. uv setup: **uv project now** (recommended)
     4. Result list: **First 20 + total** (recommended)
     5. Card details: **Core fields** (recommended)
     6. Loop/errors: **Loop until quit** (recommended)
3. Walk through the code. Identify how the API requests get made, retrieved, and displayed in the console.
4. Update PROMPTS.md and commit and push to GitHub
5. (Correction, after rejecting the first edit and commit) Make the suggested edit to PROMPTS.md. When you commit to GitHub, use the message "Research API provider and verify external API access"

### Summary
- **Outcome:** A background agent wrote `docs/research/free-api-providers.md`, a cited comparison of about 25 free APIs. It recommended PokeAPI for Pokemon, with TCGdex as the pick for Pokemon cards. TCGdex was chosen. A uv project was set up (`pyproject.toml`, `uv.lock`, with `requests` as a dependency), and `scripts/tcgdex_check.py` was written. The script searches cards by name, shows the first 20 matches, fetches the picked card's details, and loops until you quit. It was run against the live API, and its error paths were tested: no matches, an invalid pick, no internet connection, a server error (HTTP 500), and a card ID that doesn't exist. TCGdex needs no API key, so the script uses no credentials. A walkthrough of the code was given in chat.
- **Deviations:**
  - Every grill-me recommendation was accepted. Card language defaulted to English without a separate question.
  - The first commit attempt used a commit message Claude wrote. It was rejected and replaced with the user's own message.
- **Sideways:**
  - Research: RAWG was down (HTTP 522) during the research, and Giant Bomb's API is offline, so for those two the report relies on Internet Archive copies of their own pages.
  - Research: the Pokemon TCG API (pokemontcg.io) turned out to be deprecated.
  - Testing: the first test run sent input through PowerShell, which added a hidden byte-order mark to the first line, and the sample answers were in the wrong order. The run was redone through Bash and passed.
  - Testing: the timeout error message was never triggered.