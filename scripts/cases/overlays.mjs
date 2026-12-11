// The overlays' parity cases (Dialog, Popover, Tooltip, HoverCard, DropdownMenu, ContextMenu, Menubar, AlertDialog,
// Sheet, Drawer, Command, Combobox, Sonner): see scripts/shadcn_cases.mjs for what a case says. Their Invar twins are in
// packages/shadcn_twins/src/parity_overlays.pion.

const dialogCases = [
  {
    // Radix gives the first input the focus with its words picked: the pick collapsed and the caret hidden, so the
    // picture is the focused field at rest.
    id: 'form', cell: [448, 440], find: { example: 'With Form', sel: 'button' }, target: '[data-slot=dialog-content]',
    keep: ['[data-slot=dialog-overlay]'],
    steps: [
      { click: true }, { until: "document.querySelector('[data-slot=dialog-content]')" }, { wait: 400 },
      { eval: "const e = document.activeElement; e.setSelectionRange(e.value.length, e.value.length); document.documentElement.style.caretColor = 'transparent'" },
    ],
  },
  {
    id: 'no-close', cell: [448, 200], find: { example: 'No Close Button', sel: 'button' }, target: '[data-slot=dialog-content]',
    keep: ['[data-slot=dialog-overlay]'], steps: [{ click: true }, { until: "document.querySelector('[data-slot=dialog-content]')" }, { wait: 400 }],
  },
];

// A floating content opened by its trigger, both in the picture: the content is what is measured (its words and
// icons are what the report checks for ink), the trigger taken in beside it (`union`: the twin puts it where the
// reference has it), kept where Radix's popper wrapper holds it.
const popper = (id, cell, example, content, opts = {}) => ({
  id, cell, find: { example, sel: opts.sel || 'button', text: opts.text, nth: opts.nth || 0 },
  target: `[data-slot=${content}]`, union: opts.union || '[data-state=open]:not([data-slot$=content])',
  inViewport: true, keep: ['[data-radix-popper-content-wrapper]'],
  steps: opts.steps || [{ click: true }, { until: `document.querySelector('[data-slot=${content}]')` }, { wait: 400 }],
  ...(opts.forced ? { forced: opts.forced } : {}),
});

const popoverCases = [
  popper('basic', [336, 140], 'Basic', 'popover-content'),
  // Radix gives the first input the focus with its words picked: collapsed, the caret hidden.
  popper('form', [304, 236], 'With Form', 'popover-content', {
    steps: [
      { click: true }, { until: "document.querySelector('[data-slot=popover-content]')" }, { wait: 400 },
      { eval: "const e = document.activeElement; if (e && e.setSelectionRange) e.setSelectionRange(e.value.length, e.value.length); document.documentElement.style.caretColor = 'transparent'" },
    ],
  }),
  popper('align-start', [232, 120], 'Alignments', 'popover-content', { text: 'Start' }),
  popper('align-center', [232, 120], 'Alignments', 'popover-content', { text: 'Center' }),
  popper('align-end', [232, 120], 'Alignments', 'popover-content', { text: 'End' }),
];

// A tip shown as the pointer rests on its trigger (the provider's delay is 0): the tip measured, its trigger taken in.
const tip = (id, cell, example, opts = {}) => ({
  id, cell, find: { example, sel: opts.sel || 'button', text: opts.text, nth: opts.nth || 0 },
  target: '[data-slot=tooltip-content]', union: '[data-state$=open]:not([data-slot$=content])',
  inViewport: true, keep: ['[data-radix-popper-content-wrapper]'],
  steps: [{ hover: true }, { until: "document.querySelector('[data-slot=tooltip-content]')" }, { wait: 400 }],
});

const tooltipCases = [
  tip('basic', [240, 104], 'Basic'),
  tip('top', [240, 104], 'Sides', { text: 'Top' }),
  tip('right', [280, 72], 'Sides', { text: 'Right' }),
  tip('bottom', [240, 104], 'Sides', { text: 'Bottom' }),
  tip('left', [280, 72], 'Sides', { text: 'Left' }),
  tip('icon', [240, 104], 'With Icon'),
  tip('long', [360, 140], 'Long Content'),
  tip('disabled', [300, 104], 'Disabled', { sel: '[data-slot=tooltip-trigger]' }),
  tip('kbd', [240, 104], 'With Keyboard Shortcut'),
  tip('link', [280, 104], 'On Link', { sel: 'a' }),
  tip('formatted', [240, 120], 'Formatted Content'),
];

