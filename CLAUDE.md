# Isha Patisserie – outdoor digital advertising board

Read this first. It sets out the business facts, the board, and the rules for making video ads.
Design looks (colours, fonts, seasonal styling) are **not** fixed here. They live in `themes/` as references
that can be changed, mixed or replaced. Keep the design fluid and suggest fresh ideas when they fit.

## About the business
- Isha Patisserie, Unit 6, Food Central, Fosse Park, Leicester LE19 1HY. Fosse Park's only independent café.
- Founded by three Fijian sisters from Leicester.
- Coffee: premium Brazilian beans (smooth, nutty, notes of chocolate). Do **not** say "locally roasted"; we no longer use local beans.
- Plenty of seating inside, upstairs and down.
- Instagram: @ishapatisserie · Website: www.ishapatisserie.com (source of the logo and high-res photos).

## The board
- Portrait digital board outside the shop, playing from an HDMI stick on loop.
- Screen size/resolution: **[ADD EXACT DIMENSIONS HERE]**. Until confirmed, make 1080×1920 (9:16).
- Deliver one MP4 (H.264, 30fps, no sound) that loops seamlessly. Each scene fades in and out so the loop restarts cleanly.

## Format of each scene
- Around 7–8 seconds per scene, one product or message per scene, about 5 scenes per loop (~40 seconds).
- Readable from a distance in about 3 seconds: short heading, two-line headline, one short supporting line.
- The ISHA logo goes at the top, large (currently 75% of the screen width), centred. Use the real logo in `assets/brand/`.
- Turn off font ligatures (no joined "ff" in words like Coffee).

## Framing & movement rules
- The object of interest (cup, cake, glass, etc.) must always sit in the centre of the picture area, never off-centre or hidden behind the text.
- Framing should be gentle, not too zoomed in.
- Handheld footage must be stabilised so the subject stays completely still on screen. Use the steadiest section of a clip and slow it down smoothly if needed, rather than using shaky parts.
- All pans and zooms must be slow and at one constant speed: no fast starts, no easing, no sudden slow-downs.
- For photos, use a slow, steady pan or zoom so it still feels like video.
- Avoid shots where hands are prominent unless they look neat and polished.

## Content rules
- Prefer real video over still photos wherever possible.
- Ask me before using any photos or footage that aren't clearly ours (for example, another creator's video of the café). I'll confirm whether it can be used.
- Original files from my phone are preferred over Instagram downloads (Instagram lowers the quality).
- Don't add opening hours, prices, offers or claims unless I confirm them.
- Avoid naming other businesses (e.g. hotels) or making "best" claims that can't be backed up.

## Working style
- Show me a preview before making big changes.
- Number each version (v11, v12…) so I can compare.
- When I send new footage, swap it into the existing design rather than starting over, unless I ask for something new.

## Where things are
- `themes/` – design looks used so far (reference, not rules). Current: `themes/christmas-2026.md`.
- `output/` – finished videos. Latest: `output/isha-winter-loop-v10.mp4`.
- `assets/` – logo, photos (Instagram + website) and video clips. See `docs/sources.md` for where each came from.
- `scripts/` – the renderer used to build the loop. See `docs/how-it-works.md`.
- `docs/filming-guide.md` – tips and a shot wishlist for new footage.
