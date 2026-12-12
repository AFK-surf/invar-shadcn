// The parity cases of each shadcn component: which control of the live ui.shadcn.com example page to look at
// (`find`: a selector, inside the example titled `example`, with its words `text`), how to bring it into its state
// (clicks, hovers, keyboard focus, keys, or an attribute its own styles read, marked `forced`), and the cell it is
// centred in (points; pictures are 3x). `target`: what is measured once the steps ran (a portal's content);
// `union`: a second element the picture also takes in; `inViewport`: taken without resizing the page's viewport (what a
// resize closes stays open); `keep`: what stays visible when the rest is hidden.
//
// The cases live by category in scripts/cases/<category>.mjs (actions, forms, surfaces, overlays, navigation, data, chat);
// a component adds its cases to its category's file only. Every case id has a twin cell in
// packages/shadcn_twins/src/parity_<category>.pion drawn with the same words, icon, variant, size and state.

/// The page query (`preset=none`: no preset code, so the parameters below are read as they are): the Radix components in the Nova style on the neutral theme, set in Geist, Lucide icons.
export const QUERY = 'preset=none&style=nova&theme=neutral&baseColor=neutral&chartColor=neutral&font=geist&fontHeading=inherit&iconLibrary=lucide&radius=default&menuAccent=subtle&menuColor=default';

import { CASES as actions } from './cases/actions.mjs';
import { CASES as forms } from './cases/forms.mjs';
import { CASES as surfaces } from './cases/surfaces.mjs';
import { CASES as overlays } from './cases/overlays.mjs';
import { CASES as navigation } from './cases/navigation.mjs';
import { CASES as data } from './cases/data.mjs';
import { CASES as chat } from './cases/chat.mjs';
import { CASES as aiElements } from './cases/ai_elements.mjs';
import { CASES as utils } from './cases/utils.mjs';

export const CASES = { ...actions, ...forms, ...surfaces, ...overlays, ...navigation, ...data, ...chat, ...aiElements, ...utils };

// Repeated previews share source but have distinct page positions and parity images.
export function docsCases(docs) {
  const counts = new Map();
  return docs.order.flatMap((name, index) => {
    if (docs.skip.includes(name)) return [];
    const n = (counts.get(name) || 0) + 1;
    counts.set(name, n);
    return [{ name, index, id: `docs-${name}` + (n > 1 ? `-${n}` : '') }];
  });
}
