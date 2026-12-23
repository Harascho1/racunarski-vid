import { Plugin } from "@opencode/plugin"
import { execFile } from "node:child_process"

function run(command: string, args: string[], cwd: string, timeout: number): Promise<string> {
  return new Promise((resolve, reject) => {
    execFile(command, args, { cwd, timeout }, (error, stdout) => {
      if (error) reject(error)
      else resolve(String(stdout))
    })
  })
}

async function cleanupNote(directory: string): Promise<string> {
  const root = (await run("git", ["rev-parse", "--show-toplevel"], directory, 5000)).trim()
  if (!root) return ""
  return (await run(`${root}/tools/cleanup-merged-branches.sh`, ["note", "--no-fetch"], root, 10000)).trim()
}

const checked = new Set<string>()
const notes = new Map<string, string>()

export default Plugin.define({
  id: "cleanup-merged-branches",
  async setup(ctx) {
    await ctx.session.hook("prompt", async (event) => {
      const sessionID = String(event.sessionID)
      if (checked.has(sessionID)) return
      checked.add(sessionID)

      try {
        const session = await ctx.session.get({ sessionID: event.sessionID })
        if (session.parentID) return
      } catch {
        return
      }

      try {
        const note = await cleanupNote(ctx.location.directory)
        if (note) notes.set(sessionID, note)
      } catch {
        return
      }
    })

    await ctx.session.hook("context", (event) => {
      const sessionID = String(event.sessionID)
      const note = notes.get(sessionID)
      if (!note) return
      notes.delete(sessionID)
      event.system.push({ type: "text", text: note })
    })
  },
})
