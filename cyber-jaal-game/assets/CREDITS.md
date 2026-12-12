# 3D asset credits

Every 3D asset in this folder is **CC0 (public domain)**. Anyone may use these files for free, forever, including commercially, and no attribution is required. They are credited here anyway.

## Poly Haven (https://polyhaven.com), CC0

**Textures (`t/`).** Each texture comes as diffuse, normal and ARM (AO/roughness/metal) maps, resized to 1024/512 px:

| Texture | Texture | Texture |
|---|---|---|
| road_damaged_clean | concrete_pavement | sparse_grass |
| park_dirt | painted_plaster_wall | peeling_painted_wall |
| plaster_brick_01 | white_stucco | brushed_concrete |
| rusted_shutter | dirty_concrete | floor_tiles_06 |
| concrete_floor | rusty_corrugated_iron | painted_brick |

**Skies (`sky/`).** Each is a 2k JPG that is used both as the background and as the scene's image-based light:

- belfast_sunset_puresky
- qwantani_dusk_2_puresky
- qwantani_night_puresky

**Models (`m/`).** These were simplified, compressed (meshopt) and stored as glTF JSON with embedded data for the web:

| Model | Model | Model |
|---|---|---|
| plastic_monobloc_chair_01 | brass_diya_lantern | ceiling_fan |
| wall_clock | street_lamp_02 | metal_trash_can |
| utility_box_01 | concrete_road_barrier | security_light |
| metal_office_desk | classic_laptop | modern_arm_chair_01 |
| mounted_fluorescent_lights | security_camera_01 | Rockingchair_01 |
| planter_box_01 | barrel_stove | old_tyre |
| covered_car | exterior_aircon_unit | CoffeeTable_01 |

## Quaternius (https://quaternius.com), CC0

- `ch/worker.json`: the animated "Worker" man, from the Ultimate Animated Character pack. The game re-dresses it per role (trousers, kurti, cap, belt, hair).

## Code libraries (`../js/lib/`), MIT

The game uses these three.js r128 add-ons: GLTFLoader, SkeletonUtils, BufferGeometryUtils and meshopt_decoder.

Buildings, roads, poles, wires, trees, jeeps and the auto-rickshaw are generated in code (`js/game.js`) and use the textures listed above.

## Brand (`brand/tg-shield.png`, `icon/`)

The Tech Guardians shield logo belongs to Tech Guardians (techguardians.in), the game's publisher. It is not under a free licence: it is used here by its owner, and is not covered by the free licences above.
