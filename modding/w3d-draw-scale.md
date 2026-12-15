# Per-draw visual scaling with W3DScale

**Reference release:** `Ennorath_Engine_Upgrade_Three_Test.zip`

## Purpose

Scale the rendered model of a draw module without assigning a new global object Scale. Useful when the visual proportions of individual model components need adjustment independently of the object.

## INI configuration

Add the following to the existing model draw block:

```ini
Draw = W3DScriptedModelDraw ModuleTag_DRAW
    W3DScale = 1.5
    ; Keep the existing ModelConditionState and animation definitions.
End
```

1.5 makes the model 150% of its normal drawn scale; 1.0 is neutral. Omit the field for normal behavior. Do not create a second draw block just to set this value.

This is not a collision geometry, locomotor, selection size, weapon range or health adjustment. Check attachment bones, effects and alternate model conditions visually.

## Engine implementation

Register a float named W3DScale in the native shared W3D model-draw field table; initialize it to 1.0; incorporate it into the render-side model-scale routines. Use the existing draw_module_scale implementation with keyword W3DScale instead of introducing a second global Scale field.

The reference builder uses the library's original table and instruction-anchor checks and preserves unrelated fields. It widens the draw birth/fade default and redirects the render call sites exposed by DrawModuleScalePatch.

## Test

Apply 0.75, 1.0 and 1.5 in turn to an otherwise unchanged object. Compare the rendered model, collision/selection behavior, transformations, and newly built and already displayed units. Change graphics quality and reload a match.

## Implementation references

`sage_patch.patches.render.draw_module_scale`; `work/engine_upgrade_three/build.py` and `verify.py`. Faramir was used as the model-scale demonstration.

## Verification status

Implementation inspected in the saved build sources; live regression testing is still recommended.
