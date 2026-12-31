---
name: retro-web-2000
description: >
  Builds or reviews a page or component in the look of late 1990s and early
  2000s web portals: gray dotted desktop, beige side columns, blue links,
  beveled buttons and system fonts, with a light and a dark theme, on a
  semantic, accessible and responsive base.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: web
argument-hint: "[page or component to build | review <path>]"
disable-model-invocation: true
---

# Retro Web 2000

Build or review web UI in the style of a portal from about 1998 to 2003. The style is a deliberate, ironic costume over modern HTML: gray desktop, beige columns, blue links, yellow action boxes and beveled buttons.

## Usage

```
/retro-web-2000 <page or component>   # Build it in this style
/retro-web-2000 review <path>         # Report where existing UI breaks the style, change nothing
/retro-web-2000                       # Print the principles and ask what to build
```

## Workflow

1. Read the project's existing styles, templates and components. Reuse its component structure and build tools.
2. Add the tokens from section 2 to the project's global stylesheet. If the project already has tokens with the same names, map the values and do not declare them twice.
3. Build the page from the skeleton in section 4 and the components in section 5. Use only what the page needs. The header, ticker and footer are on every page.
4. Write the interface text in the language of the project, with the voice from section 7.
5. Open the page in a browser at 1280px and 390px wide, in the light and the dark theme, then check it against section 8.

In `review` mode, run section 8 against the given path. Report each failed item with its `file:line` and the correct value, and edit nothing.

## Original content only

The style belongs to an era, not to a company. Keep it free of other people's property:

- Do not copy logos, badges, icons, sounds, GIFs or mascots of real browsers, operating systems, chat programs or websites. Draw original art, or use text and CSS.
- Do not use real product names in interface text, for example in a "best viewed with" badge. Write a neutral line such as "Best viewed at 800x600".
- Invent the site name, slogan, nicknames, guestbook entries and sponsor names. Do not copy them from an existing site.
- Do not present invented counters, votes or online users as real data. Connect them to real values or leave them out.

## 1. Principles

1. **Period costume, modern skeleton.** The look is from 2000. The HTML is semantic and accessible: landmarks, labels, alt text, a visible focus outline and `prefers-reduced-motion`.
2. **Function in the center, jokes at the edge.** The main task is the most visible element on every screen. Humor lives in the sidebar, the ticker, the footer and the ornaments.
3. **Sharp and flat.** Every radius is 0. There are no gradients and no soft shadows. Depth comes only from the bevel tokens.
4. **Ornaments never block the way.** They use `pointer-events: none` and stop under `prefers-reduced-motion`. The page has no button, switch or note about motion or ornaments.
5. **Serious topics stay serious.** Privacy, rules, deletion and errors end with a clear statement and one clear choice.

## 2. Tokens

