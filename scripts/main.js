const MODULE_ID = "gmj-miami-dice";
const SYSTEM = { id: MODULE_ID, name: "GM Jeremy's Miami Dice" };
const FACES = `modules/${MODULE_ID}/faces`;

/*
 * Neon Miami dice. Each face is its own image (tools/build_faces.py): black
 * upper halves with neon cyan numbers and hot-pink Miami scenes below (palms,
 * skyline, striped sun, art-deco building, cyan water), plus pale pink-white
 * faces whose pink/cyan stripes are painted in 3D on the Dice So Nice! meshes
 * so they line up across edges. Pink chrome edges, plain finish.
 * The d4 uses cyan text numbers over a sunset-over-water texture.
 */
const DICE = {
  d6:   ["1", "2", "3", "4", "5", "6"],
  d8:   ["1", "2", "3", "4", "5", "6", "7", "8"],
  d10:  ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"],
  d12:  ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"],
  d20:  Array.from({ length: 20 }, (_, i) => String(i + 1)),
  d100: ["10", "20", "30", "40", "50", "60", "70", "80", "90", "00"]
};

Hooks.once("diceSoNiceReady", async (dice3d) => {
  dice3d.addSystem(SYSTEM, "default");

  const base = {
    category: "GM Jeremy's Miami Dice",
    edge: "#f2c6e6",
    material: "plastic",
    visibility: "hidden"
  };
  dice3d.addColorset({ ...base, name: `${MODULE_ID}-faces`, description: "Miami Faces",
    background: "#0c0a12", foreground: "#28dcf5", outline: "#0a0e28", texture: "none" }, "default");

  await dice3d.addTexture(`${MODULE_ID}-d4`, {
    name: "Miami d4 Scene",
    composite: "source-over",
    source: `modules/${MODULE_ID}/textures/d4-scene.png`,
    bump: "",
    material: "plastic"
  });
  dice3d.addColorset({ ...base, name: `${MODULE_ID}-d4`, description: "Miami d4",
    background: "#0c0a12", foreground: "#28dcf5", outline: "#0a0e28", texture: `${MODULE_ID}-d4` }, "default");

  await dice3d.addDicePreset({ type: "d4", labels: ["1", "2", "3", "4"], system: SYSTEM.id, colorset: `${MODULE_ID}-d4` });
  for (const [type, labels] of Object.entries(DICE)) {
    await dice3d.addDicePreset({
      type,
      labels: labels.map(l => `${FACES}/${type}/${l}.png`),
      system: SYSTEM.id,
      colorset: `${MODULE_ID}-faces`
    });
  }
});
