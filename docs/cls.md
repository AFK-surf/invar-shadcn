# An instance's style (`cls`): the pilot

shadcn's examples say how one instance looks with `className` (`<Alert className="max-w-md bg-amber-50">`). Here a
part takes `cls`, a list of Tailwind's words as typed values (package `tw`), merged in the order written. The pilot is
the base and four parts: `Span` (words), `Skeleton` (a shape), `Alert` (a colour its parts take) and `Button` (states,
a seat in a group). The rules are in `AGENTS.md` ("An instance's style"); this page shows how examples read.

## The examples, upstream and here

alert-colors:

```tsx
<Alert className="max-w-md border-amber-200 bg-amber-50 text-amber-900 dark:border-amber-900 dark:bg-amber-950 dark:text-amber-50">
  <AlertTriangleIcon />
  <AlertTitle>Your subscription will expire in 3 days.</AlertTitle>
  <AlertDescription>Renew now to avoid service interruption or upgrade to a paid plan to continue using the service.</AlertDescription>
</Alert>
```

```pion
<shadcn::Alert cls={[
  tw::max_w_md,
  tw::border(tw::amber_200),
  tw::bg(tw::amber_50),
  tw::text(tw::amber_900),
  tw::dark([tw::border(tw::amber_900), tw::bg(tw::amber_950), tw::text(tw::amber_50)]),
]}>
  <lucide::TriangleAlert />
  <shadcn::AlertTitle text="Your subscription will expire in 3 days." />
  <shadcn::AlertDescription text="Renew now to avoid service interruption or upgrade to a paid plan to continue using the service." />
</shadcn::Alert>
```

The title and the icon take the amber words' colour; the description keeps its own `text-muted-foreground`, as
shadcn's does (`cn-alert-description` sets it on the description itself).

button-rounded:

```tsx
<Button variant="outline" size="icon" className="rounded-full"><ArrowUpIcon /></Button>
```

```pion
<shadcn::Button label="Submit" variant={.Outline} size={.Icon} cls={[tw::rounded_full]}><lucide::ArrowUp /></shadcn::Button>
```

skeleton-avatar, skeleton-card, skeleton-table (one row):

```tsx
<Skeleton className="size-10 shrink-0 rounded-full" />
<Skeleton className="h-4 w-[150px]" />
<Skeleton className="h-4 w-2/3" />
<Skeleton className="aspect-video w-full" />
<Skeleton className="h-4 flex-1" />
<Skeleton className="h-4 w-24" />
```

```pion
<shadcn::Skeleton cls={[tw::size(10.0), tw::shrink_0, tw::rounded_full]} />
<shadcn::Skeleton cls={[tw::h(4.0), tw::w_px(150.0)]} />
<shadcn::Skeleton cls={[tw::h(4.0), tw::w_pct(2.0 / 3.0)]} />
<shadcn::Skeleton cls={[tw::aspect_video, tw::w_full]} />
<shadcn::Skeleton cls={[tw::h(4.0), tw::flex_1]} />
<shadcn::Skeleton cls={[tw::h(4.0), tw::w(24.0)]} />
```

separator-demo's words:

```tsx
<div className="leading-none font-medium">shadcn/ui</div>
<div className="text-muted-foreground">The Foundation for your Design System</div>
```

```pion
<shadcn::Span cls={[tw::leading_none, tw::font_medium]} text="shadcn/ui" />
<shadcn::Span cls={[tw::text_muted_foreground]} text="The Foundation for your Design System" />
```

The same examples run as tests, at two widths and switching between light and dark while they run:
`span_cls_test.pion`, `skeleton_cls_test.pion`, `alert_cls_test.pion`, `button_cls_test.pion`.

## What each part reads

| Part | Fields its `cls` may set | How they meet its own |
| --- | --- | --- |
| `Span` | width, height, max width, grow, shrink, basis; text colour, size, weight, leading, tabular figures | Over the type and colour it takes from the part it is in. |
| `Skeleton` | width, height, max width, grow, shrink, basis, aspect, radius, background, opacity | Its old props (`width`, `share`, `full`, `round`, ...) are the same words said first; the opacity multiplies its pulse. |
| `Alert` | width, max width, padding, background, border colour, text colour | Each side of padding over its own; beside an action, the action's room stays. The text colour reaches the title and the icon. |
| `Button` | width, max width, grow, shrink, padding, radius, background, border colour, text colour, opacity, translate | Colours replace the resting ones only: hover, focus, invalid, open and the variant's own dark rule stay the variant's. The opacity multiplies `disabled`'s, the move adds to the press nudge, a side's padding gives way to an icon's, the radius goes to its frame, fill, ring and seat. |

Any other field is a fault `assert_craft` reports. `dark(...)` takes colours only.

## The words (first set)

30 words: `w`, `w_px`, `w_pct`, `w_full`, `h`, `size`, `max_w_md`, `flex_1`, `shrink_0`, `aspect_video`, `p`, `px`, `py`,
`pl`, `pr`, `pt`, `pb`, `rounded_full`, `bg`, `border`, `text`, `text_muted_foreground`, `dark`, `text_xs`,
`font_medium`, `leading_none`, `tabular_nums`, `opacity`, `translate_x`, `translate_y`. The palette has the 4 colours
alert-colors uses (`amber_50`, `amber_200`, `amber_900`, `amber_950`), generated from Tailwind's `theme.css`.
`tw::Style` has 22 fields and the dark colours. `python3 packages/tw/scripts/gen_theme.py --words` lists the words.
