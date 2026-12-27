# Hero first: the turntable

Build a character, a vehicle or a single main object alone, before the scene around it. Scene light, haze and post effects hide flaws, and neutral light shows them.

Hands and arms go wrong most often: the far arm reaches through the body, the hand misses the object it holds, or the object covers the face. Found late, such a flaw costs a rebuild of the arms in a finished scene.

For a character, work in this order: body, joints, a few test poses, and only then the scene.

## Look at it

Pass the object as `hero` to `createStage`, and an object such as the hand as `closeUp`.

| URL                       | Shows                                                  |
|---------------------------|--------------------------------------------------------|
| `?view=turntable`         | neutral light, slow turn                               |
| `?view=front`             | a fixed side; also `side`, `back`, `top` and `quarter` |
| `?view=front&close=1`     | near the `closeUp` object: a hand, a wrist, a joint    |
| `?view=side&silhouette=1` | a black shape on white                                 |

`t` works here too and freezes a pose. All five sides come on one sheet:

```bash
node <skill>/scripts/studio.mjs shoot --views --at 0,2,4 --out shots/hero
node <skill>/scripts/studio.mjs shoot --views --query "close=1" --out shots/hero-close
node <skill>/scripts/studio.mjs shoot --views --query "silhouette=1" --out shots/hero-shape
```

The hero enters the scene after it passes its list below. Then look at a close shot of it in the hero frame again.

## Character

Check every pose and every change of pose, from the front and from the side:

- The arm reads as one line from shoulder to hand. The shoulder sits in the right place, and the elbow bends the right way.
- The hand really holds the object. The fingers touch it, and it does not float.
- No limb passes through the body or the object. One side is not enough: a limb that enters the body from the front shows only from the side.
- The pose leaves the face free. Eyes, nose and mouth are visible in the hero frame.
- The two hands read as two shapes and not as one lump.
- No change of pose jumps. Step through it with `--at 6,6.1,6.2,6.3`.
- The limb is long enough at every moment and never stretches to reach its target.

Compute the arm from its target: first the point that the hand holds, then wrist, elbow and shoulder. This gives fewer errors than angles written pose by pose. A test that steps through the whole motion and measures the distance between limb and body helps too. It supports your eye and does not replace it.

## Vehicle

- The black silhouette alone tells which vehicle it is.
- The wheel arches are cut into the body. No wheel sits inside the body or in the air.
- Windows and lamps exist and sit in the right place. At night the lamps light the scene.
- The wheels turn along the way the vehicle moves, at a speed that fits: `angle = distance / radius`.
- The front wheels steer in a bend.
- The body leans outwards in a bend and forwards under braking. A vehicle that never leans looks like a toy.
- The tires touch the ground, and a contact shadow lies under them.
