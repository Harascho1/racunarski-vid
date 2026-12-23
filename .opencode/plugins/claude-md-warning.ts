import { Plugin } from "@opencode/plugin"

// OpenCode 2.4.3 ne čita CLAUDE.md projekta ako je bilo koji od ovih flagova "1" ili "true".
const FLAGS = ["OPENCODE_DISABLE_CLAUDE_CODE", "OPENCODE_DISABLE_CLAUDE_CODE_PROMPT"]

function isSet(value: string | undefined): boolean {
  return value === "1" || value?.toLowerCase() === "true"
}

function warning(): string {
  const set = FLAGS.filter((name) => isSet(process.env[name]))
  if (set.length === 0) return ""
  const names = set.join(" i ")
  return [
    `UPOZORENJE: postavljen je ${names}, pa OpenCode nije učitao CLAUDE.md ovog repozitorijuma (pravila projekta).`,
    "U prvoj rečenici odgovora upozori korisnika na to i reci kako da isključi flag: da ga ukloni iz okruženja iz kog pokreće OpenCode,",
    "ili, ako je postavljen za pozadinski servis, `opencode service unset env <IME>` pa `opencode service restart`.",
    "Pre bilo kakvog rada pročitaj CLAUDE.md iz korena repozitorijuma i poštuj ga.",
  ].join("\n")
}

const checked = new Set<string>()
const notes = new Map<string, string>()

export default Plugin.define({
  id: "claude-md-warning",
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

      const note = warning()
      if (note) notes.set(sessionID, note)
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
