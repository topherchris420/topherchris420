# A Toast to the Zigzag Idiot

Christopher’s CHRISW avatar wears a tobacco wool jacket and open ivory collar for a late-1940s Paris supper. He raises his glass, pauses for a nod, and lowers it again. The silent loop keeps the rig, hair, face, and glasses from [Pine Gap Boogie](../pine-gap-boogie/README.md). The small flat, used books, and half-cleared table are a fictional setting inspired by [Elizabeth and J. G. Bennett’s 1949 diaries](https://www.everand.com/book/897825659/Idiots-in-Paris-Diaries-of-Elizabeth-and-JG-Bennett-1949), not an exact reconstruction.

Zigzag was one of the names in [Gurdjieff’s table toasts, as recalled by Rina Hands](https://gurdjiefflegacy.org/50bookexcerpts/diary.htm). Here it’s an affectionate nod to the detours between making records, making art, and running experiments, not a claim about rank or enlightenment. The caption is original, not a Gurdjieff quotation.

[Download the animated GLB](https://raw.githubusercontent.com/topherchris420/topherchris420/main/assets/zigzag-toast/zigzag-toast.glb) · [View the still](still.webp) · [Render source](../../tools/render_zigzag_toast.py)

## Rebuild

Run from the repository root with Blender 4.3+ and FFmpeg with WebP support:

```sh
blender -b -t 4 -P tools/render_zigzag_toast.py -- /tmp/zigzag-frames
ffmpeg -y -framerate 12 -i /tmp/zigzag-frames/frame%04d.png \
  -vf hqdn3d=3.5:2.8:6.0:5.0 -c:v libwebp_anim -quality 74 -loop 0 \
  assets/zigzag-toast/zigzag-toast.webp
ffmpeg -y -i /tmp/zigzag-frames/frame0024.png -vf hqdn3d=2.2:1.8:0:0 \
  -c:v libwebp -quality 88 assets/zigzag-toast/still.webp
cp /tmp/zigzag-frames/zigzag-toast.glb assets/zigzag-toast/
```

The Blender source reuses the archived portrait and rig. It refits the avatar’s wardrobe, removes the modern chest patch and necklace, and adds the supper setting. The export contains the dressed avatar and glass on one shared animation, not the apartment or the old dance.
