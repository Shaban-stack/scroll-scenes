# scroll-scenes

Procedural Blender scenes rendered to image sequences for scroll-driven wedding invitation backgrounds.
Each `tools/blender/<scene>.py` builds a scene from code and renders 180 frames in portrait (540x960) and landscape (960x540).

Render in GitHub Actions: `gh workflow run render.yml -f scene=<scene> -f name=<name>` (add `-f frames=0,90,179` for a quick test).
