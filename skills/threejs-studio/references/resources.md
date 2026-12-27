# Further resources

State of 27 December 2026.

## Official documentation

three.js publishes an entry page for language models: https://threejs.org/llms.txt. It links to https://threejs.org/docs/llms.txt and https://threejs.org/docs/llms-full.txt. The last word is the source of the installed version in `node_modules/three`.

## Skills and libraries of others

**Ask the user before you install one, and read it first.** Installing downloads foreign code, and an installed skill becomes an instruction that the agent follows.

| Name                                                                                                                  | License    | Gives                                                                                     | Does not give                                                                                                                                                                              |
|-----------------------------------------------------------------------------------------------------------------------|------------|-------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| [CloudAI-X/threejs-skills](https://github.com/CloudAI-X/threejs-skills)                                               | MIT        | current API knowledge for r188, with a list "Common Mistakes" per topic                   | decisions about the look                                                                                                                                                                   |
| [michaelheina/threejs-cinematic-skill-for-agents](https://github.com/michaelheina/threejs-cinematic-skill-for-agents) | MIT        | a post chain, camera language, golden hour light, and the source of two complete trailers | modeling of water, rock, cloth, trees and characters. Its numbers belong to its own scenes, so tune them anew. The text and the sample code differ in places. It bundles with a build step |
| [gaussian-splat-lite](https://www.npmjs.com/package/gaussian-splat-lite)                                              | Apache-2.0 | Gaussian splat scenes on WebGPU and WebGL 2; shapes that recolor or hide parts of a scan  | portals between scans and physics per splat                                                                                                                                                |

three r188 also holds a splat loader of its own for `WebGPURenderer`: `three/addons/objects/GaussianSplat.js`.

A look skill gives a look and no geometry. Plan the hero and the shapes as separate work.

## A recipe that agrees with this skill

A [post on X of 5 December 2026](https://x.com/AndrFelipe45548/status/2129240613082030090) describes the same order for such videos: work on the character first, give it bones, test it several times, and build the scene after that. The scene starts simple with ground, stands and lights. It names the light as the step that makes the video beautiful, and adds weather, camera blur and a film grade last.