// A hover card opened by the pointer resting on its trigger (the example's `openDelay` 100).
const card = (id, cell, text) => ({
  id, cell, find: { example: 'Sides', sel: 'button', text },
  target: '[data-slot=hover-card-content]', union: '[data-state=open]:not([data-slot$=content])',
  inViewport: true, keep: ['[data-radix-popper-content-wrapper]'],
  steps: [{ hover: true }, { until: "document.querySelector('[data-slot=hover-card-content]')" }, { wait: 500 }],
});

const hoverCardCases = [
  card('top', [304, 176], 'Top'),
  card('right', [400, 120], 'Right'),
  card('bottom', [304, 176], 'Bottom'),
  card('left', [400, 120], 'Left'),
];

// A menu opened from its trigger (a press, or the keys): the content measured, its trigger and any submenu taken in
// (`union`); `hover`: the item the pointer then rests on (highlighted), found by its words anywhere in the page.
const OPEN_MENU = (slot) => [{ click: true }, { until: `document.querySelector('[data-slot=${slot}]')` }, { wait: 400 }];
const menu = (id, cell, example, opts = {}) => ({
  id, cell, find: { example, sel: 'button', text: opts.text, nth: opts.nth || 0 },
  target: '[data-slot=dropdown-menu-content]', union: opts.union || '[data-state=open]:not([data-slot$=content])',
  inViewport: true, keep: ['[data-radix-popper-content-wrapper]'],
  steps: [
    ...(opts.keys ? [{ focus: true }, { key: ['ArrowDown', 'ArrowDown', 40] }, { until: "document.querySelector('[data-slot=dropdown-menu-content]')" }, { wait: 400 }] : OPEN_MENU('dropdown-menu-content')),
    ...(opts.hover ? [{ hover: { sel: opts.hoverSel || '[role^=menuitem]', text: opts.hover } }, { wait: opts.hoverWait || 300 }] : []),
  ],
});

const dropdownMenuCases = [
  menu('basic', [224, 312], 'Basic'),
  menu('basic-hover', [224, 312], 'Basic', { hover: 'Billing' }),
  menu('basic-keys', [224, 312], 'Basic', { keys: true }),
  menu('icons', [224, 216], 'With Icons'),
  menu('icons-destructive', [224, 216], 'With Icons', { hover: 'Log out' }),
  menu('shortcuts', [224, 272], 'With Shortcuts', { hover: 'Billing' }),
  menu('submenu', [368, 176], 'With Submenu', { hover: 'Invite users', hoverWait: 600, union: '[data-slot=dropdown-menu-sub-content]' }),
  menu('checkboxes', [224, 184], 'With Checkboxes', { hover: 'Panel' }),
  menu('radio', [224, 184], 'With Radio Group', { hover: 'Top' }),
  menu('checkboxes-icons', [288, 184], 'Checkboxes with Icons'),
  menu('radio-icons', [288, 184], 'Radio with Icons'),
  menu('destructive', [224, 208], 'With Destructive Items', { hover: 'Delete' }),
  menu('inset', [240, 400], 'With Inset'),
];

// A context menu asked for by a right click in the middle of its trigger's words (a `contextmenu` event there, as the
// pointer's secondary button sends): the menu measured alone.
const RIGHT_CLICK = (example, nth = 0) => `(() => { const e = window.__find(${JSON.stringify({ example, sel: '[data-slot=context-menu-trigger]', nth })}); const r = document.createRange(); r.selectNodeContents(e); const b = r.getBoundingClientRect(); e.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true, clientX: b.x + b.width / 2, clientY: b.y + b.height / 2, button: 2 })); })()`;
const ctx = (id, cell, example, opts = {}) => ({
  id, cell, find: { example, sel: '[data-slot=context-menu-trigger]', nth: opts.nth || 0 },
  target: '[data-slot=context-menu-content]', ...(opts.union ? { union: opts.union } : {}),
  inViewport: true, keep: ['[data-radix-popper-content-wrapper]'],
  steps: [
    { eval: RIGHT_CLICK(example, opts.nth || 0) }, { until: "document.querySelector('[data-slot=context-menu-content]')" }, { wait: 400 },
    ...(opts.hover ? [{ hover: { sel: '[role^=menuitem]', text: opts.hover } }, { wait: opts.hoverWait || 300 }] : []),
  ],
});

