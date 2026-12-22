# Keyframe prompts (Figma generate_image, 1080x1920, model gpt-image-2.5-flare)
LOCKED STYLE (prefix every prompt):
"Vertical hand-painted watercolor storybook illustration, cold-press paper grain, wet-on-wet washes, pigment blooms, loose brushwork, not glossy digital. Deep indigo and dusty violet interior tones, periwinkle-mauve-peach dusk sky, amber lit city windows, warm rose light. Young Black man, brown skin, a full, voluminous head of loose defined dark brown curls (big fluffy rounded curls, natural volume, never short or cropped), dusty indigo hoodie, small in frame or seen from behind/in profile. No text, no logos, no neon."
SIX SHOTS per episode, one per scene, in story order:
1 wide establishing shot of the place for the first lines (hook) 2 Elias in the struggle moment 3 a close-up object that carries the feeling (cup, phone, receipt, screen glow, note)
4 turning point, a small human gesture 5 quiet profile moment, softening 6 wide hopeful shot, light lifting, lower third calm and empty.
Interiors may change (office, corner store, subway, kitchen, night street) but palette, paper grain and Elias's look never change.
Avoid readable text in images (screens, notes, signs must be unreadable scribbles).

## LOCKED ROOM (use in every frame of every episode)
Palette: deep indigo, dusty blue, warm amber, cream. NO pink, rose or magenta anywhere.
Composition: symmetrical, straight-on, centered subject.
Room: one large window with thin dark indigo frame centered on the back wall; winter dusk view of a wide river (no bridge), snow-dusted town with amber windows on the near bank, a castle on a low hill and a few tall buildings on the far bank. Dusty blue-grey armchair with a CREAM oatmeal knitted throw. Small round wooden side table. Mug: cream ceramic with blue leaf-vine pattern, plain round handle on the RIGHT. No desk.
Loft (Elias is an introvert; quiet, uncluttered): high ceiling with exposed wooden beams, muted indigo brick walls, tall leafy potted plants mirrored on both sides of the window, small brick fireplace with a low fire on the left wall, low wooden console with a vintage record player and record sleeves on the right, woven indigo and cream rug. NO bookshelves, no television.
CONTINUITY RULE: the fireplace, record player, plants and rug may appear ONLY in the single wide establishing frame. Every other frame is a medium or close shot whose background is only the window (or dim indigo), so furniture cannot drift between frames.
STORY RULE: every frame must show what its caption lines say (if the line mentions the phone, the phone is in the frame).
Elias: warm medium-brown skin; a very large, tall, voluminous, fluffy cloud of loose defined dark brown curls, nearly as wide as his shoulders, from every angle including behind; dusty indigo hoodie; dark trousers.
At home Elias wears NO shoes: thick cream wool socks. Phone: plain dark navy back with exactly ONE small round camera lens. Expression: calm and neutral, never smiling. When he looks out, his head is turned toward the window.
Layout: the armchair and side table sit beside the fireplace on the left. Shots of Elias in the chair or of the side table have ONLY the indigo brick wall behind them, lit by amber firelight from the left; never the window. Window shots are standing shots only.
Trousers are long and cover the sock tops; only the feet of the socks show.
Time passes through each episode: first half warm golden dusk and firelight; second half clear starry night through the window.
Wardrobe (overrides earlier lines): long, oversized dusty indigo hoodie whose hem hangs below the hips and fully covers his backside; loose, baggy, comfortable BLACK sweatpants. Face: short, neat, dark goatee (small chin beard joined to a thin mustache, clean cheeks) in every frame where his face shows.
Goatee (overrides the earlier goatee line): short, tightly trimmed dark chin beard that covers the chin and continues a little way along the underside of the jawline; a faint, thin mustache above the lip that does NOT connect to the chin beard; cheeks clean. It must be visible in EVERY frame where any part of his chin or jawline shows, including side views, over-the-shoulder shots and three-quarter back views, not only when he faces the camera.
In the wide establishing frame Elias must be large enough, and turned enough toward the viewer, that his goatee is clearly visible.

## REVIEW BEFORE RENDERING (mandatory, every episode)
1. LINE TO SHOT: the builder splits the lines evenly over 6 shots (11 lines = 2,2,2,2,2,1). Write the lines so each pair is literally shown by its shot. Never let "on the walk home" play over the register or "in the armchair" play over the street (this went wrong in Ep 3).
2. SHADOWS: never draw a metaphor (shame, fear, the past) as a figure. No ghost, silhouette, second person or outlined shadow beside Elias (this went wrong in Ep 3). Add to every prompt: "All shadows soft, natural and consistent with the light source; no dark outlines, halos or silhouettes; only one figure."
3. Every arm must connect to its hand (count hands), the mug has exactly ONE handle, and no headphones when a record is playing.
3b. Open every frame at full size and zoom in on: goatee (chin only, smooth cheeks and jaw sides), hands and fingers, mug (blue leaf pattern, handle right, also in the wide shot), sock feet showing below long trousers, hoodie hem below the hips, no pink or red glow on clothing, light direction.
4. Regenerate a frame that fails, at most 2 extra generations per episode. Then view 12 stills across the finished video.
5. Add one row to figma_credits.md with the number of images generated.
6. DIALOGUE: before generating any frame, run `python3 -I check_script.py epNNN.json` and reread all lines aloud in order. No content word may appear twice in the episode unless the repetition is clearly deliberate and strong; reword until clean. Pay most attention to the last three lines.

## FOURTH WALL (mandatory, every frame, every character)
No character ever looks at the viewer, background people included. Eyes go to the object in hand, the floor, the window, the screen or another person. Prefer profile, three-quarter or from behind. Add to every prompt: "he never looks at the viewer, no eye contact". Zoom in on the eyes of every visible face; regenerate if the gaze meets the camera. (Overrides "turned toward the viewer" in earlier lines: turn him only enough to show the goatee, with the eyes elsewhere.)

## WARDROBE BY PLACE (overrides every earlier wardrobe line)
The indigo hoodie, baggy black sweatpants and cream socks are HOME clothes only. Dress him for where he is, keep one outfit for all shots of the same outing, and show the change when he gets home.
- Office job and commute: open charcoal wool overcoat, crisp pale blue button-up shirt, plain navy tie, tailored charcoal trousers, dark belt, dark leather shoes, dark leather messenger bag, cream badge clipped to the shirt pocket. At the desk the overcoat hangs on the chair.
- Interview or important meeting: charcoal suit jacket over the same shirt and navy tie.
- Networking event or dinner out: dark navy knit sweater over a collared shirt, charcoal trousers, leather shoes, overcoat outdoors.
- Errands, walks, casual visits, Mom's: charcoal overcoat or dark navy winter jacket, cream knit sweater, dark jeans, dark boots.
- Bed or early morning at home, evenings at home, his store, trading: home clothes.
Outdoors in winter he always wears a coat. Goatee, curls and skin tone never change.
