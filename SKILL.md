---
name: meta-ad-hygiene
description: Settings check for every Meta ad you create or edit. Turns off all Advantage+ creative AI features (OPT_OUT, verified by API), site links and website highlights, sets music by hand, runs creator partnership ads without ad codes, and triages copyright or policy rejection sweeps. Use when asked to "launch an ad", "turn off Meta AI", "set up a partnership ad", or "many ads got rejected".
---

# Meta ad hygiene

What to check on every Meta ad before it goes live, and what to do when many ads are rejected at once. Written from launching and fixing ads for D2C brands.

## When to use

- Before you publish any new ad or any edited ad, in Ads Manager or by API.
- When you set up a creator (partnership) ad.
- When several ads are rejected or flagged on the same day.

## Inputs needed

- The ad IDs or ad set ID you are about to publish or have just published.
- An access token in `META_ACCESS_TOKEN` with `ads_read` for the checks (`ads_management` to create ads). The script calls Graph API v21.0; set `META_API_VERSION` (for example `v22.0`) to use another version.
- For partnership ads: the creator's Instagram handle and the post or reel.

## Part 1. Turn off every Advantage+ creative AI feature

Meta's Advantage+ creative features rewrite text, add AI-made images and video, pull "highlights" from the website, add music and make variations. Turn all of them off.

Why: they add text and claims the brand never approved. In one case, "website highlights" pulled a star rating with a review count and the words "clinically proven" from a brand's site and showed them in the ad. In another, "Apply all selling points" wrote new ad text the client had not seen.

### By API

1. Build the OPT_OUT spec from a live ad's creative, so you get the full current feature list (it can run to dozens of keys):
   `python3 scripts/check_ai_features.py --spec-from <ad id> > dof.json`
   It sets every key to `OPT_OUT` and drops the old `standard_enhancements*` keys, which the API refuses on new creatives. If that ad returns no feature spec, the script stops with an error instead of printing an empty spec.
2. Pass it as `degrees_of_freedom_spec` when you create the creative (`POST act_<id>/adcreatives`).
3. If the create call fails on an unknown key, retry with the core keys: `advantage_plus_creative`, `text_optimizations`, `enhance_cta`, `image_templates`, `image_touchups`, `image_brightness_and_contrast`, `image_animation`, `image_uncrop`, `image_background_gen`, `video_auto_crop`, `video_filtering`, `inline_comment`, `cv_transformation`, `ads_with_benefits`, `site_extensions`, `product_extensions`, `description_automation`, `add_text_overlay`, `text_translation`, `media_type_automation`, `adapt_to_placement`, `music_generation`, `show_summary`, `show_destination_blurbs`, `reveal_details_over_time`.
4. Verify after creating: `python3 scripts/check_ai_features.py --ads <id> <id>` or `--adset <id>`. Exit code 1 means a feature is on.

### In Ads Manager

1. In the ad editor, open every "Advantage+ creative" and "Optimise text per person" section and switch each item off.
2. Turn off Site links and Website highlights.
3. Before each Publish, run a short JS check in the browser console: every `[role=switch]` whose `aria-label` mentions selling points, enhancements or highlights must have `aria-checked="false"`.
   Why: Meta switched "Apply all selling points" back on for 3 of 9 ads during one editing session.
4. After Publish, Meta may offer to "duplicate with AI variations". Click Skip.
5. Verify through the API afterwards with `check_ai_features.py`. The editor can show one thing and save another.

### Placement media (9:16 for Stories and Reels)

- If the API cannot set placement asset customisation for your app, do it in Ads Manager: Ad creative, Media, expand "Stories, Status, Reels", Edit group, Change, pick the image, Save, Publish, Skip.
- The image library filter "Original uploads only" hides images already used in other ads. Upload a copy with a unique name first and search for that name.
- Verify: `creative.asset_feed_spec.asset_customization_rules` should include a rule for `story` and `reels`.

## Part 2. Music

- Never use "Automatically apply music".
  Why: on one account it put the same English rap track on five regional festive-wear ads. The client noticed before we did.
- Choose "Manually select music" and pick a track that fits the brand, the region and the product.
- After publishing, listen to the preview: download the preview video and play it or transcribe it.
- An ad published from a creator's ad code cannot change its music later. To change it, make a new ad.

## Part 3. Partnership (creator) ads

You do not need the creator's ad code. The ad-code route is only one of the ways in.