const contextMenuCases = [
  ctx('basic', [208, 136], 'Basic'),
  ctx('basic-hover', [208, 136], 'Basic', { hover: 'Reload' }),
  ctx('icons', [208, 168], 'With Icons', { hover: 'Delete' }),
  ctx('shortcuts', [224, 208], 'With Shortcuts', { hover: 'Reload' }),
  ctx('submenu', [400, 240], 'With Submenu', { hover: 'More Tools', hoverWait: 600, union: '[data-slot=context-menu-sub-content]' }),
  ctx('groups', [224, 368], 'With Groups, Labels & Separators'),
  ctx('checkboxes', [256, 128], 'With Checkboxes', { hover: 'Show Full URLs' }),
  ctx('radio', [208, 248], 'With Radio Group'),
  ctx('destructive', [208, 168], 'With Destructive Items', { hover: 'Delete' }),
];

// A menubar at rest, a trigger hovered, and a menu of it opened by a press on its trigger: the menu measured, the bar
// taken in (`union`).
const BAR = (example) => ({ example, sel: '[data-slot=menubar]' });
const barMenu = (id, cell, example, trigger, opts = {}) => ({
  id, cell, find: { example, sel: '[data-slot=menubar-trigger]', text: trigger },
  target: '[data-slot=menubar-content]', union: opts.union || '[data-slot=menubar]:has([data-state=open])',
  inViewport: true, keep: ['[data-radix-popper-content-wrapper]', '[data-slot=menubar]:has([data-state=open])'],
  steps: [
    { click: true }, { until: "document.querySelector('[data-slot=menubar-content]')" }, { wait: 400 },
    ...(opts.hover ? [{ hover: { sel: '[role^=menuitem]', text: opts.hover } }, { wait: opts.hoverWait || 300 }] : []),
  ],
});

const menubarCases = [
  { id: 'bar', cell: [400, 56], find: BAR('Basic') },
  { id: 'bar-hover', cell: [400, 56], find: BAR('Basic'), steps: [{ hover: { example: 'Basic', sel: '[data-slot=menubar-trigger]', text: 'Edit' } }, { wait: 300 }] },
  barMenu('open', [400, 200], 'Basic', 'File'),
  barMenu('open-hover', [400, 200], 'Basic', 'File', { hover: 'New Window' }),
  barMenu('submenu', [376, 176], 'With Submenu', 'File', { hover: 'Share', hoverWait: 600, union: '[data-slot=menubar-sub-content]' }),
  barMenu('checkboxes', [400, 200], 'With Checkboxes', 'View', { hover: 'Always Show Full URLs' }),
  barMenu('radio', [400, 232], 'With Radio', 'Profiles'),
  barMenu('icons', [400, 200], 'With Icons', 'File'),
];

// An alert dialog opened by its example's trigger, the panel measured over its overlay.
const alertCase = (id, cell, example) => ({
  id, cell, find: { example, sel: 'button' }, target: '[data-slot=alert-dialog-content]',
  keep: ['[data-slot=alert-dialog-overlay]'],
  steps: [{ click: true }, { until: "document.querySelector('[data-slot=alert-dialog-content]')" }, { wait: 400 }],
});

const alertDialogCases = [
  alertCase('basic', [448, 240], 'Basic'),
  alertCase('small', [400, 280], 'Small'),
  alertCase('media', [448, 240], 'With Media'),
  alertCase('small-media', [400, 320], 'Small With Media'),
  alertCase('destructive', [400, 320], 'Destructive'),
];

// A sheet opened by its example's trigger (`text`: its words as drawn, `capitalize` applied): the whole window taken
// (the overlay in the union), the panel measured.
const sheetCase = (id, example, text) => ({
  id, cell: [1280, 900], find: { example, sel: 'button', text }, target: '[data-slot=sheet-content]',
  union: '[data-slot=sheet-overlay]', keep: ['[data-slot=sheet-overlay]'], inViewport: true,
  steps: [{ click: true }, { until: "document.querySelector('[data-slot=sheet-content]')" }, { wait: 500 }],
});

const sheetCases = [
  sheetCase('form', 'With Form'),
  sheetCase('no-close', 'No Close Button'),
  sheetCase('top', 'Sides', 'Top'),
  sheetCase('right', 'Sides', 'Right'),
  sheetCase('bottom', 'Sides', 'Bottom'),
  sheetCase('left', 'Sides', 'Left'),
];

// A drawer opened by its example's trigger, as a sheet's: the whole window, the panel measured (vaul's slide in at rest).
const drawerCase = (id, example, text) => ({
  id, cell: [1280, 900], find: { example, sel: 'button', text }, target: '[data-slot=drawer-content]',
  union: '[data-slot=drawer-overlay]', keep: ['[data-slot=drawer-overlay]'], inViewport: true,
  steps: [{ click: true }, { until: "document.querySelector('[data-slot=drawer-content]')" }, { wait: 800 }],
});

