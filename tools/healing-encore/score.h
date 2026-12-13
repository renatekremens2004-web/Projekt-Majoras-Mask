#ifndef HEALING_ENCORE_SCORE_H
#define HEALING_ENCORE_SCORE_H

/* One entry for every piano attack, sorted by start_ms. Hand0 is treble. */
typedef struct {
    unsigned int start_ms;
    unsigned short duration_ms;
    unsigned char pitch;
    unsigned char hand;
} HealingScoreEvent;
_Static_assert(sizeof(HealingScoreEvent) == 8, "piano score event size");

/* Original PAL MM graphics, copied verbatim; source provenance in icons.json. */
#define HEALING_UI_ICONS 0x0000
#define HEALING_UI_CLEF 0x0500
#define HEALING_UI_STAFF 0x0600
#define HEALING_UI_TEXTBOX 0x1600
#define HEALING_UI_FONT 0x2600
#define HEALING_UI_WIDTHS 0x7400
#define HEALING_UI_BASS_CLEF 0x74a0
#define HEALING_UI_BYTES 0x75a0
#define HEALING_SCORE_PAST_MS 400
#define HEALING_SCORE_WINDOW_MS 1600

/* Two alternating aligned caller-owned lists. Capacity is eight-byte Gfx
 * commands. Returns commands used, or0 if no list can safely be appended.
 * headsRenderedOut records every actual piano event drawn in this window.
 * The native OVERLAY buffer receives just one display-list call.
 */
#define HEALING_SCORE_INLINE static inline __attribute__((always_inline))
HEALING_SCORE_INLINE unsigned int healing_score_draw(
    void *play, const HealingScoreEvent *events, unsigned int count,
    unsigned int elapsed_ms, void *work, unsigned int capacity,
    const unsigned char *ui, unsigned int *headsRenderedOut);
HEALING_SCORE_INLINE unsigned int healing_score_visible_count(
    const HealingScoreEvent *events, unsigned int count, unsigned int elapsed_ms);

#endif
