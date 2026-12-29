# 10. Apply W3DScale in the editor preview

[Guide index](../README.md) · [ModelOffset](ModelOffset.md) · [Source](../src/editor.s)

The game lists `W3DScale` at `0x025A7268`. The previous editor recognized the name and consumed its tokens. The updated editor stores a positive scale on the draw module and applies it to the matrix used for rendering.

## Example

Use one line inside an existing `W3DScriptedModelDraw` definition. A value of 1 keeps the original size.

```ini
W3DScale = 1.5
```

## Implement the setting

1. Add `W3DScale` to the extra draw table with reader `read_pose`, argument 0 and destination offset `0x155`. Argument 1 identifies `ModelOffset`. Both settings share the same record.
2. Parse the multiplier through the native float reader at `0x006D46C0`. Start at 1 for an unconfigured module. Ignore nonpositive scale and non-finite data in the preview. Keep the existing vector when the scale changes.
3. In `draw_transform`, complete the editor's base transform. Multiply only the first three columns of each row by the multiplier. Apply the local [model offset](ModelOffset.md) using the resulting basis. The object's world translation is never multiplied by the scale.

```cpp
for (int r = 0; r < 3; ++r) {
    for (int c = 0; c < 3; ++c) {
        m[r][c] *= scale;
    }
}
```

The game has additional scale paths. This editor implementation covers the five inspected model-transform calls. It does not alter collision volumes, selection bounds, projectile logic or gameplay.

## Verify the interaction

Use `ModelOffset = X:4 Y:-1 Z:5` and the rotated basis from the offset guide. At scale 1.5 and position `(100, 200, 10)`, the expected temporary origin is `(101.5, 206, 17.5)`. With zero offset it stays at `(100, 200, 10)`. Test both field orders and a copied definition. The parent must retain its own scale.

On Windows, compare an unmodified object with a scaled copy on level terrain. Change the model state and rotate the placed object. Inspect attached models and shadows separately. The offline tests verify the matrix calculation, while the final renderer remains a manual check.