```css
:root {
  --font-body: Verdana, Tahoma, "DejaVu Sans", sans-serif;
  --font-display: Georgia, "Times New Roman", Times, serif;
  --font-mono: "Courier New", Courier, monospace;

  color-scheme: light dark;           /* follow the device until the visitor chooses */

  /* light-dark(light theme, dark theme) */
  --color-bg: light-dark(#EAEAEA, #161616);                /* gray desktop */
  --color-on-bg: light-dark(#111111, #E8E8E8);
  --color-on-bg-muted: light-dark(#555555, #B0B0B0);
  --color-link: light-dark(#0000CC, #A3BBFF);
  --color-link-visited: light-dark(#551A8B, #D6B3F5);
  --color-link-hover: light-dark(#990000, #FFA8A8);
  --color-error: light-dark(#CC0000, #FF9090);
  --color-danger: light-dark(#990000, #FFA8A8);            /* error text on gray buttons */

  --color-primary: light-dark(#0000CC, #2B3FC4);           /* blue areas: bands, heads, selected state */
  --color-on-primary: #FFFFFF;
  --color-primary-text: light-dark(#0000CC, #A3BBFF);      /* blue text and icons on a surface */
  --color-action: light-dark(#FFCC00, #E6B800);            /* primary action, notice, winner */
  --color-action-hover: light-dark(#FFD633, #FFCC00);
  --color-on-action: #000000;
  --color-hot: light-dark(#FF6600, #F06000);               /* one promotion box, away status */
  --color-on-hot: #000000;

  --color-surface: light-dark(#FFFFFF, #242424);           /* portal body, boxes, inputs */
  --color-surface-low: light-dark(#F5F5DC, #302E22);       /* beige: menu, side columns, zebra rows */
  --color-surface-high: light-dark(#D4D0C8, #45423C);      /* gray: header, footer, box heads, buttons */
  --color-on-surface: light-dark(#111111, #E8E8E8);
  --color-on-surface-muted: light-dark(#444444, #C0C0C0);
  --color-outline: light-dark(#666666, #909090);           /* every 1px frame */
  --color-outline-variant: light-dark(#999999, #666666);   /* inner dividers */

  --color-bevel-light: light-dark(#FFFFFF, #7C776D);
  --color-bevel-mid: light-dark(#A09C94, #2A2824);
  --color-bevel-dark: light-dark(#666666, #111111);
  --bevel-raised: inset 1px 1px 0 var(--color-bevel-light), inset -1px -1px 0 var(--color-bevel-mid);
  --bevel-pressed: inset 1px 1px 0 var(--color-bevel-dark), inset -1px -1px 0 var(--color-bevel-light);

  --color-terminal: #111111;          /* visitor counter background */
  --color-lcd: #33FF33;
  --color-online: light-dark(#1E9E1E, #4CC94C);            /* buddy list status square */
  --color-focus: var(--color-on-bg);

  --radius: 0;
  --content-width: 1024px;
  --line-height: 1.45;
}
:root[data-theme="light"] { color-scheme: light; }
:root[data-theme="dark"] { color-scheme: dark; }

html {
  background: var(--color-bg) radial-gradient(var(--color-surface-high) 1px, transparent 1px) 0 0 / 8px 8px;
}

body {
  margin: 0;
  padding: 16px 12px;
  color: var(--color-on-bg);
  font: 13px/var(--line-height) var(--font-body);
}

a { color: var(--color-link); text-decoration: underline; }
a:visited { color: var(--color-link-visited); }
a:hover { color: var(--color-link-hover); }
:focus-visible { outline: 2px dotted var(--color-focus); outline-offset: 1px; }

/* Plain links and the focus outline on a filled area */
.on-blue { --color-focus: var(--color-on-primary); }
.on-yellow, .on-orange { --color-focus: var(--color-on-action); }
:is(.on-blue, .on-yellow, .on-orange) a:not(.btn) { color: inherit; }
```

Put `on-blue`, `on-yellow` or `on-orange` on every element with that background: the ticker, blue heads, action box, notice, consent band and promotion box. Without it, a dark theme link is unreadable there.

The dot pattern on `html` is the only permitted use of a gradient function. It draws dots, not a color transition.

Color rules:

- Use a token in every component. Do not write a raw color value outside `:root`.
- Yellow marks the primary action, a notice or a winner. Never use it as decoration.
- Links are always underlined, except inside the top menu's active item and tile links that have their own frame.
- Load no web font.
- The color words in this skill name tokens, not fixed colors. White is `--color-surface`, beige is `--color-surface-low`, gray is `--color-surface-high` and black text is the `on-` token of its area. A blue area is `--color-primary`. Blue text, a blue icon or a blue frame is `--color-primary-text`.

### Light and dark theme

Every page supports both themes. The dark theme is the same portal at night: charcoal desktop, dark beige columns, dark gray buttons with the same bevels, and the same yellow action.

- The page follows the device setting until the visitor chooses. The theme button in the header changes it.
- Before you write any theme code, search the project for what it already has: a theme button, a theme library, a theme class or attribute, a preference cookie or a user settings table. Save the choice there, in the project's own way, and connect the tokens to its class or attribute. Add no second mechanism.
- Only when the project has none of these, save the choice in a cookie that the server sets with `HttpOnly`, `Secure` and `SameSite=Lax`. The server accepts only `light` and `dark`, and writes the value into `<html data-theme="...">`, so no page flashes in the wrong theme. The code below is for this case.
- A static site without either has no place to save the choice. Leave out the `fetch` line there, and tell the user that the choice holds only until the next page load.
- Do not write a separate style rule for one theme in a component. When a color fails in one theme, correct its token.
- Give an image or drawing with a transparent background a frame on `--color-surface`, and check it in both themes.

```html
<button class="btn btn-icon" id="theme-button" type="button" aria-label="Change between light and dark theme"><!-- icon --></button>
```

