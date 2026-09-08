# Roadmap

Planned work, roughly in priority order. Nothing here is committed to a date.

## Next

- **Recurring chores with custom cadences.** Today every chore is weekly. Fortnightly and
  monthly chores are the most requested change.
- **Mobile layout.** `app.css` has no media queries; the tables overflow badly under 600px.
- **Undo a completion.** Currently a mis-tap is only fixable by an admin editing the database.

## Later

- **Household SSO** via Google, so members stop forgetting passwords.
- **Points ledger export** to a spreadsheet, replacing the current webhook.
- **Multi-household membership.** The schema allows a member in two households but the UI
  switcher and the rotation code both assume one.

## Explicitly not planned

- A public API. Chorewheel is a five-page web app and adding an API would double the
  surface area for no user we have heard from.
- Native mobile apps.