const drawerCases = [
  drawerCase('scrollable', 'Scrollable Content'),
  drawerCase('top', 'Sides', 'Top'),
  drawerCase('right', 'Sides', 'Right'),
  drawerCase('bottom', 'Sides', 'Bottom'),
  drawerCase('left', 'Sides', 'Left'),
];

// The inline palette (in its example's card), at rest, searched and searched to nothing; a palette in its dialog, the
// cell's top 300 above the panel (a third of the 900 high page: the twin's window as tall). The caret is hidden (it
// blinks).
const INLINE = { example: 'Inline', sel: '[data-slot=command]' };
const INLINE_FIELD = { example: 'Inline', sel: '[data-slot=command-input]' };
const commandDialog = (id, example) => ({
  id, cell: [448, 900], anchor: 'top', pad: 300, find: { example, sel: 'button' }, target: '[data-slot=dialog-content]',
  keep: ['[data-slot=dialog-overlay]'],
  steps: [{ click: true }, { until: "document.querySelector('[data-slot=dialog-content]')" }, { eval: "document.documentElement.style.caretColor = 'transparent'" }, { wait: 400 }],
});

const commandCases = [
  { id: 'inline', cell: [560, 400], find: INLINE },
  { id: 'inline-search', cell: [560, 400], find: INLINE, steps: [{ click: INLINE_FIELD, stay: true }, { type: 'ca' }, { eval: "document.documentElement.style.caretColor = 'transparent'" }, { wait: 300 }] },
  { id: 'inline-empty', cell: [560, 200], find: INLINE, steps: [{ click: INLINE_FIELD, stay: true }, { type: 'xyz' }, { eval: "document.documentElement.style.caretColor = 'transparent'" }, { wait: 300 }] },
  commandDialog('dialog', 'Basic'),
  commandDialog('dialog-shortcuts', 'With Shortcuts'),
  commandDialog('dialog-groups', 'With Groups'),
];

// A toast shown by its example's button (sonner at the window's bottom right): the front one measured, those behind it
// in the cell above it; `stack`: three, one after another; `expanded`: the pointer over them.
const SHOW = (example) => ({ example, sel: 'button' });
const FRONT = '[data-sonner-toast][data-front=true]';
const toastCase = (id, example, opts = {}) => ({
  id, cell: opts.cell || [420, 120], find: SHOW(example), target: FRONT, inViewport: true,
  keep: ['[data-sonner-toaster]'],
  steps: opts.steps || [{ click: true }, { until: `document.querySelector('${FRONT}')` }, { wait: 800 }],
});

const sonnerCases = [
  toastCase('basic', 'Basic'),
  toastCase('description', 'With Description'),
  toastCase('stack', 'Basic', { cell: [420, 160], steps: [{ click: true }, { wait: 600 }, { click: true }, { wait: 600 }, { click: true }, { wait: 900 }] }),
];

// A combobox's input group at rest (as its example has it: 352 wide), and open from its chevron: the list measured,
// the input taken in beside it; its chips (several chosen).
const GROUP = (example) => ({ example, sel: '[data-slot=input-group]' });
const comboOpen = (id, example, cell) => ({
  id, cell, find: { example, sel: '[data-slot=input-group-button]' }, target: '[data-slot=combobox-content]',
  union: '[data-slot=input-group]:has([aria-expanded=true])', inViewport: true,
  keep: ['[data-slot=combobox-content]'],
  steps: [{ click: true }, { until: "document.querySelector('[data-slot=combobox-content]')" }, { wait: 400 }],
});

const comboboxCases = [
  { id: 'basic', cell: [400, 64], find: GROUP('Basic') },
  { id: 'disabled', cell: [400, 64], find: GROUP('Disabled') },
  { id: 'invalid', cell: [400, 64], find: GROUP('Invalid') },
  comboOpen('basic-open', 'Basic', [440, 280]),
  comboOpen('groups-open', 'With Groups', [440, 400]),
  { id: 'multiple', cell: [400, 64], find: { example: 'Combobox Multiple', sel: '[data-slot=combobox-chips]' } },
];

