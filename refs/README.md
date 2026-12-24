# Your reference pictures go here

They are not uploaded: git ignores everything in this folder except this file. The scripts expect these names:

| File | What it shows | Used for |
|---|---|---|
| `bone1.png` | head sheet: front and exact side view, at the same scale | face fit, face colour, hair outline |
| `bone2.png` | full body: front, side and back, standing straight, at the same scale | body and clothes measurements |
| `bone3.png` | close-ups: eye, lips, cloth, lace | looked at, never read by the code |
| `bone4.png` | a nice three-quarter picture | third view for the face fit, and the mood |

What makes a good set:

- Front and side views without perspective, level with the eyes. These matter more than anything else.
- Even light, plain background, neutral face, mouth nearly closed.
- Hair out of the eyes in at least one view. Hidden parts have to be guessed.
- The bigger the face, the better. Ours was about 250 pixels wide, and the skin is a little soft because of it.

The picture sizes and crop boxes in the scripts match our pictures. See "Your own character" in [PLAYBOOK.md](../PLAYBOOK.md).
