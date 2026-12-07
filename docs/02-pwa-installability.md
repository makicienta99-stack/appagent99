# 2. Making CleanConnect Installable on iPhone and Android

Primary source: [MDN — Making PWAs installable](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable) (last modified October 2026), plus MDN's [Web app manifest](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Manifest) and [Service Worker API](https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API) references.

## 2.1 Installability requirements

**Every platform**
- Served over **HTTPS** (Netlify does this automatically). `localhost`/`127.0.0.1` work for development; `file://` does not.
- A **web app manifest** linked from **every page**: `<link rel="manifest" href="/manifest.webmanifest">`.

**Chromium browsers (Chrome, Samsung Internet, Edge) require these manifest members:**
- `name` or `short_name`
- `icons` including a **192 px** and a **512 px** icon
- `start_url`
- `display` and/or `display_override`
- `prefer_related_applications` must be `false` or absent

**A service worker is not required for installability** (per MDN), but CleanConnect will ship one for offline fallback, faster repeat loads and web push.

## 2.2 How installation works on each platform

| Platform | How users install | Notes |
|---|---|---|
| **Android — Chrome (with Google Mobile Services), Samsung Internet** | Browser shows an install prompt/menu item; the app can show its own **Install** button via `beforeinstallprompt` | Installed as a **WebAPK**: real launcher icon, app switcher entry and system settings entry. `description` and `screenshots` from the manifest appear in the install dialog (Android only) |
| **Android — Firefox, Edge, Opera, Chrome without GMS** | "Add to Home screen" | Creates a browser-badged shortcut that opens in the browser, not a WebAPK |
| **iPhone/iPad — iOS 16.4 and later** | **Share → Add to Home Screen** in Safari, Chrome, Edge, Firefox or Orion | No automatic prompt and **no `beforeinstallprompt`** — we must show our own instructions |
| **iPhone/iPad — iOS 16.3 and earlier** | Safari only | |
| **Desktop** | Chromium: install icon in the address bar. Safari 17+ on macOS: File → Add to Dock. Firefox: not supported | Useful for property managers working on laptops |

## 2.3 CleanConnect manifest (starting point)

```json
{
  "name": "CleanConnect — South Florida Cleaning",
  "short_name": "CleanConnect",
  "description": "Book vetted cleaners for homes, Airbnbs and rentals in Miami, Fort Lauderdale and Palm Beach.",
  "id": "/",
  "start_url": "/?source=pwa",
  "scope": "/",
  "display": "standalone",
  "orientation": "portrait",
  "background_color": "#ffffff",
  "theme_color": "#0E7C86",
  "lang": "en-US",
  "dir": "ltr",
  "categories": ["lifestyle", "business"],
  "icons": [
    { "src": "/icons/icon-192.png", "sizes": "192x192", "type": "image/png" },
    { "src": "/icons/icon-512.png", "sizes": "512x512", "type": "image/png" },
    { "src": "/icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable" }
  ],
  "screenshots": [
    { "src": "/screenshots/book-narrow.png", "sizes": "1080x1920", "type": "image/png", "form_factor": "narrow", "label": "Book a cleaning in under a minute" },
    { "src": "/screenshots/dashboard-wide.png", "sizes": "1920x1080", "type": "image/png", "form_factor": "wide", "label": "Manage turnovers for all your properties" }
  ],
  "shortcuts": [
    { "name": "Book a cleaning", "url": "/book?source=shortcut" },
    { "name": "My bookings", "url": "/bookings?source=shortcut" }
  ]
}
```

**Add to `<head>` on every page** (iOS still reads some of these):

```html
<link rel="manifest" href="/manifest.webmanifest">
<meta name="theme-color" content="#0E7C86">
<link rel="apple-touch-icon" href="/icons/apple-touch-icon-180.png">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
```

Netlify headers: serve the manifest with `Content-Type: application/manifest+json` and the service worker with `Cache-Control: no-cache` so updates are picked up (see `03-architecture.md` for `netlify.toml`).

## 2.4 Install UX

- **Android/desktop:** listen for `beforeinstallprompt`, call `preventDefault()`, show our own "Install CleanConnect" button at a meaningful moment (after a first booking, not on first visit), and call `prompt()` when the user taps it. Track `appinstalled`.
- **iOS:** detect iOS Safari (and iOS Chrome/Edge/Firefox on 16.4+) that is **not** already standalone (`window.matchMedia('(display-mode: standalone)').matches` or `navigator.standalone`), then show a dismissible sheet: "Tap **Share** → **Add to Home Screen**" with an illustration, in English and Spanish. Remember dismissal for 30 days.
- Never block the site behind installation: progressive enhancement means it works fully in the browser.

