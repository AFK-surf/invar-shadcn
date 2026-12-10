# Invar shadcn

[shadcn/ui](https://ui.shadcn.com)'s components for [Invar](https://github.com/AFK-surf/invar), written in pure
[Pion](https://github.com/AFK-surf/pion). The names, parts, variants and sizes are shadcn's own, so code written for
shadcn reads the same here; the look is the one ui.shadcn.com shows by default (the Nova style, the neutral theme),
held to it pixel for pixel; the behaviour (keyboard, focus, screen readers) is Invar's `headless` package.

```pion
import "shadcn"

<shadcn::ShadcnProvider in={root} mode={.Dark} ground>
  <shadcn::Card max_width={384.0}>
    <shadcn::CardHeader>
      <shadcn::CardTitle text="Login to your account" />
      <shadcn::CardDescription text="Enter your email below to login to your account" />
    </shadcn::CardHeader>
    <shadcn::CardContent>
      <shadcn::Input placeholder="m@example.com" />
    </shadcn::CardContent>
    <shadcn::CardFooter>
      <shadcn::Button label="Login" full />
    </shadcn::CardFooter>
  </shadcn::Card>
</shadcn::ShadcnProvider>
```

## Components

| Component | Parts | Package |
| --- | --- | --- |
| Button | `variant`: default, destructive, outline, secondary, ghost, link; `size`: xs, sm, default, lg, icon-xs, icon-sm, icon, icon-lg | `shadcn_actions` |
| Input | placeholder, disabled, `aria-invalid`, password | `shadcn_forms` |
| Select | `SelectTrigger`, `SelectValue`, `SelectContent`, `SelectGroup`, `SelectLabel`, `SelectItem`, `SelectSeparator` | `shadcn_forms` |
| Card | `CardHeader`, `CardTitle`, `CardDescription`, `CardAction`, `CardContent`, `CardFooter` | `shadcn_surfaces` |
| Dialog | `DialogTrigger`, `DialogContent`, `DialogHeader`, `DialogTitle`, `DialogDescription`, `DialogFooter`, `DialogClose` | `shadcn_overlays` |

`shadcn` is the facade (every tag); `shadcn_tokens` holds the theme (shadcn's CSS variables, light and dark,
generated from upstream) and the style's scale; `shadcn_parts` what the packages share. `shadcn_shots`, outside the
workspace, draws the offscreen evidence and the parity cells (`docs/parity/`).

## Working on it

Read [`AGENTS.md`](AGENTS.md). The quick loop is one package (`$PIONC test --package shadcn_forms packages/shadcn_forms`);
the whole workspace is `$PIONC fmt --check && $PIONC check && $PIONC test`.