```js
const root = document.documentElement;
const systemDark = matchMedia("(prefers-color-scheme: dark)");
document.getElementById("theme-button").addEventListener("click", () => {
  const isDark = root.dataset.theme ? root.dataset.theme === "dark" : systemDark.matches;
  root.dataset.theme = isDark ? "light" : "dark";
  fetch("/theme", { method: "POST", body: new URLSearchParams({ theme: root.dataset.theme }) });
});
```

## 3. Typography

| Role                                | Font    | Size                                                   |
|-------------------------------------|---------|--------------------------------------------------------|
| Logo                                | display | 40/44px, 700, `--color-primary-text`; 24px below 960px |
| Page title                          | display | 26px                                                   |
| H2 and H3 on a text page            | display | 24px and 19px                                          |
| Title of an action box              | display | 22px                                                   |
| Section title above a grid          | display | 18px with a 2px `--color-outline` line below           |
| Body                                | body    | 13px                                                   |
| Box head                            | body    | 13px/18px, 700                                         |
| Small text, filters, footer         | body    | 12px; footnotes 11px                                   |
| Ticker, counters, statistics, times | mono    | 12px, 700                                              |
| Number on a choice button           | mono    | 18px, 700                                              |

A short word in capitals is allowed for emphasis inside the promotion box only. Format numbers and dates for the locale of the project.

## 4. Page skeleton

The whole site is one framed box, centered on the dotted desktop: `max-width: var(--content-width)`, surface background, 1px outline.

1. **Header:** gray, 1px line below, 12px padding. Logo and a 12px slogan on the left. A framed mono "Best viewed at 800x600" line, the theme button and the yellow primary action on the right. None of these three wraps to a second line. The theme button stays visible at every width. Put no badge or label next to the logo.
2. **Ticker:** blue band, white bold mono 12px, items separated by a star. Every page has it, at every width. It always moves, also under reduced motion, and one pass takes about 28 seconds. It pauses only while the pointer or the focus is on it, so that a visitor can click a link.
3. **Top menu:** beige, centered, bold 13px, items separated by a muted `|` that comes from CSS. The active page has `aria-current="page"`, dark text and no underline.
4. **Main:** 16px vertical padding. The home page has three columns: `grid-template-columns: 230px minmax(0, 1fr) 240px`. Side columns are beige with 1px dividers and 12px gaps. Inner pages have one column, at most 720px wide.
5. **Footer:** gray, centered, 1px line above, 10px gaps. Secondary menu, the footer line below and visitor counter. Nothing else, and no settings buttons.

### Footer line

Each new site gets one of these lines at random. Do not choose by taste: run the command once, divide the seconds it prints (00 to 59) by 12, and take the line whose number is the remainder plus 1.

```bash
date +%S
```

1. This page was tested on one computer, and that computer has since retired.
2. Made at night, while nobody needed the phone line.
3. If something looks crooked, tilt your monitor.
4. Still under construction. The builder is on a tea break.
5. You reached the bottom. Most of our plans did not.
6. Please bookmark us. We forget our own address.
7. Designed with a ruler, a calculator and too much free time.
8. This footer is the most carefully written part of the site.
9. Our redesign is planned for the year 2000.
10. This page loads faster if you look away for a moment.
11. A printed copy of this page makes a fine coaster.
12. The internet café closes in ten minutes. Save your work.

Write the line in the language of the project, so that the joke sounds natural there. If the site supports several languages, pick one line, translate it into each of them, and store it with the project's other translations, so the footer follows the chosen language. Use the same line on every page of the site. If the site already has a footer line, keep it, unless the user asks for a new one.

### Breakpoints

- **960px and below:** sticky 52px header. Slogan, "Best viewed" line and top menu are hidden; a `details` menu replaces them. The ticker stays. Side columns move below the main content or fold into `details`. Touch targets are at least 44px.
- **760px and below:** two-column work layouts become one column.
- **640px and below:** the portal frame and the body padding disappear. Footer links become small framed buttons without the separator.
- **520px and below:** rows of ten choice buttons become a 5 by 2 grid. Low-value table columns are hidden.

## 5. Components

### Buttons

- **Base:** gray background, 1px outline, `--bevel-raised`, padding 4px 12px, bold 13px. Hover changes the text to `--color-primary-text`. `:active` uses `--bevel-pressed`.
- **Primary:** `--color-action` with black text, hover `--color-action-hover`. Use one per view.
- **Danger:** base button with `--color-danger` text.
- **Icon:** 28px square, 36px for share actions. It needs an accessible name.
- **Segmented:** adjacent base buttons. The selected one is blue with white text and `--bevel-pressed`, and has `aria-pressed="true"`.
- **Disabled:** opacity 0.6 and `cursor: not-allowed`. Use `cursor: wait` only while a request runs.