1. In Ads Manager: Partnership ad on, Select partnership, Add partnership (search the creator, business asset = the brand), Send request.
2. Choose "Use existing post". The creator's reel appears under suggested posts once they share it. "Enter ad code or post info" also accepts a plain reel URL.
3. After the video processes, Meta switches on site links, website highlights and format extras. Turn them all off again before Publish (Part 1).
4. Check the second identity is the brand's Facebook Page and Instagram account. It can fall back to "Use Instagram account" or come back blank after a post swap, which throws a permission error.
5. If the ad publishes as PAUSED with issues because the creator has not accepted yet, set it to ACTIVE. It goes live when they accept.
6. Wait for the "Ad published" message before leaving the page. The Ads Manager tab can freeze after several post swaps; reload the editor.

Known blocks:
- "Creator isn't eligible... Partner Monetisation Policies" is a block on the creator's account. Ad codes and links fail too. Only the creator can fix it, in their Instagram account status. Reused TV or film clips on their profile are a common cause.
- A reel with copyrighted music and no prior permission keeps the Done button greyed out until the creator approves.
- An API error such as "Reels that use copyrighted music can't be boosted" is not final. Try the Ads Manager flow before telling the brand the creator is blocked.
- When you have ad codes, the code is stored on the creative in `branded_content.instagram_boost_post_access_token`. Match new codes against existing ads by that field so you do not launch the same post twice.

## Part 4. Rejection and copyright sweep triage

When many ads are rejected on the same day:

1. **Group first.** Pull rejected ads with `ad_review_feedback` and `issues_info` (the [`meta-api-safe-ops`](https://github.com/vishant-art/meta-api-safe-ops) pull script saves them in `ads_with_issues.json`). Group by reason text.
   Why: one rights-holder report can reject many ads at once, including your own statics that share a clip, a song or a frame. Look for one sweep before blaming one creative.
2. **Pause weak ads before appealing.** Decide which rejected ads are worth keeping on recent sales. Pause the rest first.
   Why: an approved appeal relaunches the ad as it was. You do not want a weak ad back at full budget.
3. **Appeal only active ads you want back.** An appeal on a paused ad may not register or may never be reviewed. Set the ad you want to appeal to active (it stays blocked while rejected), then request review.
4. **Never re-upload a copyright-flagged ad as a new ad.** Repeat copyright strikes can restrict the Page and the ad account. Fix the cause (replace the music or clip) and make it clearly a new creative.
5. **Discard stray drafts.** Opening a rejected ad in Ads Manager can create a draft. Discard it so it is not published by accident later.
6. **Never run ads downloaded from the Ad Library as they are.** Another brand's ad is a standing copyright and trademark risk. Use it as a reference for structure, then shoot or edit your own.

## Rules and why (summary)

| Rule | Why |
|---|---|
| All AI creative features OPT_OUT, verified by API | Meta adds unapproved text and claims and turns features back on |
| Site links and website highlights off | They pulled review and "clinically proven" claims from a site into the ad |
| Manual music, then listen | Auto music put the wrong song on several ads |
| Partnership ads via the request flow | Ad codes are optional; the API path is narrower than Ads Manager |
| Group rejections before acting | One rights-holder report can hit many ads at once |
| No re-uploads of flagged ads | Repeat strikes can restrict the Page and ad account |

## Worked example

Example: you launch 4 new video ads by API in a paused ad set.

1. `check_ai_features.py --spec-from <a live ad id> > dof.json` prints 83 features set to OPT_OUT and drops 1 refused key.
2. You create the 4 creatives with `degrees_of_freedom_spec` from `dof.json`, then the 4 ads, all paused.
3. `check_ai_features.py --adset <new ad set id>` prints "OK, all off" for all 4 and exits 0.
4. You open each preview link, play the video with sound, and confirm the text matches the approved copy.
5. Then you set the ad set active.

## What good output looks like

- For each ad: ID, name, status and "OK, all off", or the exact list of features still on.
- For partnership ads: creator handle, request status, identity check result, and whether site links and highlights are off.
- For a rejection sweep: a table of rejected ads grouped by reason, with a decision per ad (appeal, pause, replace) and the reason in one line.

## Related public skills

`claude-ads` `ads-meta` and `ads-create` cover account structure and ad building. This skill adds the pre-publish settings check and the rejection triage.


## Check the feature list against Meta

Meta adds and renames Advantage+ creative features often. The core key list in Part 1 step 3 was accepted on the accounts we ran in late 2026. Before you rely on it, read one live ad's `degrees_of_freedom_spec` and compare it with Meta's current Marketing API docs. A feature missing from the list stays on without any warning.
