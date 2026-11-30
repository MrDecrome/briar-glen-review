// 0.5.4b surface-detail overlays, composited over SpriteKiln state renders.
use("pico8")
pal({ k: "#1a1220", d: "#3a2618", r: "#6e1414", y: "#d8a020", w: "#fff4e0" })

sprite("grill", { w: 16, h: 16 },
  line(2, 12, 12, 2, "k"), line(5, 14, 14, 5, "k"),
  line(2, 8, 8, 2, "d"), line(8, 14, 14, 8, "d"))

sprite("crack", { w: 16, h: 16 },
  line(8, 1, 6, 5, "k"), line(6, 5, 9, 8, "k"), line(9, 8, 7, 12, "k"), line(7, 12, 8, 15, "k"),
  px(5, 4, "d"), px(10, 9, "d"))

sprite("smoke", { w: 16, h: 16 },
  circ(8, 10, 3, "d"), circ(6, 6, 2, "d"), circ(10, 4, 2, "d"), px(8, 2, "d"))