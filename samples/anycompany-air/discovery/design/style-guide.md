# AnyCompany Air style guide

The look of the AnyCompany Air app and website, for anyone building a screen for us. The app and the website share one design: the same colors, type, and components, laid out for the phone and for a wide browser window.

## Colors

| Name | Value | Use |
|------|-------|-----|
| Sky navy | `#0b2545` | Headers, the navigation bar, headings |
| Runway blue | `#1d6fb8` | Primary buttons, links, the selected tab |
| Signal amber | `#f2a900` | Warnings: delays, gate changes, tight connections |
| Alert red | `#c62828` | Cancellations and errors only |
| Cloud | `#f4f7fb` | Page background |
| White | `#ffffff` | Cards and sheets |
| Slate | `#5b6b7f` | Secondary text |
| Hairline | `#d8e0ea` | Dividers and card borders |

Text on Runway blue and Sky navy is white. Never put Signal amber text on white: use it as a background with Sky navy text.

## Type

- **Font:** "Avenir Next", then "Segoe UI", Roboto, Helvetica, Arial, sans-serif. We do not ship a web font.
- **Headings:** 600 weight, 22 px on the phone and 28 px on the website.
- **Body:** 15 px, line height 1.45.
- **Flight numbers and times:** tabular figures, 600 weight, such as "Flight 1042 · 07:15 → 09:40".

## Shape and spacing

- Corner radius 8 px for cards and buttons, 16 px for bottom sheets.
- Spacing in steps of 8 px.
- Cards have a 1 px Hairline border and no shadow.
- Every button, link, and tab is at least 44 × 44 px, so it is easy to tap on the phone.

## Wordmark

The plane, then "AnyCompany Air" in 600 weight, both white on Sky navy. The plane is 22 px on the phone and 24 px on the website, with 8 px before the text. Draw it inline, as below; we do not ship it as an image file.

```html
<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="#fff" d="M2 13l9-2 4-8h2l-2 8 6 1 2-2h1l-1 4 1 4h-1l-2-2-6 1 2 8h-2l-4-8-9-2z"/></svg>
```

## Components

- **Top bar:** Sky navy, with the wordmark on the left, in the app and on the website. On the website it also holds the links Book, My trips, Check-in, and Help.
- **Tab bar (app only):** at the bottom, white, with Home, My trips, Boarding pass, and Account. The selected tab is Runway blue.
- **Primary button:** Runway blue, white text, full width on the phone, at most 320 px wide on the website.
- **Secondary button:** white, Runway blue text, 1 px Runway blue border.
- **Flight card:** the route in large type ("LIS → AMS"), the flight number and times below it, and a status pill on the right: On time (green text on a pale green background), Delayed (Sky navy on Signal amber), Cancelled (white on Alert red).
- **Notice banner:** full width under the top bar, Signal amber or Alert red, with one line of text and one action.

## Wording

Short and calm. Say what happened, then what the customer can do: "Your flight 1042 is cancelled. We have saved you a seat on flight 1046." Use "you" and "we", never "the passenger". No exclamation marks.

## Our CSS

An excerpt from the website's stylesheet, as our front-end team uses it:

```css
:root {
  --sky-navy: #0b2545;
  --runway-blue: #1d6fb8;
  --signal-amber: #f2a900;
  --alert-red: #c62828;
  --cloud: #f4f7fb;
  --slate: #5b6b7f;
  --hairline: #d8e0ea;
  --radius: 8px;
  --font: "Avenir Next", "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}

body { background: var(--cloud); color: var(--sky-navy); font: 15px/1.45 var(--font); }
.top-bar { background: var(--sky-navy); color: #fff; padding: 16px 32px; display: flex; align-items: center; gap: 32px; }
.btn-primary { background: var(--runway-blue); color: #fff; border: 0; border-radius: var(--radius); padding: 14px 20px; font-weight: 600; max-width: 320px; width: 100%; }
.flight-card { background: #fff; border: 1px solid var(--hairline); border-radius: var(--radius); padding: 16px; }
.status-delayed { background: var(--signal-amber); color: var(--sky-navy); border-radius: 999px; padding: 2px 10px; font-weight: 600; }

@media (max-width: 720px) {
  .top-bar { padding: 12px 16px; }
  .top-bar nav { display: none; }
  .btn-primary { max-width: none; }
}
```