```css
.btn {
  padding: 4px 12px;
  border: 1px solid var(--color-outline);
  border-radius: var(--radius);
  background: var(--color-surface-high);
  box-shadow: var(--bevel-raised);
  color: var(--color-on-surface);
  font: 700 13px/var(--line-height) var(--font-body);
  cursor: pointer;
}
.btn:hover { color: var(--color-primary-text); }
.btn:active, .btn[aria-pressed="true"] { box-shadow: var(--bevel-pressed); }
.btn[aria-pressed="true"] { background: var(--color-primary); color: var(--color-on-primary); }
.btn-primary { background: var(--color-action); color: var(--color-on-action); }
.btn-primary:hover { background: var(--color-action-hover); color: var(--color-on-action); }
.btn-danger { color: var(--color-danger); }
```

### Boxes

- **Card:** white, 1px outline. The head is gray with a line below, padding 4px 8px, bold 13px. A blue head with white text marks filters and forms. The body has 8px padding.
- **Action box:** yellow, 2px outline, 12px padding, centered, display title. It holds the main task of the page, for example a vote, a search or a sign-up.
- **Choice row** inside an action box: equal columns, 4px gap, white 44px high buttons with an 18px mono number. Hover is beige with blue text. The selected button is blue and pressed. Label both ends of the scale in bold 11px.
- **Promotion box:** orange with black text, display title, 12px text and one white button. Use at most one per page.
- **Info band:** beige, 1px outline, blue icon, bold 13px title, and a close button on the right.
- **Notice:** yellow, 2px outline, 12px padding, for messages the user must not miss.
- **Statistics list:** bold mono 12px, bullet before each line, number in blue.
- **Tag:** beige, 1px outline, 12px, padding 1px 6px.

```css
.card { border: 1px solid var(--color-outline); background: var(--color-surface); }
.card-head {
  margin: 0;
  padding: 4px 8px;
  border-bottom: 1px solid var(--color-outline);
  background: var(--color-surface-high);
  font: 700 13px/18px var(--font-body);
}
.card-head.on-blue { background: var(--color-primary); color: var(--color-on-primary); }
.card-body { padding: 8px; }
.action-box { padding: 12px; border: 2px solid var(--color-outline); background: var(--color-action); color: var(--color-on-action); text-align: center; }
```

### Buddy list

A nod to desktop chat programs, made from the tokens of this skill. Use a card with a blue head. Each row has a 10px status square (`--color-online` for online, `--color-hot` for away), a bold nickname and an 11px italic status line. Give the status as text too, not only as a color. A sign-in message is a 250px card at the bottom right with `role="status"`.

### Forms

- **Inputs:** white, padding 4px 6px, 2px sunken border with `border-color: var(--color-bevel-dark) var(--color-bevel-light) var(--color-bevel-light) var(--color-bevel-dark)`. Below 960px the font size is 16px, because iOS zooms the page on smaller input text.
- **Form table:** grid of `170px 1fr`. The label cell is beige, right-aligned, bold 12px. Cells have `--color-outline-variant` dividers. It becomes one column below 640px.
- **Radio scale:** 28px beveled squares over real radio inputs. The selected one is blue and pressed.
- **Checkbox:** `accent-color: var(--color-primary)`.
- **Character counter:** right-aligned muted mono 11px.
- **Error:** bold 12px `--color-error` text next to its field, with `role="alert"` and no box. It is hidden while empty.

### Guestbook

White entries with a 1px outline. The gray head row holds a blue mono entry number, the bold nickname, the muted place and, on the right, the muted mono time. The message has 8px padding. Escape every visitor text.

### Bulletin board

White table with a 1px outline. The head row is blue with white 12px text. Even rows are beige. Columns: icon, bold blue board name with an 11px description, centered mono counts, and last post. A post is a `150px 1fr` grid with a beige author column. Quotes are beige with a bold author line. The empty state is one muted sentence.

### Media

- **Frame:** 2px outline and 8px padding on a beige background.
- **Upload area:** beige, 2px dashed outline, padding 32px 16px, centered blue text and icon. On hover and drag the background turns yellow, and the frame, text and icon turn `--color-on-action`. A real file input stays reachable by keyboard.
- **Bar list:** one row per value, bold mono 12px label, 12px high white track, blue fill, muted number.

