# What the results mean for part quality

The model only calculates temperatures and crystallinity. The points below link these results to part quality. Each point first gives the **calculated result** and then the **interpretation** from the literature, which the model does not calculate.

## 1. iPP: skin and core
- Calculated: local cooling rate when the centre passes T_c is 6.4 °C/s; at 0.5H 13 °C/s; at 0.9H 175 °C/s; very close to the wall 10³–10⁴ °C/s (figure F4). A DSC scan uses about 0.17 °C/s.
- Calculated: crystallization starts at the wall and moves inward: 0.21 s at 0.9H, 4.1 s at 0.5H, 7.1 s at the centre (F3).
- Interpretation: the fast-cooled skin gets many small spherulites and lower crystallinity; the slow core gets larger spherulites. Shear during filling also gives oriented structures in the skin; the model has no flow, so it cannot show this.
- Limitation: the final crystallinity and T_c are the same everywhere. Moving T_c from 115 to 95 °C increases t_eject by 14 %.

## 2. PC: glassy skin
- Calculated: the T_g front reaches 0.9H after 0.42 s, 0.5H after 4.7 s and the centre after 6.0 s. At t = 2 s the centre is 162 K hotter than the wall.
- Interpretation: there is no crystallization, but the skin becomes glassy in less than a second while the core is still molten. Chain orientation from filling is frozen in the skin.

## 3. Residual stress
- Calculated: large temperature differences through the thickness (F2); skin and core solidify about 6–7 s apart.
- Interpretation: the skin solidifies first and forms a stiff shell. When the core cools later and shrinks, it pulls on the skin: compression at the surface, tension in the core. A colder mold makes this stronger. This matters most for PC (stress cracking), which is why PC is molded in a hot mold.

## 4. Shrinkage
- Calculated: mean temperature at ejection is 71 °C for iPP and 116 °C for PC.
- Interpretation: iPP shrinks much more than PC because crystals pack densely. A part that is ejected hotter shrinks more outside the mold. The size of the shrinkage needs a pvT model and the packing pressure, which are not in this model.

## 5. Warpage
- Calculated: a 10 °C change of mold temperature changes the cooling time by about 9 %; t ∝ s².
- Interpretation: if the two mold halves have different temperatures, one side cools faster and the part bends. At ribs and corners the thick region cools later (F9, F10), which can give sink marks and warpage.

## 6. Price of a shorter cycle
| Change | Gain in cooling time | Possible quality cost |
|---|---|---|
| Colder mold (−10 °C) | −9 % | iPP: lower crystallinity, more post-mold shrinkage; PC: higher internal stress |
| Colder melt (−15 °C) | −4 to −5 % | harder filling, weld lines, short shots |
| Thinner wall (2 → 1.5 mm) | −44 % | lower stiffness, higher filling pressure |
| Good contact (high h_c) | avoids the +44 % loss | needs higher packing pressure |
