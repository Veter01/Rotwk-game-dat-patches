# 9. Apply ModelOffset to the draw matrix

[Guide index](../README.md) · [W3DScale](W3DScale.md) · [Assembly](../src/editor.s)

The supplied game registers `ModelOffset` at `0x025A7278`. The input editor can parse the vector, but its compatibility rule writes to temporary memory. The update retains the vector for the draw module and adds the local displacement when a temporary draw matrix is ready.

## Example

Inside an existing `W3DScriptedModelDraw` block, add the following line at the same level as `DefaultModelConditionState`.

```ini
ModelOffset = X:4 Y:-1 Z:5
```

Use all three labeled coordinates in order. The offset is local to this draw module. The separate `Offset` field inside an `AttachModel` block retains its existing reader.

## Retain the settings

1. The native binder at `0x009254B0` already registers a 57-field table. Redirect its call at `0x009254BD` to `bind_draw` at `0x0255812D`. Bind the original table, then add the two-row draw extension at `0x02558A70`. The original table remains available to the compatibility matcher.
2. The draw-data layout places `BirthFadeAdditive` at `+0x154` and `StaticSortLevelWhileFading` at `+0x158`. Use the three bytes in between for a two-byte index and the byte tag `0xA6`. At `0x00924FA3` replace the original one-byte clear with a call that initializes the entire four-byte group. The adjacent sort level stays untouched.
3. `read_pose` at `0x0255817D` receives the address of the three-byte field. Read the vector into a local copy using `0x006D5320`. Preserve the scale from an existing record, or use 1 for a new record.
4. Store the four floats in the process-local `.wbpose` section. Reuse an identical record. When a copied module changes one value, assign a different index to the copy and leave the previous record intact.

Index zero means no setting. There are up to 65,535 distinct nonzero records in one session. At capacity, a new unmatched value leaves the prior setting unchanged. A missing tag or invalid index leaves the original matrix unchanged. Indices stay in editor memory and are never written by the patch to a map.

## Transform a local offset

The game uses a wrapper at `0x014B063D`. In the editor, the five corresponding call sites are `0x0092C389`, `0x00939A08`, `0x0093A20F`, `0x0093FD6E` and `0x0094B306`. Each now calls `draw_transform` at `0x0255824F`.

First call the original routine at `0x0092ADD0`. Obtain the draw data from `[this + 4]` and check the record. Apply the optional scale, then calculate the following expression for each row of the fresh 3 × 4 matrix.

```cpp
for (int r = 0; r < 3; ++r) {
    m[r][3] += m[r][0] * x + m[r][1] * y + m[r][2] * z;
}
```

Only the temporary render matrix changes. The patch leaves the logical position, collision geometry and map writer intact.

## Verify

At scale 1, use a base position of `(100, 200, 10)`. With an identity basis, the example yields `(104, 199, 15)`. Turn local +X toward world +Y by 90 degrees. The expected origin becomes `(101, 204, 15)`. Repeated draws from the same base should produce the same result. These numbers were checked in x86 emulation. Compare the image on Windows with a known asset before relying on final visual alignment.