### Podium

Three columns with bottom alignment in the order second, first, third. In the HTML the order is first, second, third, so a screen reader reads the ranking correctly; `order` moves the columns visually. The first place is yellow with a 2px outline and stands 28px higher, the second 14px higher.

### Word art

One headline per site at most: Impact or "Arial Black", capitals, one flat color, 1px dark stroke, hard 2px shadow, `skewX(-8deg) rotate(-4deg)`.

### Chat log

White block with a sunken border, 13px mono. Commands are bold black. Joins are green `light-dark(#006E00, #7FD67F)`, quits navy `light-dark(#00007F, #9DB2FF)`, actions purple `light-dark(#8A008A, #E5A3E5)` and notices maroon `light-dark(#7F0000, #FF9C9C)`. Add these four as tokens to `:root` when you use the component.

### Consent band and ornaments

- **Consent band:** yellow strip below the header, 12px text, a details link and two buttons. Accept and refuse have the same size and are equally easy to reach.
- **Visitor counter:** `--color-terminal` background, `--color-lcd` bold mono 15px, 3px letter spacing, sunken border. Give the number as normal text to screen readers.
- **Snow, cursor trail, page shake:** add one only when the user asks for it, and start none of them under reduced motion.

```css
/* The ticker track holds its items twice, the second copy with aria-hidden and inert, so the loop has no gap. */
.ticker { overflow: hidden; }
.ticker-track { display: flex; width: max-content; animation: ticker 28s linear infinite; }
.ticker-track > * { flex: none; min-width: var(--content-width); } /* a copy is never narrower than the band */
.ticker:is(:hover, :focus-within) .ticker-track { animation-play-state: paused; }
@keyframes ticker { to { transform: translateX(-50%); } }

@media (prefers-reduced-motion: reduce) {
  :not(.ticker-track), ::before, ::after { animation: none !important; transition: none !important; }
}
```

### Icons

Use one outlined icon set for functions such as upload, menu, info and close. Use emoji only for categories and moods, and hide a decorative emoji with `aria-hidden="true"`.

## 6. Page patterns

- **Long text** (rules, privacy, article): one white box, at most 720px, 1px outline, 16px padding, line height 1.6, display headings. Start each numbered rule with a bold sentence that states it, then explain it. Keep jokes out of rules and privacy text.
- **Article list:** white box. Each item has an underlined blue title, a muted date and a one-sentence summary.
- **404:** the long-text box with an original illustration, a display title that says what is missing, one sentence with possible reasons and one yellow button that leads back.
- **Personal list:** 88px square thumbnails, bold title and an 11px muted detail line.
- **Empty state:** one muted sentence, plus an action only when the user can add the missing item.

## 7. Voice

- Short, informal and direct. Address the reader as a friend, in the informal form when the language has one.
- **Self-irony:** the site jokes about itself and the time it wastes, never about the user.
- **Period references:** guestbooks, internet cafés, dial-up sounds, bookmarks, screen resolutions. Refer to habits, not to brands.
- **Nicknames** in examples follow the period style: `~mystery~`, `_-=StaR=-_`, `*north_star*`.
- **Buttons** name the action: "Sign the guestbook", "Upload a photo".
- **Errors** give the reason and the next step, and do not blame the user.

## 8. Checklist

- [ ] Every color comes from a token, and no raw value stands outside `:root`.
- [ ] Every radius is 0, and depth comes only from the two bevel tokens.
- [ ] No gradient is visible except the dot pattern of the desktop.
- [ ] Headings use the display font, body text the 13px body font, numbers the mono font.
- [ ] Yellow appears only on the primary action, a notice or a winner.
- [ ] Links are underlined and turn dark red on hover.
- [ ] The dotted focus outline is visible on every interactive element.
- [ ] The page works in the light and the dark theme, follows the device setting first, and has a theme button in the header.
- [ ] Text contrast is at least 4.5:1 in both themes, also for links on blue, yellow and orange areas.
- [ ] The header has no badge or label next to the logo.
- [ ] At 390px there is one column, no horizontal scroll and touch targets of at least 44px.
- [ ] The ticker is on every page and moves at every width, also under `prefers-reduced-motion`. Every other animation stops there.
- [ ] The page has no button or note about motion or ornaments.
- [ ] Images have alt text, and status is never shown by color alone.
- [ ] No real brand, logo, slogan, badge or copied text appears on the page.
