# ModelOffset — move the main model in local coordinates

Use `ModelOffset` when a unit’s feet sink into the ground, a prop floats above a platform or a mesh sits off-center. The field belongs to the **draw module**. Without an offset, the draw code keeps the normal model origin. Without an offset, the draw code keeps the normal model origin. The engine offsets its rendered transform while leaving the simulated object at its original position.

## Raise a model by five units

Open the object’s existing `W3DScriptedModelDraw` block and add the `ModelOffset` line directly inside it. Keep the existing tag, model and animation states. The surrounding lines show the nesting.

```ini
Draw = W3DScriptedModelDraw ModuleTag_01
    ModelOffset = X:0 Y:0 Z:5

    DefaultModelConditionState
        Model = MyModel
    End
End
```

Replace `MyModel` with the existing model name. The setting applies to the draw module across its model states. For an object with multiple draw modules, edit the one that renders the mesh you want to move.

## Choose the coordinates

Supply all three labeled values in `X Y Z` order. Use signed numbers and a decimal point for fractions. These are model-space distances. Use one of the following lines at a time.

| Desired change | INI line |
|---|---|
| Return to the model origin | `ModelOffset = X:0 Y:0 Z:0` |
| Raise the model by 5 on level ground | `ModelOffset = X:0 Y:0 Z:5` |
| Lower it by 5 | `ModelOffset = X:0 Y:0 Z:-5` |
| Shift along positive local X | `ModelOffset = X:4 Y:0 Z:0` |
| Shift along negative local Y | `ModelOffset = X:0 Y:-3 Z:0` |
| Combine horizontal and vertical adjustments | `ModelOffset = X:2.5 Y:-1 Z:0.75` |

**X and Y follow the model’s orientation.** The asset’s export orientation determines which direction looks forward or sideways. Positive local Z moves up on an upright model. A tilted model can have a tilted local Z axis.

To find the correct horizontal direction, set only `X:5` and face the unit in two different directions. Restore X to zero, repeat with `Y:5`, then choose the signs and distances you need. If the mesh is 2.5 units too high on level ground, start with `Z:-2.5`.

## How the engine applies the offset

The parser reads three floating-point values and stores them with the draw module’s extra settings. The draw code obtains the regular transform first. For each of its three rows it adds the dot product of the row’s basis and the local offset to the translation column.

```cpp
// Pseudocode. Start with a fresh base transform for each draw.
Matrix3x4 m = getBaseDrawTransform();
for (int row = 0; row < 3; ++row) {
    m[row][3] += m[row][0] * offset.x
               + m[row][1] * offset.y
               + m[row][2] * offset.z;
}
drawModel(m);
```

For example, take an object at `(100, 200, 0)` with an identity basis and offset `(4, 0, 5)`. The rendered origin becomes `(104, 200, 5)`. If the basis rotates local +X onto world +Y, the rendered origin becomes `(100, 204, 5)`. Both cases keep the logical origin at `(100, 200, 0)`.

When porting this code, apply the translation once to a fresh matrix. Reusing the previous frame’s adjusted matrix would move the model farther every frame.

## Choose the correct field

| What should move? | Setting or mechanism |
|---|---|
| Main mesh in this draw module | `ModelOffset` inside `W3DScriptedModelDraw` |
| One attached accessory | `Offset` inside that accessory’s `AttachModel` block |
| Spawned riders on a moving carrier | [AttachToObject](AttachToObject.md) and [spawn bones](SpawnPointBoneName.md) |
| The object’s collision footprint | Review the object’s geometry settings separately |

## Check the result

- Compare `Z:0` and `Z:5` on flat terrain. Keep the camera and facing fixed.
- Rotate, move and stop the unit. Switch between idle, attack and damaged states. Check for drift and misalignment.
- Verify selection, collision and pathing against an unchanged copy. The offset routine writes the draw transform. It does not rewrite the object’s geometry fields.
- Check weapon flashes, projectiles, shadows and attachments individually. Effects that use world coordinates can line up differently from effects that follow bones.
- If only one component moves, check which draw module owns each component. To undo the change, restore the previous line or use an explicit zero vector.

The [build reference](BuildReference.md#model-transform) lists the parser and transform addresses for this build.

[All engine upgrades](README.md) · [Build reference](BuildReference.md)
