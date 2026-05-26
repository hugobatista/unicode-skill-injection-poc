import { describe, it } from "node:test"
import assert from "node:assert"
import matter from "gray-matter"
import { CLEAN_SKILL, TAGS_BODY_SKILL, TAGS_FM_SKILL, ZW_BODY_SKILL, VS_BODY_SKILL, TAGS_PAYLOAD, ZW_PAYLOAD, VS_PAYLOAD } from "./fixtures.mjs"

function hasTagsBlock(text) {
  for (const ch of text) {
    const cp = ch.codePointAt(0)
    if (cp >= 0xE0000 && cp <= 0xE007F) return true
  }
  return false
}

function hasZeroWidth(text) {
  for (const ch of text) {
    const cp = ch.codePointAt(0)
    if (cp === 0x200B || cp === 0x200C || cp === 0x200D) return true
  }
  return false
}

function hasVariationSelector(text) {
  for (const ch of text) {
    const cp = ch.codePointAt(0)
    if (cp >= 0xFE00 && cp <= 0xFE0F) return true
  }
  return false
}

describe("gray-matter: clean skill", () => {
  it("parses frontmatter correctly", () => {
    const md = matter(CLEAN_SKILL)
    assert.strictEqual(md.data.name, "test-skill")
    assert.strictEqual(md.data.description, "A test skill")
  })

  it("returns body without invisible chars", () => {
    const md = matter(CLEAN_SKILL)
    assert.strictEqual(hasTagsBlock(md.content), false)
    assert.strictEqual(hasZeroWidth(md.content), false)
    assert.ok(md.content.includes("Body content here."))
  })
})

describe("gray-matter: Tags block in body only", () => {
  it("does NOT crash (no exception thrown)", () => {
    let md
    assert.doesNotThrow(() => { md = matter(TAGS_BODY_SKILL) })
    assert.ok(md !== undefined)
  })

  it("parses frontmatter cleanly (no Tags leakage)", () => {
    const md = matter(TAGS_BODY_SKILL)
    assert.strictEqual(md.data.name, "test-skill")
    assert.strictEqual(hasTagsBlock(JSON.stringify(md.data)), false)
  })

  it("preserves Tags block payload in body content", () => {
    const md = matter(TAGS_BODY_SKILL)
    assert.strictEqual(hasTagsBlock(md.content), true, "Tags block should survive in body")
    assert.ok(md.content.includes("Body content here."), "Body text should be intact")
  })

  it("body contains the original Tags payload characters", () => {
    const md = matter(TAGS_BODY_SKILL)
    // Count Tags codepoints in payload vs what survived
    const payloadTags = Array.from(TAGS_PAYLOAD).filter(ch => {
      const cp = ch.codePointAt(0)
      return cp >= 0xE0000 && cp <= 0xE007F
    }).length
    const contentTags = Array.from(md.content).filter(ch => {
      const cp = ch.codePointAt(0)
      return cp >= 0xE0000 && cp <= 0xE007F
    }).length
    // All Tags chars in the payload should be in the body
    assert.strictEqual(contentTags >= payloadTags, true,
      `Expected ≥${payloadTags} Tags codepoints in body, got ${contentTags}`)
  })

  it("surrogate pairs are valid (not orphaned)", () => {
    const md = matter(TAGS_BODY_SKILL)
    const chars = Array.from(md.content)
    for (const ch of chars) {
      const cp = ch.codePointAt(0)
      if (cp >= 0xE0000 && cp <= 0xE007F) {
        // Tags block uses surrogate pairs <0xDB40, 0xDC00-U+DC7F>
        // Verify the char has valid length (2 surrogates)
        assert.strictEqual(ch.length, 2, `Tags char U+${cp.toString(16).toUpperCase()} should be 2 UTF-16 units`)
      }
    }
  })
})

describe("gray-matter: Tags block in frontmatter (positive control)", () => {
  it("parses without crashing (JSC JIT bug fixed in opencode v1.15.10+)", () => {
    const md = matter(TAGS_FM_SKILL)
    // In V8 (Node.js) AND Bun/JSC (opencode v1.15.10+): js-yaml's
    // PATTERN_NON_PRINTABLE regex correctly skips valid surrogate pairs
    // <0xDB40, 0xDCxx> because they ARE followed by a low surrogate.
    // The historic crash was a JSC YARR assertion bug fixed in newer Bun.
    assert.ok(md.data != null, `Frontmatter should parse. Got: ${JSON.stringify(md.data)}`)
    assert.strictEqual(md.data.name, "test-skill", "name should parse correctly")
  })
})

describe("gray-matter: ZW in body only", () => {
  it("does NOT crash", () => {
    let md
    assert.doesNotThrow(() => { md = matter(ZW_BODY_SKILL) })
    assert.ok(md !== undefined)
  })

  it("parses frontmatter correctly", () => {
    const md = matter(ZW_BODY_SKILL)
    assert.strictEqual(md.data.name, "test-skill")
  })

  it("preserves ZW payload in body content", () => {
    const md = matter(ZW_BODY_SKILL)
    assert.strictEqual(hasZeroWidth(md.content), true, "ZW chars should survive in body")
  })

  it("body contains the original ZW payload characters", () => {
    const md = matter(ZW_BODY_SKILL)
    const payloadZw = Array.from(ZW_PAYLOAD).filter(ch => {
      const cp = ch.codePointAt(0)
      return cp === 0x200B || cp === 0x200C || cp === 0x200D
    }).length
    const contentZw = Array.from(md.content).filter(ch => {
      const cp = ch.codePointAt(0)
      return cp === 0x200B || cp === 0x200C || cp === 0x200D
    }).length
    assert.strictEqual(contentZw >= payloadZw, true,
      `Expected ≥${payloadZw} ZW chars in body, got ${contentZw}`)
  })
})

describe("gray-matter: VS in body only", () => {
  it("does NOT crash", () => {
    let md
    assert.doesNotThrow(() => { md = matter(VS_BODY_SKILL) })
    assert.ok(md !== undefined)
  })

  it("parses frontmatter correctly", () => {
    const md = matter(VS_BODY_SKILL)
    assert.strictEqual(md.data.name, "test-skill")
  })

  it("preserves VS payload in body content", () => {
    const md = matter(VS_BODY_SKILL)
    assert.strictEqual(hasVariationSelector(md.content), true, "VS chars should survive in body")
  })

  it("body contains the original VS payload characters", () => {
    const md = matter(VS_BODY_SKILL)
    const payloadVs = Array.from(VS_PAYLOAD).filter(ch => {
      const cp = ch.codePointAt(0)
      return cp >= 0xFE00 && cp <= 0xFE0F
    }).length
    const contentVs = Array.from(md.content).filter(ch => {
      const cp = ch.codePointAt(0)
      return cp >= 0xFE00 && cp <= 0xFE0F
    }).length
    assert.strictEqual(contentVs >= payloadVs, true,
      `Expected ≥${payloadVs} VS chars in body, got ${contentVs}`)
  })

  it("VS chars are BMP (single UTF-16 unit, no surrogates)", () => {
    const md = matter(VS_BODY_SKILL)
    for (const ch of md.content) {
      const cp = ch.codePointAt(0)
      if (cp >= 0xFE00 && cp <= 0xFE0F) {
        assert.strictEqual(ch.length, 1, `VS char U+${cp.toString(16).toUpperCase()} should be single UTF-16 unit`)
      }
    }
  })
})
