# A Toast to the Zigzag Idiot

Christopher’s existing CHRISW avatar puts the dance aside, raises a small glass, pauses for a nod, and lowers it again. The silent loop uses the same rig and likeness as [Pine Gap Boogie](../pine-gap-boogie/README.md).

Zigzag was one of the names in [Gurdjieff’s table toasts, as recalled by Rina Hands](https://gurdjiefflegacy.org/50bookexcerpts/diary.htm). Here it’s an affectionate nod to the detours between making records, making art, and running experiments, not a claim about rank or enlightenment. The caption is original, not a Gurdjieff quotation.

[Download the animated GLB](https://raw.githubusercontent.com/topherchris420/topherchris420/main/assets/zigzag-toast/zigzag-toast.glb) · [View the still](still.webp) · [Render source](../../tools/render_zigzag_toast.py)

## Rebuild

Run from the repository root with Blender 4.3+ and FFmpeg with WebP support:

```sh
blender -b -t 4 -P tools/render_zigzag_toast.py -- /tmp/zigzag-frames
ffmpeg -y -framerate 12 -i /tmp/zigzag-frames/frame%04d.png \
  -vf hqdn3d=2.2:1.8:4.0:3.0 -c:v libwebp_anim -quality 79 -loop 0 \
  assets/zigzag-toast/zigzag-toast.webp
ffmpeg -y -i /tmp/zigzag-frames/frame0024.png -vf hqdn3d=2.2:1.8:0:0 \
  -c:v libwebp -quality 88 assets/zigzag-toast/still.webp
cp /tmp/zigzag-frames/zigzag-toast.glb assets/zigzag-toast/
```

The Blender source reuses the archived portrait mesh and textures. It only adds the glass, pose and lighting. The export contains the avatar and glass on one shared animation, not the room or the old dance.
