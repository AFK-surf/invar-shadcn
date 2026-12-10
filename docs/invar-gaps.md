# What this library waits for in Invar

Framework primitives and behaviour this library needs and does not make up for itself (`AGENTS.md`: they go upstream
into `AFK-surf/invar` first). Each says what is missing, where it shows, and what this library does meanwhile.

| Missing in `invar` | Where it shows here | Meanwhile |
| --- | --- | --- |
| `headless::disclosure` has no `in_node` (`headless::button` has) | `shadcn_parts::trigger_node`: a trigger whose own box claims its slot (no pressable part inside it) is made pressable with `headless::button`, so a slot that says it opens something (`TriggerSlot`'s `expanded`) is not read out as expanded or collapsed | Nothing: a trigger holding a Button (the usual case) reads it out through the Button. Popover, Collapsible and the like will need it. |
| A node casts one shadow, with no spread | the select content's `shadow-md` (two shadows) | The larger one is drawn (`docs/parity/w0.md`). |
| Item-aligned placement (the chosen item over the trigger) | Select's default `position` | The content is placed as `popper` (under the trigger). |
| Words have no underline decoration | the link button's hover underline | A 1 pt line under the words (`underline-offset-4`). |
| Web lines keep a line of a fractional height as given, where Chrome lays it out on whole device pixels (`ui/src/text.pion`, `set_line`) | `text-sm leading-snug` (19.25 pt): what follows sits a third of a point lower | Kept, measured (`docs/parity/w0.md`). |
| A node holding words loses their size once it holds any other node | the link button's underline | The words and what goes over them are put side by side in one box. |
| A node's `ink` is its own (unset: the theme's foreground, `ui/src/view_host.pion`), and a shape's `tint` is its own colour | `currentColor`: an icon, a spinner or a key taking the words' colour of the part it is in | `shadcn_parts::provide_text_ink` / `text_ink`. |
| Typeahead while a selector's content is open, the focus on its trigger (Radix moves the highlight by the letters typed) | Select: a letter with the content open moves nothing (on the closed trigger it chooses, as Radix does) | Not done here. |
| A selector's `controls` (aria-controls) cannot be said by its caller | Select's trigger | Not said. |

