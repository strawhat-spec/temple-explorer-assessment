# Temple Explorer: art test report

## AI use
AI (Claude) wrote the Blender Python scripts that created the environment, character, textures, rig, animations and video, and it wrote this report. I directed the work in steps and reviewed previews. AI use was approved by the company.

## Downloaded assets
None. No downloaded models, textures or animations. Software used: Blender (Python module) and ffmpeg.

## Contents
- Environment: floor tile, wall, mirrored doorway, pillar, assembled 6 x 6 m room, one 256 px palette texture
- Character: 4,852 triangles, 12 bones, one 256 px palette texture
- Animations (30 fps): Idle (frames 1-61), Walk (1-31), Run (1-21), all in place
- Props: modular 2 m border block, rocks and ground plants
- Extra props: torches, treasure chest, pots and a sun floor tile
- Bonus (separate file): two rooms joined by a doorway, temple_bonus_two_rooms.blend
- Video: about 7 seconds (idle, walk, run), close-up follow camera, 15 fps

## Known limitations
- The character is built from simple shapes and is less polished than the reference sheet.
- Each part follows one bone (rigid skinning), so joints can show seams.
- The sun panel appears on both walls.
