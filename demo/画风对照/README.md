# Jacky的图解工坊 · 画风 Demo

同一个自助还书流程分别画成 PB-15、PB-17 和 PB-38。画面为原创教学示意，实际设备的提示和步骤以现场为准。

[三版并排对照 PNG](comparison.png) · [可编辑对照稿 SVG](comparison.svg)

| 画风 | 配色与表现 | 无字底图 |
| --- | --- | --- |
| PB-15 极简线条讲解漫画 | 黑线与暖米白纸，三格手绘细线 | [打开底图](pb-15-art.png) |
| PB-17 小豆人涂鸦信息图 | 黑白角色，橙色图书贯穿三步 | [打开底图](pb-17-art.png) |
| PB-38 等距流程图解 | 蓝灰设备、米白底、黄色图书，三个场景统一斜俯视 | [打开底图](pb-38-art.png) |

底图使用 Codex 内置 ImageGen 生成。标题、步骤、箭头和对照说明在 SVG 里独立排版。PB-38 成图用斜俯视表现设备外观与动作，局部剖面未呈现。

## 生成提示词

### PB-15

```text
Use case: infographic-diagram. Create an original text-free illustration sheet for a library return tutorial. Portrait 2:3. Exactly three spacious rows in a single vertical stack, with the action in the middle of each row. Keep the same book, return kiosk, and recurring reader across all three scenes. TOP: reader holds a closed book above a flat barcode scanner on a slim counter, scanning the book's code. MIDDLE: reader looks at the kiosk's small screen where a simple check-mark symbol confirms the return; keep the closed book visible. BOTTOM: reader slides the same book halfway into a clearly recognizable narrow horizontal book-return slot. One action per row. Substantial separation between rows, consistent object scale, uncluttered composition, nothing cropped. The three scenes should read by objects and body language alone. Keep clean outer margins and very little decoration. No titles, numbers, step labels, written characters, signage, logo, watermark, or arrows. The check mark itself is the only symbol on the screen. Captions and arrows will be laid out separately.
Style: minimalist explainer comic with fine evenly weighted black contours, a little natural hand wobble, restrained simple round-headed stick-figure reader. Objects are outline only, no filled black areas, hatching, shading or grey. Three gently wobbly thin rounded rectangular panel borders if useful. Warm off-white paper, generous open space. Crisp and instructional, quiet rather than decorative.
```

### PB-17

```text
Use case: infographic-diagram. Create an original text-free illustration sheet for a library return tutorial. Portrait 2:3. Exactly three spacious rows in a single vertical stack, with the action in the middle of each row. Keep the same book, return kiosk, and recurring reader across all three scenes. TOP: reader holds a closed book above a flat barcode scanner on a slim counter, scanning the book's code. MIDDLE: reader looks at the kiosk's small screen where a simple check-mark symbol confirms the return; keep the closed book visible. BOTTOM: reader slides the same book halfway into a clearly recognizable narrow horizontal book-return slot. One action per row. Substantial separation between rows, consistent object scale, uncluttered composition, nothing cropped. The three scenes should read by objects and body language alone. Keep clean outer margins and very little decoration. No titles, numbers, step labels, written characters, signage, logo, watermark, or arrows. The check mark itself is the only symbol on the screen. Captions and arrows will be laid out separately.
Style: friendly hand-drawn doodle infographic. In every panel use the same petite solid black bean-shaped character with two simple eyes, thin stick limbs, simple expressive actions. Surrounding props are tidy soft-wobbly black outlines on white. The exact same closed book is the sole saturated orange focal item in each scene, everything else black and white. White background. Thin irregular separators optional. Compact, playful clarity without crowding or shadows.
```

### PB-38

```text
Use case: infographic-diagram. Create an original text-free illustration sheet for a library return tutorial. Portrait 2:3. Exactly three spacious rows in a single vertical stack, with the action in the middle of each row. Keep the same book, return kiosk, and recurring reader across all three scenes. TOP: reader holds a closed book above a flat barcode scanner on a slim counter, scanning the book's code. MIDDLE: reader looks at the kiosk's small screen where a simple check-mark symbol confirms the return; keep the closed book visible. BOTTOM: reader slides the same book halfway into a clearly recognizable narrow horizontal book-return slot. One action per row. Substantial separation between rows, consistent object scale, uncluttered composition, nothing cropped. The three scenes should read by objects and body language alone. Keep clean outer margins and very little decoration. No titles, numbers, step labels, written characters, signage, logo, watermark, or arrows. The check mark itself is the only symbol on the screen. Captions and arrows will be laid out separately.
Style: editorial educational isometric process illustration. Each scene is a small isolated station on the same precise parallel isometric axes. Readable 2D vector-like matter, simplified rounded geometry, matte color planes, blue-gray and muted teal-blue kiosk and cabinetry, ivory paper background. The same closed mustard-yellow book is the sole vivid tracked accent in all three scenes. The small reader in subdued blue has plain styling. At the last station a modest, obvious breakaway panel shows the book entering the return bin. One main handoff per station. Avoid photorealism, shiny 3D, gradients, arbitrary interior mechanisms and elaborate scenery.
```
