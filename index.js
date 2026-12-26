import { readdir, readFile } from "node:fs/promises"
import { join } from "node:path"
import { fileURLToPath } from "node:url"
import { parse } from "yaml"

const skillsRoot = fileURLToPath(new URL("./skills", import.meta.url))
const skillPattern = /^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$/

/**
 * Turns the text of a SKILL.md file into the skill record that OpenCode registers.
 * The id carries the plugin prefix, so it never replaces a skill the user already has.
 */
export function parseSkill(folder, path, text) {
  const match = skillPattern.exec(text)
  if (!match) throw new Error(`cli-tweaks: ${path} has no frontmatter`)
  const frontmatter = parse(match[1])
  if (!frontmatter?.description) throw new Error(`cli-tweaks: ${path} has no description`)
  const id = `cli-tweaks:${folder}`
  const skill = { id, name: id, description: frontmatter.description.trim(), path, content: match[2].trim() }
  // OpenCode hides a skill from the model only when autoinvoke is false.
  if (frontmatter["disable-model-invocation"] === true) skill.autoinvoke = false
  return skill
}

/** Reads every skill folder below root. */
export async function loadSkills(root = skillsRoot) {
  const entries = await readdir(root, { withFileTypes: true })
  const folders = entries.filter((entry) => entry.isDirectory()).map((entry) => entry.name)
  return Promise.all(
    folders.map(async (folder) => {
      const path = join(root, folder, "SKILL.md")
      return parseSkill(folder, path, await readFile(path, "utf8"))
    }),
  )
}

export default {
  id: "cli-tweaks",
  async setup(ctx) {
    const skills = await loadSkills()
    await ctx.skill.transform((editor) => {
      for (const skill of skills) editor.add(skill)
    })
  },
}
