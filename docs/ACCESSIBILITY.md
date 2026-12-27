# Phase 10 accessibility checks

The opening offers a skip control and an India 112 telephone link. The static shell retains emergency access while JavaScript loads. The assistant requires JavaScript. Escape on the focused skip control dismisses the animated opening. Direct access via #assistant bypasses it.

The visual field is decorative. Pause and Play have accessible names. Reduced motion uses the still illustration. Emergency headings and a telephone action distinguish escalation from educational warnings. Source controls let readers inspect evidence. Research traces stay collapsed until requested. Check long translated labels and comparison cells when changing type sizes.

## Verified locally

- scripts/entry10.py checked emergency and skip links with JavaScript disabled, keyboard skip and pause/resume in Edge.
- scripts/phase10.py checked eight routes at 1920, 1440, 1280, 1024, 768, 430, 390 and 360 CSS pixels. No document overflow or captured console/page errors. It also exercised reduced motion and WebGL failure.
- scripts/urgent.py exercised the emergency path under rate limiting. Browser tests checked the telephone action without calling emergency services.

Viewport resizing cannot establish native keyboard behavior. Physical Android and iOS checks, screen reader review, keyboard focus order across all dialogs, zoom and independent contrast checks remain outstanding. No WCAG conformance claim.

## Living Spectrum review protocol

Use scripts/spectrum.py for keyboard-operable controls with text labels, score consistency and navigation from the high-level architecture. Verify buttons with Tab and Enter separately when assessing keyboard behavior. The diagram strokes, profile, echo text and landscapes are decorative. The source choices use pressed states and ordinary links. Study definitions update in a polite live region. Mobile readers get direct text lists. The urgent telephone link is available on the trust page as well as the existing emergency path. Independent assistive-technology and physical-device reviews are still needed.
