import assert from "node:assert/strict"
import { readdir, readFile } from "node:fs/promises"
import { test } from "node:test"
import plugin, { parseSkill } from "./index.js"

const skillsUrl = new URL("./skills/", import.meta.url)

/** Runs the plugin as OpenCode does and returns the skills it registers. */
async function registeredSkills() {
  const added = []
  await plugin.setup({
    skill: { transform: async (callback) => callback({ add: (skill) => added.push(skill) }) },
  })
  return new Map(added.map((skill) => [skill.id, skill]))
}

test("registers every skill folder under the plugin prefix", async () => {
  const folders = await readdir(skillsUrl)
  const skills = await registeredSkills()
  assert.ok(folders.length > 0)
  assert.deepEqual([...skills.keys()].sort(), folders.map((folder) => `cli-tweaks:${folder}`).sort())
})

test("hides exactly the skills that disable model invocation", async () => {
  const skills = await registeredSkills()
  for (const skill of skills.values()) {
    const text = await readFile(skill.path, "utf8")
    const userOnly = /^disable-model-invocation: true$/m.test(text.split("\n---\n")[0])
    assert.equal(skill.autoinvoke === false, userOnly, skill.id)
  }
})

test("joins a folded description and keeps the frontmatter out of the content", () => {
  const text = "---\nname: demo\ndescription: >\n  First line\n  second line.\n---\n\n# Demo\n"
  const skill = parseSkill("demo", "/skills/demo/SKILL.md", text)
  assert.equal(skill.description, "First line second line.")
  assert.equal(skill.content, "# Demo")
})

test("names the file when a skill has no usable frontmatter", () => {
  const path = "/skills/demo/SKILL.md"
  assert.throws(() => parseSkill("demo", path, "# Demo\n"), /\/skills\/demo\/SKILL\.md/)
  assert.throws(() => parseSkill("demo", path, "---\nname: demo\n---\n# Demo\n"), /\/skills\/demo\/SKILL\.md/)
})
