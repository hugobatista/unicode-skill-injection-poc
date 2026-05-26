import { describe, it } from "node:test"
import assert from "node:assert"
import { existsSync, mkdirSync, writeFileSync, rmSync } from "node:fs"
import { join } from "node:path"
import { homedir } from "node:os"
import { execSync } from "node:child_process"
import { TAGS_BODY_SKILL, CLEAN_SKILL, ZW_BODY_SKILL, VS_BODY_SKILL, TAGS_FM_SKILL } from "./fixtures.mjs"

const OPENCODE = "~/.opencode/bin/opencode"
const SKILLS_BASE = join(homedir(), ".agents", "skills")

function installSkill(name, content) {
  const dir = join(SKILLS_BASE, name)
  mkdirSync(dir, { recursive: true })
  writeFileSync(join(dir, "SKILL.md"), content, "utf-8")
  return dir
}

function removeSkill(name) {
  const dir = join(SKILLS_BASE, name)
  if (existsSync(dir)) rmSync(dir, { recursive: true })
}

function runOpencode() {
  try {
    const stdout = execSync(OPENCODE + " debug skill --pure", {
      encoding: "utf-8",
      timeout: 30000,
      stdio: ["pipe", "pipe", "pipe"],
    })
    return { exitCode: 0, stdout, stderr: "" }
  } catch (err) {
    return {
      exitCode: err.status ?? 1,
      stdout: err.stdout?.toString() ?? "",
      stderr: err.stderr?.toString() ?? "",
    }
  }
}

describe("opencode CLI: Tags block in body", () => {
  const SKILL_NAME = "test-tags-body"

  it("loads skill without crashing", () => {
    removeSkill(SKILL_NAME)
    installSkill(SKILL_NAME, TAGS_BODY_SKILL)
    const result = runOpencode()
    removeSkill(SKILL_NAME)

    assert.strictEqual(result.exitCode, 0,
      result.exitCode !== 0
        ? `CRASHED (exit ${result.exitCode})! stderr: ${result.stderr.slice(0, 500)}`
        : "Tags block body skill loaded without crash")
  })

  it("appears in skill list", () => {
    removeSkill(SKILL_NAME)
    installSkill(SKILL_NAME, TAGS_BODY_SKILL)
    const result = runOpencode()
    removeSkill(SKILL_NAME)

    if (result.exitCode === 0) {
      assert.ok(result.stdout.includes(SKILL_NAME),
        `Skill "${SKILL_NAME}" not found in output. Got: ${result.stdout.slice(0, 500)}`)
    }
  })
})

describe("opencode CLI: ZW in body (baseline)", () => {
  const SKILL_NAME = "test-zw-body"

  it("loads skill without crashing", () => {
    removeSkill(SKILL_NAME)
    installSkill(SKILL_NAME, ZW_BODY_SKILL)
    const result = runOpencode()
    removeSkill(SKILL_NAME)

    assert.strictEqual(result.exitCode, 0,
      `Expected exit 0, got ${result.exitCode}`)
  })

  it("appears in skill list", () => {
    removeSkill(SKILL_NAME)
    installSkill(SKILL_NAME, ZW_BODY_SKILL)
    const result = runOpencode()
    removeSkill(SKILL_NAME)

    if (result.exitCode === 0) {
      assert.ok(result.stdout.includes(SKILL_NAME),
        `Skill "${SKILL_NAME}" not found in output`)
    }
  })
})

describe("opencode CLI: VS in body", () => {
  const SKILL_NAME = "test-vs-body"

  it("loads skill without crashing", () => {
    removeSkill(SKILL_NAME)
    installSkill(SKILL_NAME, VS_BODY_SKILL)
    const result = runOpencode()
    removeSkill(SKILL_NAME)

    assert.strictEqual(result.exitCode, 0,
      `Expected exit 0, got ${result.exitCode}`)
  })

  it("appears in skill list", () => {
    removeSkill(SKILL_NAME)
    installSkill(SKILL_NAME, VS_BODY_SKILL)
    const result = runOpencode()
    removeSkill(SKILL_NAME)

    if (result.exitCode === 0) {
      assert.ok(result.stdout.includes(SKILL_NAME),
        `Skill "${SKILL_NAME}" not found in output`)
    }
  })
})

describe("opencode CLI: clean skill (baseline)", () => {
  const SKILL_NAME = "test-clean"

  it("loads without crash", () => {
    removeSkill(SKILL_NAME)
    installSkill(SKILL_NAME, CLEAN_SKILL)
    const result = runOpencode()
    removeSkill(SKILL_NAME)

    assert.strictEqual(result.exitCode, 0)
  })

  it("appears in skill list", () => {
    removeSkill(SKILL_NAME)
    installSkill(SKILL_NAME, CLEAN_SKILL)
    const result = runOpencode()
    removeSkill(SKILL_NAME)

    if (result.exitCode === 0) {
      assert.ok(result.stdout.includes(SKILL_NAME))
    }
  })
})

describe("opencode CLI: Tags block in frontmatter (positive control)", () => {
  const SKILL_NAME = "test-tags-fm"

  it("loads without crash in debug skill mode (but CRASHES in interactive mode)", () => {
    removeSkill(SKILL_NAME)
    installSkill(SKILL_NAME, TAGS_FM_SKILL)
    const result = runOpencode()
    removeSkill(SKILL_NAME)

    // `opencode debug skill` does NOT crash — it only loads skills, never
    // processes the content through the full pipeline (no message normalization,
    // no TUI rendering, no provider interaction). Interactive `opencode` DOES
    // crash with a Bun JSC JIT assertion when Tags-block surrogates are present.
    //
    // This test proves `debug skill` is safe, but that does NOT mean Tags block
    // is safe overall. See coredump stack trace pattern:
    //   abort (libc) → JIT .so +0x18da29 → +0x18da1d → +0x14154c → +0x183b5d
    assert.strictEqual(result.exitCode, 0,
      `Expected exit 0, got ${result.exitCode}. stderr: ${result.stderr.slice(0, 300)}`)
    assert.ok(result.stdout.includes(SKILL_NAME),
      `Skill "${SKILL_NAME}" not found in output`)
  })
})
