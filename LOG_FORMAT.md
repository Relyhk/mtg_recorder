# MTG Recorder log format

The rules for the text log this recorder writes, for any other tool that writes or reads the same format.

- **Always read the latest copy:** <https://raw.githubusercontent.com/Relyhk/mtg_recorder/main/LOG_FORMAT.md>
- **Format version:** 22 (goes up when a rule in sections 1 to 8 changes; see [Changes](#changes))
- **Phrase fingerprint:** `7f4d32f663aa` (changes when any log phrase in `index.html` changes)

To stay in step, save the version and fingerprint you last matched. If either one differs, read this file again.
If a rule here disagrees with `index.html`, the code is right and this file needs fixing.

## 1. File layout

Plain text, one game after another. This example is recorder output, cut short after turn 2's draw, with the `SEED_` lines shortened:

```
G1 | vs Mono Red Madness | 2026-12-23 | OTP | W
--0--
Mull?: 0
Hand: 2x Forest, Khalni Garden, Satyr Wayfinder, Thraben Inspector, Rancor, Swamp
--Opp--
O.Mull?: 0
O.Hand: 2x Mountain, Voldaren Epicure, Grab the Prize, Fiery Temper, Lightning Bolt, Guttersnipe
SEED_H: Satyr Wayfinder|Satyr Wayfinder|Satyr Wayfinder|Stinkweed Imp|...
SEED_O: Lightning Bolt|Lightning Bolt|Lightning Bolt|Fiery Temper|...
--T1-H--
uk: 
dr: 
m1: Khalni Garden [tapped] // Khalni Garden ETB resolves, Khalni Garden creates a 0/1 Plant token
co: 
m2: 
et: 
[Life H 20 / O 20]
[Cards H hand 6 / lib 53 / gy 0 / exile 0 / board 1 | O hand 7 / lib 53 / gy 0 / exile 0 / board 0]
--T1-O--
uk: 
dr: Lightning Bolt [hand 8 / lib 52]
m1: Mountain, Voldaren Epicure // Voldaren Epicure resolves // Voldaren Epicure ETB resolves (HL-1), creates a Blood token
co: 
m2: 
et: 
[Life H 19 / O 20]
[Cards H hand 6 / lib 53 / gy 0 / exile 0 / board 1 | O hand 6 / lib 52 / gy 0 / exile 0 / board 2]
--T2-H--
uk: 
dr: Satyr Wayfinder [hand 7 / lib 52]

End: Opp concedes T2.
Notes: ok game
==================

```

| Part | Rule |
|---|---|
| Header | `G<number> \| vs <opponent deck> \| <YYYY-MM-DD> \| <OTP or OTD> \| <result>`. `OTP` means Hero is on the play, `OTD` on the draw. The result is `W` or `L` from Hero's side. It stays `W/L` while the game is unfinished, when a custom end line was typed in best of one, or when the game was a draw. |
| Format, source | Only in translated logs, see [Translated logs](#translated-logs). |
| Match | Optional, see [Matches and sideboarding](#matches-and-sideboarding). |
| Setup | `--0--`, then `Mull?:` (number of mulligans) and `Hand:` for Hero. Then `--Opp--`, `O.Mull?:` and `O.Hand:` for the opponent. |
| Hands | The kept hand, in the order dealt. Duplicates are grouped at the first copy as `2x Forest`. A single copy has no `1x`. In tournament practice the hand is one card smaller for each mulligan; in casual practice it is always 7 cards. |
| Seeds | `SEED_H:` and `SEED_O:` list each library after the opening hands, top card first, separated by `\|` with no spaces. In tournament practice, cards put on the bottom after a mulligan are the last cards here (after 2 mulligans, the last 2). A line is left out when that library is unknown or empty. |
| Turns | See section 2. |
| Footer | An empty line, the end line, then optional `Grades: `, `Problems: ` and `Notes: ` lines, each left out when blank. |
| End line | `End: Opp concedes T<n>.` or `End: Hero concedes T<n>.`, with the final period. The recorder writes "concedes" however the game was lost, including at 0 life or by drawing from an empty library, which end the game by themselves. `<n>` is the number in the last turn line. `End: Draw T<n>.` when both players lost at once. A custom end line can be any text. |
| Grades | `<card> - Good, <card> - Bad` by default, but free text. |
| Separator | `==================` (18 `=`) after each finished game, then an empty line. |

A game resumed from an older log has a header, any `Match:` and `SB_` lines, `[Resumed from log at Turn <n>]`, any `SEED_` lines, and then `--T<n>-H--`. It has no setup block.

### Matches and sideboarding

A best-of-three match has its own header, on the line above the header of its first game. It is written once per match, not once per game:

```
M1 | vs Mono Red Madness | 2026-12-23 | Bo3 | 2-1 | W
G1 | vs Mono Red Madness | 2026-12-23 | OTP | W
```

`M<match> | vs <opponent deck> | <YYYY-MM-DD> | Bo3 | <Hero wins>-<Opp wins> | <result>`. The result is `W` or `L` from Hero's side, and `W/L` while the match is unfinished. The score and result are updated after every game. The first game of a match therefore doesn't start its block of text: look for the `G<number>` line, not the first line after a separator.

Each game can also have up to three match lines between the header and `--0--`, after any `Format:` and `Source:` lines. They are only written for best-of-three games and for best-of-one games played post-sideboard. A best-of-one game 1 has none of them.

```
G2 | vs Mono Red Madness | 2026-12-23 | OTD | L
Match: Bo3 | M1 G2 | 1-0 | post-board
SB_H: +3 Ancient Grudge|-2 Dread Return|-1 Gnaw to the Bone
SB_O: +2 Pyroblast|-2 Guttersnipe
--0--
```

| Line | Rule |
|---|---|
| `Match:` | `Match: <Bo1 or Bo3> \| M<match> G<game> \| <Hero wins>-<Opp wins> \| <pre-board or post-board>`. The score is from before this game. `M` counts matches in the session and `G` counts games in the match, while the `G<number>` in the header keeps counting through the session. |
| `SB_H:`, `SB_O:` | Changes from the submitted main deck to the deck used in this game, for Hero and the opponent: cards in as `+<n> <card>`, then cards out as `-<n> <card>`, separated by `\|` with no spaces. A line is left out when that player changed nothing. |

- A match ends when a player has 2 wins. The next game is `G1` of the next match, `0-0` and `pre-board`.
- A drawn game counts as a game but not as a win, so a match can go past `G3`.
- A game abandoned without a result and played again keeps the same `M` and `G`.

### Translated logs

A translated log is one written by another tool from another source, such as a game played on MTGO. It follows every rule in this file, plus the three below. The recorder never writes these itself.

```
G1 | vs Mono Red Madness | 2026-12-23 | OTP | W
Format: 18
Source: MTGO | SomePlayer | League | 123456789
--0--
Mull?: 0
Hand: 2x Forest, Khalni Garden, Satyr Wayfinder, Thraben Inspector, Rancor, Swamp
--Opp--
O.Mull?: 1
O.Hand: 6x Unknown
```

| Line | Rule |
|---|---|
| `Format:` | `Format: <version>`: the format version of this file that the translator followed. Required in every game of a translated log, on the line right after the `G<number>` header. |
| `Source:` | `Source: MTGO \| <opponent username> \| <event> \| <match ID>`, on the line after `Format:`. Optional, repeated in every game of the match. The event is `League`, `Casual`, or the event's own name. Always write all four parts, with `?` for one you don't know. |

- The order is header, `Format:`, `Source:`, `Match:`, `SB_H:`, `SB_O:`, `--0--`.
- The opponent's username goes only in `Source:`. The header still names their deck, or `Unknown` if you can't tell what it is.
- A log with no `Format:` line came from the recorder, or from a translator older than version 9.

**Hidden cards** are written as `Unknown`, exactly like a card name:

| Where | Text |
|---|---|
| Opening hand | `O.Hand: 7x Unknown`, or `O.Hand: Lightning Bolt, 6x Unknown` if one card is known |
| Draw step | `dr: Unknown` |
| Other draws | `draw Unknown`, `Opp draws 2 (Unknown, Unknown)` |
| Any other action | `Unknown` in place of the card name, for example `Unknown to bottom of library`, `search, Unknown to hand` or `Morph (Unknown)` |

- `Unknown` stands for one card, so the number of cards stays right. Only hands use `<n>x`.
- Write what was known at that moment. If the card is seen later, use its name from then on and leave the earlier `Unknown` as it is.
- When a player uses a card that isn't among the known cards in their hand, a reader should count it as one of their `Unknown` cards.
- Leave out a `SEED_` line unless you know that whole library in order. Never put `Unknown` in one.

## 2. Turns and phases

- `--T<n>-H--` starts Hero's turn number `n`, and `--T<n>-O--` the opponent's. Each player's turns are counted apart, so the opponent's first turn is always `--T1-O--`.
- On the play (`OTP`) the order is `T1-H`, `T1-O`, `T2-H`. On the draw (`OTD`) it is `T1-O`, `T1-H`, `T2-O`.
- `--Opp--` is only used for the opponent's half of the setup block. Older logs also use it for turns, see section 7.
- Each turn has six phase lines, always in this order, written even when nothing happened:

| Code | Phase |
|---|---|
| `uk` | untap and upkeep |
| `dr` | draw |
| `m1` | first main |
| `co` | combat |
| `m2` | second main |
| `et` | end step |

- A phase line is the code, a colon, a space, then its content. An empty phase keeps the trailing space (`uk: `).
- Everything that happens in a phase goes on that one line, in the order it happened. Lines are never wrapped.
- A phase that wasn't reached because the game ended has no line.
- `co: skipped` means an effect skipped that combat.
- After `et`, a turn closes with `[Life H <n> / O <n>]`: both life totals at that moment. This is the reliable life total (see section 6).
- The line after it counts every card: `[Cards H hand <n> / lib <n> / gy <n> / exile <n> / board <n> | O hand <n> / ...]`. Tokens are left out, so each player's numbers add up to the size of their deck. If they don't, a card went missing or was added by hand.
  - `board` counts the cards a player controls. While a player controls a card the other one owns, compare the total of both players.
  - Cards still on the stack are not counted.
- In your own combat, once combat damage is dealt, or while nothing attacks, and the stack is empty, playing a land, a card without flash that isn't an instant, or a sorcery-speed ability ends the combat: the `m2` line starts first and the play goes there.

## 3. Separators and who did it

| Text | Meaning |
|---|---|
| `, ` | next action by the same player |
| ` // hero: ` or ` // opp: ` | the acting player changes; lowercase, one space after the colon |
| ` // ` with no name | a game event, such as something resolving; the actions that follow belong to the active player |
| one space | a life change, a card count, a payment or a `[note]`, attached to what came before it |

- A line with no prefix starts with the active player (`hero` on `--T<n>-H--` turns, `opp` on `--T<n>-O--` turns).
- The player stays the same until the next ` // `.
- When the other player acts first, the prefix comes straight after the phase code: `m1: // hero: Lightning Bolt @ Opp`.
- When an event is the first thing in a phase, it has no leading ` // `.
- After an event, a further action by the active player follows with `, ` and no prefix: `// Rancor @ Thraben Inspector resolves, Rancor enchants Thraben Inspector`.
- `<name> resolves` doesn't say who controls it. Take that from the line where it was cast.

**Capital letters matter.** `hero:` and `opp:` are prefixes. `Hero` and `Opp` are names inside an action: targets (`@ Opp`), `Hero draws 2 (...)`, `Opp pays {2} for ...` and `Combat damage: 3 to Opp`.

## 4. Card names

- Full English card name as on Scryfall, with accents and punctuation: `Lórien Revealed`, `Troll of Khazad-dûm`.
- No set codes, collector numbers or quotes.
- A double-faced card uses the face that is up on the battlefield, and its front face everywhere else. Never `Front // Back`, because `//` is a separator.
- A face-down creature is `Morph`, except when it is cast: `Morph (<card>)`.
- Tokens use the plain name, such as `Food` or `Eldrazi Spawn`. A few are named with ` Token` on the end, such as `Hero Token`.
- Some card names contain a comma (`Page, Loose Leaf`). They are not escaped, so match known card names before splitting on commas.
- ` ★` after a milled card means it can be cast from there. It is not part of the name.

## 5. Actions

`<card>` is a card name, `<n>` a number. Copy the words, capitals and punctuation exactly.

### Playing cards

| What happened | Text |
|---|---|
| Play a land | `<card>` |
| It entered tapped | `<card> [tapped]` |
| Cast a spell from hand | `<card>` |
| Cast with a target | `<card> @ <target>` |
| Two targets | `<card> @ <target> and <target>` |
| Cast with a detail | `<card> (<detail>) @ <target>`, for example `(kicked)`, `(X=3)` |
| Discard as a cost | `<card> (discarded <card>)`; with a detail too, `(<detail>; discarded <card>)` |
| Sacrifice as a cost | `Sac <card>, <spell> (sacrificed <card>) @ <target>`; with a detail too, `(<detail>; sacrificed <card>)` |
| Flashback | `flashback <card>`, plus any `(<detail>)` and `@ <target>`. Life paid for it follows, as in `flashback Deep Analysis @ Hero (HL-3)` |
| Disturb | `cast <card> from graveyard (disturb)`, with the front face's name. It enters with its back face up |
| Alternative cost | The detail says how it was paid: `Sac Mountain, Sac Mountain, Fireblast (sacrificed two Mountains) @ <target>`, `Snuff Out (paid 4 life) @ <target> (HL-4)`, `Gut Shot (paid 2 life) @ <target> (HL-2)`, `Land Grant (revealed hand), reveals hand: <card>, <card>`, `Desperate Ritual (spliced), reveal Desperate Ritual` |
| Cast the Omen half of a card | `Sagu Wildling (Roost Seek)`, `Stormshriek Feral (Flush Out)`. It is a sorcery: after its effect comes `shuffle <card> into library` |
| Plot a card from hand | `Plot <card>`; casting it on a later turn is `cast <card> from exile` |
| Cast from exile | `cast <card> from exile`, plus any detail and target |
| Play a land from exile | `play <card> from exile` |
| Madness | `<card> (Madness)`, plus any target |
| Unearth | `Unearth <card> (haste, exile at EOT)` |
| Morph, turn face up | `Morph (<card>)`, `Flip <card>` |
| Ninjutsu | `<card> [put into play], <returned card> returns to hand` |
| Sneak | `<returned card> returns to hand, <card> (sneak)`. It enters tapped and attacking when it resolves |
| Put onto the battlefield without casting | `<card> [put into play]`, or `<card> [tapped] [put into play]` |
| Cycle | `Cycle <card>, draw <card> (cycling)`, or for a landcycling card `Cycle <card>, search, <card> to hand, shuffle library`. A card whose cycling the recorder doesn't know, and older logs, have only `Cycle <card>` |

What the player tapped for a spell or ability follows it: `Eldrazi Repurposer [paid 2x Forest + Holdout Settlement / 2 lands left]`. Names are joined with ` + `, and copies are grouped as `2x Forest`.

- The number is how many untapped lands that player has at that moment. Only lands count, but creatures and artifacts used for mana are named too.
- It comes before any life change: `Cycle <card> [paid Swamp / 0 lands left], draw <card> (cycling)`.
- The player taps lands by hand. No payment means that nothing was tapped, either because the card was free or because the player forgot. The log doesn't check that the mana is right, and lands used for one spell can hold mana for the next.
- `tap <card> + <card>` lists what was tapped in a phase and not used for anything by its end.

There is no word for "casts" or "plays". The bare card name is the action.

A target is a card name, `Hero`, `Opp`, `Morph`, or a spell's name for a counterspell. It doesn't say who controls the target.

### The stack

| What happened | Text |
|---|---|
| Resolves | ` // <text as cast> resolves` |
| Fizzles | ` // <text as cast> fizzles`; an Aura that lost its target is `[<text as cast> fizzles]` |
| Countered | `[<text as cast> countered]` |
| Enter trigger resolves | ` // <card> ETB resolves` |
| Leave trigger resolves | ` // <card> LTB resolves` |
| Dies trigger resolves | ` // <card> dies resolves`, or ` // <card> to graveyard resolves` for a noncreature |
| Any other trigger resolves | ` // <trigger name> resolves`; the names are in the phrase list |
| Triggered or activated by hand | `<card> triggered`, `<card> activated`, plus any `(<detail>)` and `@ <target>` |

- If a card leaves the graveyard before its unearth ability resolves, ` // Unearth <card> (haste, exile at EOT) fizzles` comes just before the text for the move, and the card never reaches the battlefield. The same goes for Sneaky Snacker's return trigger: ` // Sneaky Snacker returns fizzles`.
- `<text as cast>` is the whole cast text, with its detail and target. `Lightning Bolt @ Opp` later gives `Lightning Bolt @ Opp resolves`.
- Automatic triggers are only logged when they resolve, not when they go on the stack.
- Lands, and permanents played straight to the battlefield, have no `resolves`.
- Effects of a spell or trigger come after its `resolves`.

### Moving cards

Every draw and every dredge ends with ` [hand <n> / lib <n>]`: the cards that player has in hand and library right after it. The table leaves it out. Several draws in one entry share one count, written after the last of them: `Hero draws 2 (Forest, Swamp) [hand 6 / lib 41]`. If the count doesn't match yours, a card moved without being logged.

| What happened | Text |
|---|---|
| Draw step | the bare card name on the `dr` line |
| Any other draw | `draw <card>`, or `draw <card> (<source>)` |
| Draws from a loot or rummage effect | ` // Hero draws <n> (<card>, <card>)`, or `Opp draws ...` |
| Monarch draw | `Monarch draw <card>`, see below |
| Dredge | `Dredge <card> (mill <n>: <card>, <card>)`; see below for the draw step |
| Discard | `discard <card>`; on the `et` line this is usually the discard down to 7 cards at end of turn |
| Sacrifice | `Sac <card>` |
| Dies | `<card> dies`, or `<card> dies in combat` |
| Exile from battlefield or hand | `Exile <card>` |
| Exile from graveyard | `Exile <card> from graveyard` |
| Exile from library | `Exile <card> from library (<source>)` |
| Battlefield to hand | `<card> returns to hand` |
| Graveyard to hand | `Return <card> to hand` |
| Exile to hand | `Return <card> to hand from exile` |
| Graveyard to battlefield | `<card> returns to battlefield` |
| Exile to battlefield | `<card> returns to battlefield from exile`, with ` [tapped]` on the end if it entered tapped |
| To library | `<card> to top of library`, `<card> to bottom of library` |
| Mill | ` // <source> mills <n>: <card>, <card>`, or ` // <source>: library empty, nothing milled` |
| Winding Way | ` // Winding Way (<creature or land>): reveals <n>: <card> \| <card> → hand: <card>; GY: <card> \| <card>`, see below |
| Take a milled card | `<source> picks <card>` |
| Search | `search, <card> to hand`, `search, <card> to GY`, or `search, <card>` for the battlefield |
| Search for several cards | `search, <card>, <card> to hand`; the ending applies to every card after `search` |
| Shuffle | `shuffle library` |
| Scry, surveil | `scry <n> (<card> on top; <card> to bottom)`, `surveil <n> (<card> on top)` |
| Look at the top cards and put some back in any order | `look at top <n> (<card>, <card> on top)`; any that go to the graveyard follow as a mill |
| Reveal | `reveal <card>`, `reveals hand: <card>, <card>` |

A creature cast with disturb is exiled instead of going to the graveyard. Its `Sac <card>` or `<card> dies` is followed by ` // <card> exiled (instead of going to the graveyard)`. If the spell is countered, the card goes to exile too, with only the usual `countered` text.

"Graveyard" is `GY` after `to`, and `graveyard` after `from`.

Every mill says how many cards were milled. Count off that many names to find where the list ends, because the player's next action can follow after `, `.

Winding Way puts ` | ` between card names, since some names contain a comma, and `; ` between the hand list and the graveyard list. An empty list is `(none)`. The hand and graveyard cards add up to the number revealed:

```
Winding Way (creature): reveals 4: Page, Loose Leaf | Forest | Swamp | Satyr Wayfinder → hand: Page, Loose Leaf | Satyr Wayfinder; GY: Forest | Swamp
```

Milled cards, and cards discarded together, are listed in the order they go into the graveyard, bottom first. That can differ from their library order: when a Death Spark would be directly below them, a creature card is put first.
An instant or sorcery goes into the graveyard after the cards its own effect mills or discards.

A dredge that replaces the draw step's draw goes on the `dr` line in place of the card name: `dr: Dredge <card> (mill <n>: <card>, <card>)`. The monarch's end step draw goes on the `et` line.

### Combat

| What happened | Text |
|---|---|
| Attack | `<card> attacks`; attacking with everything at once is `<card>, <card> attack` (also `attack` for one) |
| Block | `Block <attacker> with <blocker>` |
| Several blockers | `<blocker> and <blocker> block <attacker>` |
| Too few blockers for a creature that needs several | ` // <attacker>: not enough blockers, so it is unblocked`, after the block. The block doesn't count |
| Damage to a player | `Combat damage: <n> to Opp (<attacker>, <attacker>)`, one total for all unblocked attackers and blocked ones that trample over |
| Lifelink | `<card> lifelink (HL+<n>)`, once per creature; several attackers can be joined as `<card> and <card> lifelink (HL+<n>)` |

Combat damage, lifelink, `dies in combat`, and the triggers they cause (such as becoming the monarch) are all on the `co` line, in that order. Lifelink from a creature that was blocked, or that blocked, is written the same way even when no player was damaged.

What is done in the end of combat step, such as `Desert activated @ <attacker>`, comes after all of these on the same `co` line.

### Everything else

| What happened | Text |
|---|---|
| Tokens | `<source> creates a <p>/<t> <name> token`, `creates a <name> token`, or the bare token name |
| Repeats of a card or token added by hand | `2x <name>` |
| +1/+1 counters | `<card> +<n> +1/+1 (<total> total)` |
| Other counters | `<card> +<n> <type> (<total> total)` |
| Remove counters | `<card> -<n> <type> (<n> remaining)`, or `(none remaining)` |
| Damage to a creature | ` // <source> deals <n> damage to <creature>` |
| Lifelink outside combat | `<card> lifelink (HL+<n>)`, after the damage and before any deaths |
| Keywords gained | ` // <creature> gains deathtouch and lifelink` |
| Aura or Equipment | `<card> enchants <permanent>` |
| Transform | `<front> transforms into <back>` |
| Mana ability | `<card> mana ability`, or `<card> mana ability (adds <mana>)` followed by any cost such as `Sac <card>` |
| Mana from a spell or trigger | `<card> adds <mana>`, for example `Seething Song adds {R}{R}{R}{R}{R}` |
| Depletion lands | They enter with 2 depletion counters, which is not logged. Each use writes `<card> -1 depletion (<n> remaining)`, and `Sac <card>` after the last one |
| Monarch, initiative | `becomes the monarch`, `takes the initiative`; set by hand, `takes Monarch`, `takes Initiative` |
| Energy | `gets <n> energy (<n> total)`, `pays <n> energy (<n> total)`; the total is what that player has afterwards |
| Dungeon | `ventures → <room>` |
| Die roll | ` // Roll 1-<max>: <result>` |
| Note | `[<any text>]` |
| Advice asked for | ` // [advice for Opp]`, see below |
| Plays taken back | ` // [rewind <n>]`, or ` // [rewind to T<n>-H]`, see below |

`[advice for Opp]` means the player asked Claude what the opponent should do in this position, so the opponent's next decision was a considered one. It is a game event, not a note on the action before it.

- It covers what `opp` does from there until something new happens: Hero acts, the turn ends, or the next `[advice for Opp]`. The log doesn't say whether the advice was followed.
- If the opponent does nothing in that stretch, the decision was to pass or to hold up mana.
- It can be on either player's turn: `m1: Dread Return @ Lotleth Giant // [advice for Opp] // opp: Counterspell @ Dread Return`.

`[rewind <n>]` means the player pressed Undo `n` times at this point, so what follows replaces something that was played or logged differently. It is a game event too, and never changes the game.

- The plays that were taken back are gone from the log. Everything before and after the mark did happen, so a reader that only follows the game can skip the mark.
- Undos in a row make one mark. Undoing something that was never logged, such as tapping a land, isn't counted. A small `n` is often just a misclick.
- `[rewind to T7-H]` is on the `uk` line of a turn that was opened again from Saved Turns, and `O` stands for the opponent's turn. The game was first played on from there in another way, which can be in another log.

## 6. Life totals

- `(HL-3)` means Hero lost 3 life, `(OL+2)` means the opponent gained 2. Always signed, in parentheses, after one space.
- Back-to-back changes to the same player in the same direction are merged: `(HL-1)` then `(HL-2)` is written `(HL-3)`.
- A life change belongs to the entry right before it. Life paid for a spell or ability comes after that spell or ability, not before it. A change made by hand goes after whatever was logged last.
- **Combat damage has no `(OL-n)`.** `Combat damage: 3 to Opp` is the life change. Writing both counts it twice.
- `Gnaw to the Bone: gain <n> life (...)` also changes life without an `(HL+n)`.
- If your total disagrees with `[Life H <n> / O <n>]`, trust the `[Life ...]` line.

## 7. What a reader has to watch for

These are oddities in what the recorder writes today. Handle them when reading, but don't copy them when writing.

- Logs written before format version 3 (2026-12-23) differ in four ways. A recorder log doesn't say which version wrote it; a translated log does, in its `Format:` line.
  - A dredge in the draw step is at the end of the `uk` line, and the draw line is `dr: (dredge)`.
  - The monarch's end step draw is at the end of the `m2` line.
  - Triggers from combat damage and combat deaths resolve on the `m2` line. If the turn was ended early, they and any end step triggers resolve on the next turn's `uk` line.
  - After a block, the attacker's combat damage and deaths can follow `// opp:` (or `// hero:`) without switching back: `// opp: Block Plant with Guttersnipe, Combat damage: 6 to Opp (Lotleth Giant), Plant dies in combat`. Use the names, not the prefix, to decide whose they are.
- `[... countered]` and `[... fizzles]` never get a prefix, whoever is acting.
- Logs written before format version 10 differ in two ways:
  - Ceti Eel and HYDRA Troopers write `, <card> mills <card>, <card>` with no count and no ` // ` before it. They mill two cards, or fewer if the library ran out.
  - Winding Way separates everything with commas: `reveals 4: A, B, C, D → hand: A, B, GY: C, D`.
- Logs written before format version 13 have no `Plot <card>`. A card that was plotted has `Exile <card>` instead, the same as any other card exiled from hand.
- Logs written before format version 19 don't say what was tapped for mana, except for `mana ability` entries.
- Logs written before format version 18 differ in these ways:
  - Turns start with `--T<n>--` for Hero and `--Opp--`, with no number, for the opponent. An `--Opp--` turn belongs to the last `--T<n>--` above it. On the draw, the opponent's first turn is a second `--Opp--` right after the setup block and seeds.
  - An opponent conceding on their own turn after `--T3--` is written `T4` in the end line, even on the play.
  - There are no card counts after draws, no `[Cards ...]` line and no rewind marks. Plays that were taken back left no trace.
  - Sorcery-speed plays made after combat damage can be on the `co` line.
- Lines can be edited by hand, so any line may contain free text.

## 8. Checklist for a tool that writes this format

1. All six phase lines every full turn, in order, with nothing else at the start of a line.
2. `--T<n>-H--` and `--T<n>-O--` for every turn, including the opponent's `--T1-O--` before `--T1-H--` on the draw.
3. `[Life H <n> / O <n>]` after every `et`, then the `[Cards ...]` line. Leave out that line, and the count after a draw, if you don't know every number in it.
4. Bare card names for casts and plays, `@` for targets. Never "casts", "plays" or "targeting".
5. `, ` between actions by one player, ` // hero: ` or ` // opp: ` when the player changes.
6. `resolves` repeats the full cast text.
7. No `(HL±n)` or `(OL±n)` for combat damage.
8. Exact Scryfall names, and `2x` grouping only in hands and repeated additions.
9. `Format: <version>` right after every `G<number>` header, then `Source:` if you have the details.
10. `Unknown` for every card your source can't see, and no `SEED_` line for a library you can't see.

## Changes

| Version | Date | Change |
|---|---|---|
| 22 | 2027-01-01 | Added disturb and sneak: `cast <card> from graveyard (disturb)`, `<card> (sneak)` and `<card> exiled (instead of going to the graveyard)` |
| 21 | 2026-12-31 | Surviving attackers stay declared after combat damage, so Desert's ability can be used at end of combat. It is on the `co` line, after the damage and combat deaths |
| 20 | 2026-12-30 | Added energy, ` [tapped]` after `returns to battlefield from exile`, and the line that undoes a block with too few blockers (Troll of Khazad-dûm). A spell that targets Kaervek's Torch has the detail `(costs {2} more)` |
| 19 | 2026-12-26 | Added `[paid <cards> / <n> lands left]` after spells and abilities, and `tap <card> + <card>` for lands tapped without using them |
| 18 | 2026-12-26 | Turns start with `--T<n>-H--` and `--T<n>-O--`. Added `[hand <n> / lib <n>]` after every draw and dredge, the `[Cards ...]` line after `[Life ...]`, and the marks `[rewind <n>]` and `[rewind to T<n>-H]`. Sorcery-speed plays after combat are on the `m2` line. Life paid for Gut Shot, for cycling Street Wraith and for flashing back Deep Analysis is written after the card. The turn in the end line is now that player's own turn |
| 17 | 2026-12-26 | Added alternative costs as cast details (Fireblast, Snuff Out, Land Grant, Splice), Omen halves (`Sagu Wildling (Roost Seek)`), what cycling draws or finds, `(adds <mana>)` on mana abilities, mana from rituals, and depletion counters |
| 16 | 2026-12-26 | Added `look at top <n> (<card>, <card> on top)`, written by Ponder and a bargained Rowan's Grim Search. Card draw spells now write their own `draw <card> (<source>)` |
| 15 | 2026-12-26 | Sneaky Snacker's return trigger now fizzles if the card leaves the graveyard before it resolves |
| 14 | 2026-12-26 | Games end by themselves at 0 life or on a draw from an empty library. Added `End: Draw T<n>.` for when both players lose at once. Cards over the maximum hand size are discarded at the end of the `et` line |
| 13 | 2026-12-26 | Added `Plot <card>`, for exiling a card from hand with plot |
| 12 | 2026-12-26 | Added ` // [advice for Opp]`, written when the player asks Claude what the opponent should do |
| 11 | 2026-12-25 | A spell with a sacrifice as a cost (Rite of Consumption, Fanatical Offering, Eviscerator's Insight) is written as `Sac <card>, <spell> (sacrificed <card>) @ <target>`. `Combat damage` now includes trample damage from blocked attackers. A Map's explore writes `reveal <card>, <card> to hand` for a land, otherwise `explore (reveals <card>)` and `<creature> +1 +1/+1 (<total> total)` |
| 10 | 2026-12-23 | Winding Way separates card names with ` \| ` and its two lists with `; `. Ceti Eel and HYDRA Troopers now write mills like every other card, with the count: ` // Ceti Eel mills 2: <card>, <card>` |
| 9 | 2026-12-23 | Added rules for translated logs: a required `Format:` line, an optional `Source:` line, and `Unknown` for hidden cards. The recorder's own logs are written as before |
| 8 | 2026-12-23 | Milled and discarded cards are listed in graveyard order, which puts a creature card directly above Death Spark. A resolving instant or sorcery now goes above the cards its effect mills or discards. No new lines |
| 7 | 2026-12-23 | Life gained from lifelink is now written as `<card> lifelink (HL+<n>)`, in combat and outside it. Before, it was missing or added by hand as a bare `(HL+<n>)` |
| 6 | 2026-12-23 | Added tournament practice, where `Hand:` and `O.Hand:` have one card fewer for each mulligan and those cards end the `SEED_` line. No new lines, and casual games are written as before |
| 5 | 2026-12-23 | Added the `M<match>` header line with the result of each best-of-three match |
| 4 | 2026-12-23 | An unearth ability now fizzles if its card leaves the graveyard before it resolves |
| 3 | 2026-12-23 | Events moved to the phase they happen in: draw step dredge to `dr`, combat triggers to `co`, the monarch's draw to `et`. Combat damage and deaths now switch player prefix after a block |
| 2 | 2026-12-23 | Added the optional `Match:`, `SB_H:` and `SB_O:` lines for best-of-three and post-sideboard games. Other games are written as before |
| 1 | 2026-12-23 | First published version |

## Phrase list

Every phrase the recorder can write, copied from `index.html` by `tools/log_format.py`. Do not edit it by hand.
`${...}` marks a value filled in by the code. A line starting with `@` is a target added to the phrase before it.
Trigger names appear in the log followed by ` resolves`.

<!-- phrases:start -->
### Log text

```
 [tapped]
${backName} exiled (instead of going to the graveyard)
${card.morphed ? 'Morph' : card.name} gets +${p}/+${t}
${card.name} +${n} +1/+1 (${card.counters['+1/+1']} total)
${card.name} +1 ${type} (${card.counters[type]} total)
${card.name} +1 ${type} (${total} total)
${card.name} +1 stun (${card.counters.stun} total)
${card.name} -${n} ${type} (${left || 'none'} remaining)
${card.name} -1 ${type}${note}
${card.name} @ ${stackItem.target.name}
${card.name} [put into play]
${card.name} dies
${card.name} dies in combat
${card.name} enchants ${hostCard.morphed ? 'Morph' : hostCard.name}
${card.name} exiled (unearth end step)
${card.name} exiled (unearth — would leave battlefield)
${card.name} mana ability (colored, tapped ${pick.card.morphed ? 'Morph' : pick.card.name})
${card.name} mana ability${extra.length ? ` (${extra.join(', ')})` : ''}
${card.name} removed from combat
${card.name} returns to battlefield
${card.name} returns to battlefield from exile
${card.name} returns to battlefield from exile${entersTapped(card, player) ? ' [tapped]' : ''}
${card.name} returns to hand
${card.name} to ${position} of library
${card.name} to bottom of library
${card.name} to GY from exile
${card.name} to top of library
${card.name} transforms into ${other}
${card.name}${card.tapped ? ' [tapped]' : ''} [put into play]
${card.tapped ? 'tap' : 'untap'} ${card.name}
${cardName} ETB effect error
${cardName} mills ${milled.length}: ${milledNames}
${cardName} to ${position} of library
${cardName} to ${toPosition} of library
${cardName} to exile
${cardName} to GY
${cardName} to hand
${cardName}: chose not to mill
${cardName}: library empty, nothing milled
${d.card.name} dies
${d.name} is indestructible
${displayName} attacks
${drawn.name}${cardCounts(state.activePlayer)}
${effectName} mills ${milled.length}: ${milledNames}
${effectName} picks ${picked.name}
${effectName}: library empty, nothing milled
${equipment.name} enchants ${host.morphed ? 'Morph' : host.name}
${item.cardObj.name} enchants ${item.target.name}
${item.cardObj.name}: ${item.target.name} is no longer in the graveyard
${item.cardObj.name}: ${ref.name} is gone
${item.cardObj.name}: ${sourceRef.name} is gone
${item.cardObj.name}: no creature to sacrifice
${item.name} effect error
${item.name} fizzles
${item.name} resolves
${item.name} resolves (no discard)
${item.sourceCardName} is gone
${item.sourceCardName}: ${item.target.name} is gone
${item.sourceCardName}: ${ref.name} is gone
${item.sourceCardName}: no exiled card to return
${n > 0 ? 'gets' : 'pays'} ${Math.abs(n)} energy (${state[key]} total)
${names.join(', ')} attack
${name} -1 depletion (${left || 'none'} remaining)
${name} is indestructible
${name} to exile
${name} to GY
${name} to hand
${name}: ${ref.name} is gone
${name}: no effect on ${ref.name}
${name}: not enough blockers, so it is unblocked
${ninjaName} [put into play], ${returnedName} returns to hand
${paymentName} returns to hand
${pick.card.name} returns to battlefield
${pick.card.name} returns to hand
${pick.card.name} to top of library
${picked.name} [tapped] [put into play]
${player === 'hero' ? 'Hero' : 'Opp'} draws ${drawn.length} (${drawn.map(c => c.name).join(', ')})${cardCounts(player)}
${playerLabel(payer)} pays {R}{R} to copy Chain Lightning
${playerLabel(who.player)}'s creatures get +2/+0
${player}: ${text}
${ref.name} +1 lifelink (${card.counters.lifelink} total)
${ref.name} gains deathtouch and lifelink
${returnedCreature.morphed ? 'Morph' : returnedCreature.name} returns to hand
${sourceName} deals ${amount} damage to ${target.name}
${sourceName} lifelink
${sourceName}: ${affected.map(d => d.name).join(' and ')} ${affected.length > 1 ? 'get' : 'gets'} -${n}/-${n}
${sourceName}: ${ref.name} is gone
${sourceName}: ${ref.name} is no longer on the stack
${sourceName}: ${target.name} is gone
${source} adds ${mana || 'no mana'}
${state.phase}: 
${umbra.name} dies
${verb} ${n}${parts.length ? ` (${parts.join('; ')})` : ''}
${who} pays ${cost} for ${item.target.name}
+1/+1 and vigilance on ${pick.card.name}
--Opp--
--T${getTurnNumber()}-${state.activePlayer === 'hero' ? 'H' : 'O'}--
[${item.name} countered]
[${item.name} fizzles]
[advice for Opp]
[Cards H ${countAllCards('hero')} | O ${countAllCards('opp')}]
[Life H ${state.heroLife} / O ${state.oppLife}]
[Resumed from log at Turn ${rs.turn}]
[rewind ${steps}]
[rewind to T${getTurnNumber()}-${state.activePlayer === 'hero' ? 'H' : 'O'}]
all ${sourceLabel} (${count}) to ${destLabel}
all ${sourceLabel} (${count}) to library, shuffle
all graveyard (${cards.length}) to exile
all graveyard (${cards.length}) to library, shuffle
becomes the monarch
Black Mage's Rod enchants Hero Token
Block ${attackerName} with ${displayName}
Bojuka Bog exiles opponent's graveyard (${count} cards)
Bojuka Bog: opponent graveyard is empty
Burning-Tree Emissary adds {R}{G}
cascade ${hit ? `hits ${hit}` : 'misses'}${exiled.length ? ` (past ${exiled.join(', ')})` : ''}
Ceti Eel gets ${eligibleCount} +1/+1 counter${eligibleCount !== 1 ? 's' : ''} (${eligibleCount} artifacts/creatures in GY)
co: skipped
combat damage to and by Deftblade Elite is prevented this turn
Combat damage: ${dmg} to ${defLabel} (${[...unblocked, ...tramplers].map(a => a.name).join(', ')})
copies: ${item.copies} (${item.spell})
creates a ${t} token
creates a 0/1 Eldrazi Spawn token
creates a 1/1 Human Soldier token
creates a 1/1 Officer token
creates a 2/2 Robot token
creates a 2/2 Robot Villain token
creates a 2/2 Samurai token
creates a 2/2 Zombie token
creates a Blood token
creates a Map token
creates a Sacred Cat token
creates a Treasure token
creates an Elemental token
creature gains menace (${creature.name})
creatures get +1/+0 and haste (Goblin Bushwhacker)
creatures get haste (Bitter Reunion)
Cut Down: no effect on ${item.target.name}
Cycle ${card.name}
discard ${back.name}
discard ${card.name}
draw ${card.name} (${source})${cardCounts(player)}
draw ${card.name}${cardCounts(player)}
Dredge ${result.dredgeCard.name} (mill ${result.milled.length}: ${milledNames})${cardCounts(player)}
Duress: no cards in hand
Duress: no noncreature, nonland card
Exile ${card.name}
Exile ${card.name} from graveyard
Exile ${card.name} from library (${source})
Exile ${cost.card.name}
Exile ${pick.card.name}
Exile ${target.card.name}
explore (reveals ${top})
Flip ${card.name}
G${state.gameNumber} | vs ${state.oppDeckName} | ${today} | ${state.playDraw} | W/L
Galvanic Discharge: ${item.target.name} is gone
Generous Ent creates a Food token
Gnaw to the Bone: gain ${lifeGain} life (${creatureCount} creatures in GY)
goad ${pick.card.name}
Grades: ${grades}
Hand: ${formatHandList(state.heroHand)}
Hero Token [put into play]
HYDRA Troopers creates a tapped 2/1 Villain token with menace
Khalni Garden creates a 0/1 Plant token
Late to Dinner creates a Food token
Lembas no longer in graveyard
look at top ${n} (${sorted.join(', ')} on top)
Lotleth Giant deals ${creatureCount} damage (${creatureCount} creatures in GY)
Lotleth Giant: no creatures in graveyard
Magitek Infantry [put into play]
Make It So: ${permanent.name} is gone
Malevolent Rumble creates a 0/1 Eldrazi Spawn token
Match: ${m.format === 'bo3' ? 'Bo3' : 'Bo1'} | M${m.number} G${m.game} | ${m.heroWins}-${m.oppWins} | ${m.sideboarded ? 'post-board' : 'pre-board'}
Monarch draw ${drawn.name}${cardCounts(state.activePlayer)}
Morph (${card.name})
Mull?: ${state.heroMulls}
Natural Recovery: ${picked.name} returned to hand
next combat skipped (${playerLabel(opponentOf(player))})
Ninja of the Deep Hours: draw ${c.name}${cardCounts(owner)}
no card to draw (${source})
no creature cards in graveyard to return
No land cards in graveyard to return
Notes: ${notes}
O.Hand: ${formatHandList(state.oppHand)}
O.Mull?: ${state.oppMulls}
Oroku Saki: draw ${c.name}${cardCounts(owner)}
pays ward {${cost}}
play ${card.name} from exile
Plot ${card.name}
Problems: ${problems}
Rancor no longer in graveyard
Rancor returns to hand
rest to bottom (${top.join(', ') || 'none'})
Return ${card.name} to hand
Return ${card.name} to hand from exile
reveal ${card.name}
reveal ${cardName}, ${cardName} to hand
reveal ${lesson.name}, ${lesson.name} to hand
reveal ${name}, ${name} to hand
reveal ${picked.name}, ${picked.name} to hand
reveal ${top}
reveal ${top}, ${top} to hand
reveal Desperate Ritual
reveal top ten (${top.join(', ')})
reveals hand (${listNames(hand)})
reveals hand: ${hand.map(c => c.name).join(', ')}
reveals hand: ${listNames(hand)}
Roll 1-${max}: ${result}
Sac ${card.name}
SB_H: ${heroSwaps}
SB_O: ${oppSwaps}
search, ${cardName}
search, ${cardName} ${destLabel}
search, ${picked ? `${picked.name} to hand` : 'no card taken'}, shuffle library
search, no card taken
SEED_H: ${state.heroSeedOrder.join('|')}
SEED_O: ${state.oppSeedOrder.join('|')}
shuffle ${card.name} into library
shuffle ${item.cardObj.name} into library
shuffle Lembas into library
shuffle library
Siege Smash: ${card.name} gets +3/+2
takes ${desigName}
takes the initiative
tap ${listPayment(sources)}
Toxin Analysis creates a Clue token
uk: 
Unfathomable Truths creates a 0/1 Eldrazi Spawn token
ventures → ${room}
Wall of Roots +1 -0/-1 (${card.counters['-0/-1']} total)
Winding Way (${chosenLabel}): library empty, nothing revealed
Winding Way (${chosenLabel}): reveals ${revealed.length}: ${list(revealed)} → hand: ${list(toHand)}; GY: ${list(toGY)}

 @ ${targets.join(' and ')}
 [hand ${getZone(player, 'hand').length} / lib ${libraryOf(player).length}]
 [paid ${listPayment(sources)} / ${left} land${left === 1 ? '' : 's'} left]
${allBlockerNames.join(' and ')} block ${attackerName}
${baseName} @ ${target}
${base} @ ${target}
${card.name} (${parts})
${card.name} (sneak)
${card.name} activated
${card.name} activated (${ann})
${card.name} activated${notes ? ` (${notes})` : ''}
${card.name} mana ability (adds ${mana})
${card.name} triggered
${card.name} triggered (${ann})
${card.name} upkeep
${card.name} upkeep {${cost.trim()}}
${cast.name} (Madness)
${cast.name} (Madness) (${ann})
${source} mills ${cards.length}: ${listNames(cards)}
${source}: library empty, nothing milled
${weight} ${size}px ${FONT}
(${prefix}${amount})
(${prefix}+${amount})
[${note}]
cast ${card.name} from exile
cast ${card.name} from exile (${parts})
cast ${card.name} from graveyard (disturb)
discarded ${discardedNames.join(', ')}
End: ${playerLabel(loser)} concedes T${turn}.
End: Draw T${turn}.
flashback ${card.name}
flashback ${card.name} (${parts})
hand ${count('hand')} / lib ${libraryOf(player).length} / gy ${count('graveyard')} / exile ${count('exile')} / board ${count('battlefield')}
M${m.number} | vs ${state.oppDeckName} | ${today} | Bo3 | ${score} | ${result}
normal
sacrificed ${sacNames.join(', ')}
tapped ${tappedCreature.name}
Unearth ${card.name} (haste, exile at EOT)
```

### Trigger names

```
${card.name} ${creature ? 'dies' : 'to graveyard'}
${card.name} cascade
${card.name} decayed — sacrifice
${card.name} ETB
${card.name} evoke — sacrifice
${card.name} LTB
${card.name} rebound
${card.name} replicate — ${copies} cop${copies === 1 ? 'y' : 'ies'}
${card.name} storm — ${spellsBefore} cop${spellsBefore === 1 ? 'y' : 'ies'}
${name} gain life
${name} heroic +1/+1 counter
${name} ward {${cost}}
Aurora Eidolon may return to hand
Bastion of Remembrance drain 1
Black Mage's Rod deals 1 damage
Blood Artist drain 1
Chain Lightning copy
Circle of the Land Druid dies — return a land from GY to hand
Combat damage — become the monarch
Combat damage — take the initiative
Consuming Sepulcher drain 1
Death Spark — may pay {1} to return to hand
Deftblade Elite provoke
Delver of Secrets — look at top card
Drannith Healer gain 1
Drannith Stinger deals 1 damage
Eldrazi Repurposer cast — create an Eldrazi Spawn
Esper Sojourners — tap or untap target permanent
Fangren Marauder gain 5
First Day of Class — ${card.morphed ? 'Morph' : card.name}
Gixian Infiltrator +1/+1 counter
Glimpse the Impossible — unplayed cards to graveyard
God-Pharaoh's Faithful gain 1
Golgari Thug dies — put target creature from GY on top of library
Guttersnipe deals 2 damage
Heaped Harvest sacrificed
Horror of the Broken Lands +2/+1
HYDRA Assault Robot deals 1 damage
Initiative — venture into Undercity
Kessig Flamebreather deals 1 damage
Luminous Phantom gain 1 (creature left)
Lunarch Veteran gain 1
Machinesmith Automaton +1/+1 counter
Molten Gatekeeper deals 1 damage
Moon-Circuit Hacker — may draw (then discard unless it entered this turn)
Mortician Beetle +1/+1 counter
Murmuring Mystic creates a Bird Illusion
Ninja of the Deep Hours draw
Okiba-Gang Shinobi — opponent discards two
Oroku Saki — draw a card, lose 1 life
Pactdoll Terror drain 1
Sadistic Glee +1/+1 counter
Sandstorm Eidolon may return to hand
Seeker of the Way prowess +1/+1 & lifelink
Sneaky Snacker returns
Spider Manifestation untaps
Stinkweed Imp destroys the creature it damaged
Sylvok Lifestaff gain 3
Undercity: ${room}
Vizier of Tumbling Sands — untap target permanent
Writhing Chrysalis +1/+1 counter
Writhing Chrysalis cast — create two Eldrazi Spawn
Young Wolf undying
Zulaport Cutthroat drain 1
```
<!-- phrases:end -->