## 2.5 Service worker plan

- Register at the root (`/sw.js`) so its scope covers the whole app.
- **Pre-cache** the app shell (HTML shell, CSS, JS, icons, offline page).
- **Runtime caching:** stale-while-revalidate for static assets and images; network-first for HTML.
- **Never cache** `/api/*` (Netlify Functions), Supabase Auth or REST/Realtime responses, Stripe pages, or anything with personal data.
- **Offline fallback page:** "You're offline — your upcoming bookings" using the last data the app saved in IndexedDB (non-sensitive summary only).
- **Updates:** version the cache name per deploy; when a new worker is waiting, show "Update available — Refresh" and then `skipWaiting()`. This matters because approved agent changes redeploy the site (see `04-agent-console.md`).
- A tool like Workbox can generate this, but hand-written is fine for a small app.

## 2.6 Push notifications

- **Android:** standard Web Push works from the browser or the installed app.
- **iOS:** Web Push works only for **Home Screen web apps on iOS 16.4+**, not in a Safari tab; permission must be requested from a **user gesture** (for example a "Turn on booking alerts" button). ([Apple developer docs](https://developer.apple.com/documentation/usernotifications/sending-web-push-notifications-in-web-apps-and-browsers), [WebKit blog](https://webkit.org/?p=13878))
- iOS web notifications are plainer than Android (reported: no images or action buttons) ([MagicBell guide](https://www.magicbell.com/blog/pwa-ios-limitations-safari-support-complete-guide)).
- **EU caveat:** Apple removed, then reportedly restored, Home Screen web apps in the EU in iOS 17.4 (2024); sources conflict. CleanConnect's market is South Florida, so this is low risk, but verify before relying on it for EU visitors.
- Always also send **SMS or email** for critical events (cleaner assigned, cleaner running late, job finished with photos). Push is a bonus channel, not the only one.

## 2.7 When to use a native wrapper (Capacitor) instead

Start as a PWA. Wrap the same web code with [Capacitor](https://capacitorjs.com/) (or PWABuilder for Play Store packaging) when one of these becomes a real need:

| Need | PWA today | Native wrapper |
|---|---|---|
| **App Store / Play Store presence** for discovery and trust | Play Store possible through a Trusted Web Activity ([PWABuilder](https://docs.pwabuilder.com/), [Chrome OS docs](https://chromeos.dev/en/publish/pwa-in-play)); Apple App Store needs a native shell | Yes |
| **Cleaner check-in/out with background location or geofencing** | Only while the page is open | Yes |
| **Reliable, rich push on iPhone** (images, actions, works without home-screen install) | Limited | Yes |
| **Smart locks / Bluetooth / NFC** for key-less entry | Web Bluetooth/NFC not on iOS | Yes, via plugins |
| **Background tasks** (upload checkout photos when connection returns) | Background Sync not on iOS | Yes |
| **Deep OS integration** (widgets, Siri shortcuts, contacts) | No | Yes |

**Recommendation:** customer app stays a PWA. The **cleaner app** is the likely first Capacitor candidate (Year 1–2) because of check-in location, photo uploads in poor signal and job alerts. Keep the web code framework-agnostic and avoid browser-only shortcuts so wrapping is cheap. Physical cleaning services bought in-app are generally outside Apple's in-app-purchase requirement; confirm against the current App Store Review Guidelines before submitting.

## 2.8 Installability checklist (for QA)

- [ ] HTTPS everywhere; no mixed content.
- [ ] Manifest linked on every page; valid JSON; correct MIME type.
- [ ] `name`, `short_name`, `start_url`, `scope`, `display: standalone`, `id`.
- [ ] 192 px, 512 px and maskable icons; 180 px `apple-touch-icon`.
- [ ] `screenshots` (narrow and wide) and `description` for the Android install dialog.
- [ ] Service worker registered, offline page works, `/api/*` not cached.
- [ ] Chrome DevTools → Application → Manifest shows no installability errors.
- [ ] Tested install on: a real iPhone (Safari and Chrome), a real Android (Chrome, Samsung Internet), desktop Chrome.
- [ ] App opens standalone at `start_url`, deep links stay inside `scope`.
- [ ] Update prompt appears after a new deploy.