export const CASES = {
  dialog: {
    example: 'dialog-example',
    docs: {
      order: ['dialog-demo', 'dialog-close-button', 'dialog-no-close-button', 'dialog-sticky-footer', 'dialog-scrollable-content', 'dialog-rtl'],
      skip: ['dialog-rtl'],
    },
    cases: dialogCases,
  },
  popover: {
    example: 'popover-example',
    docs: {
      order: ['popover-demo', 'popover-basic', 'popover-alignments', 'popover-form', 'popover-rtl'],
      skip: ['popover-rtl'],
    },
    cases: popoverCases,
  },
  tooltip: {
    example: 'tooltip-example',
    docs: {
      order: ['tooltip-demo', 'tooltip-sides', 'tooltip-keyboard', 'tooltip-disabled', 'tooltip-rtl'],
      skip: ['tooltip-rtl'],
    },
    cases: tooltipCases,
  },
  'hover-card': {
    example: 'hover-card-example',
    docs: {
      order: ['hover-card-demo', 'hover-card-basic', 'hover-card-sides', 'hover-card-rtl'],
      skip: ['hover-card-basic', 'hover-card-rtl'],
    },
    cases: hoverCardCases,
  },
  'dropdown-menu': {
    example: 'dropdown-menu-example',
    docs: {
      order: [
        'dropdown-menu-demo',
        'dropdown-menu-basic',
        'dropdown-menu-submenu',
        'dropdown-menu-shortcuts',
        'dropdown-menu-icons',
        'dropdown-menu-checkboxes',
        'dropdown-menu-checkboxes-icons',
        'dropdown-menu-radio-group',
        'dropdown-menu-radio-icons',
        'dropdown-menu-destructive',
        'dropdown-menu-avatar',
        'dropdown-menu-complex',
        'dropdown-menu-rtl',
      ],
      skip: ['dropdown-menu-rtl'],
    },
    cases: dropdownMenuCases,
  },
  'context-menu': {
    example: 'context-menu-example',
    docs: {
      order: [
        'context-menu-demo',
        'context-menu-basic',
        'context-menu-submenu',
        'context-menu-shortcuts',
        'context-menu-groups',
        'context-menu-icons',
        'context-menu-checkboxes',
        'context-menu-radio',
        'context-menu-destructive',
        'context-menu-rtl',
      ],
      skip: ['context-menu-rtl'],
    },
    cases: contextMenuCases,
  },
  menubar: {
    example: 'menubar-example',
    docs: {
      order: ['menubar-demo', 'menubar-checkbox', 'menubar-radio', 'menubar-submenu', 'menubar-icons', 'menubar-rtl'],
      skip: ['menubar-rtl'],
    },
    cases: menubarCases,
  },
  'alert-dialog': {
    example: 'alert-dialog-example',
    docs: {
      order: ['alert-dialog-demo', 'alert-dialog-basic', 'alert-dialog-small', 'alert-dialog-media', 'alert-dialog-small-media', 'alert-dialog-destructive', 'alert-dialog-rtl'],
      skip: ['alert-dialog-rtl'],
    },
    cases: alertDialogCases,
  },
  sheet: {
    example: 'sheet-example',
    docs: {
      order: ['sheet-demo', 'sheet-side', 'sheet-no-close-button', 'sheet-rtl'],
      skip: ['sheet-rtl'],
    },
    cases: sheetCases,
  },
  drawer: {
    example: 'drawer-example',
    docs: {
      order: ['drawer-demo', 'drawer-scrollable-content', 'drawer-sides', 'drawer-dialog', 'drawer-rtl'],
      skip: ['drawer-rtl'],
    },
    cases: drawerCases,
  },
  command: {
    example: 'command-example',
    docs: {
      order: ['command-demo', 'command-basic', 'command-shortcuts', 'command-groups', 'command-scrollable', 'command-rtl'],
      skip: ['command-rtl'],
    },
    cases: commandCases,
  },
  sonner: {
    example: 'sonner-example',
    docs: {
      order: ['sonner-demo', 'sonner-types', 'sonner-description', 'sonner-position'],
      skip: [],
    },
    cases: sonnerCases,
  },
  combobox: {
    example: 'combobox-example',
    docs: {
      order: [
        'combobox-demo',
        'combobox-basic',
        'combobox-multiple',
        'combobox-clear',
        'combobox-groups',
        'combobox-custom',
        'combobox-invalid',
        'combobox-disabled',
        'combobox-auto-highlight',
        'combobox-popup',
        'combobox-input-group',
        'combobox-rtl',
      ],
      skip: ['combobox-rtl'],
    },
    cases: comboboxCases,
  },
};

// This category's components by wave (JSON: scripts/parity_report.py reads it): a wave's report and its
// docs/parity/<wave>.md take them in.
export const WAVES = {"w0": ["dialog"], "overlays": ["popover", "tooltip", "hover-card", "dropdown-menu", "context-menu", "menubar", "alert-dialog", "sheet", "drawer", "command", "sonner", "combobox"]};
