# What the bench should compute (my notes, so we agree on the numbers)

Quasi-static, no dynamics engine. Millimetres, seconds, newtons, kilograms; g = 9.81 m/s^2.
- Both fingers start at +/- opening/2 on the gripper x axis and move inward at finger_speed. A finger touches the
  item when it reaches the item's extent along gripper x (box: rotated footprint; cylinder/sphere: radius; mesh: the
  scan's vertices, i.e. its convex hull). The item does not rotate.
- If one finger touches first, it pushes the item along x at finger speed until the other finger touches. Push
  force = table friction x m x g.
- After both touch, each finger squeezes on: force = pad stiffness (N/mm, materials.csv) x squeeze travel, until the
  force limit.
- Lift: it slips when 2 x mu(pad, surface) x force limit < m x (g + lift_accel). Report the margin
  2 mu F / (m (g + a)).
- The item only counts if it overlaps the pads: |y| within pad_width/2 and z between the pad tips and pad_height
  above them.
