# ShopMate 🛒

ShopMate is a personal shopping-list web app built with **Flask + MariaDB**.
Keep a recurring **weekly shopping list**, create **one-time lists** for trips
and parties, organize items into **categories**, see your **history** and
dashboard statistics, and get a **weekly email reminder** of the items you
still need to buy.

The whole interface is available in **three languages**:

- 🇬🇧 English (`en`)
- 🇦🇫 Dari / فارسی (`fa`) — full right-to-left (RTL) layout
- 🇫🇮 Finnish (`fi`)

Switch language any time with the EN / دری / FI switcher in the top bar
(it also works on the login and register pages). Your choice is saved to
your account. Common item names, category names and known list titles
(e.g. "Birthday Party", "Milk", "Dairy") are translated automatically;
your own custom names stay exactly as you typed them.

## Features

- Register / log in, change password, edit profile with photo upload
- Dashboard with weekly progress, top categories and recent activity
- Weekly list with purchased checkboxes, sorting and estimated prices
- One-time lists with items, quantities, prices and categories
- Categories with an emoji icon picker
- Shopping history timeline
- Email reminder settings (day + time, Europe/Helsinki) with a background
  scheduler; emails are sent in your chosen language
- Light / dark theme (follows your OS setting, toggle in the top bar)
- Responsive layout for phone and desktop

## Setup

Requirements: Python 3.10+ and a MariaDB server.

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create your .env from the example and fill in your own values
cp .env.example .env
#    - set FLASK_SECRET_KEY to a long random string
#    - set DB_* to your MariaDB database/user/password
#    - SMTP_* is optional; without it, reminder emails are simulated
#      (logged, not sent)

# 4. Create the database tables
mysql -u root -p < database/schema.sql
#    Existing database from an older schema? Also run:
#    mysql -u root -p < database/migration_language.sql

# 5. Run the app
python run.py
```

Then open <http://127.0.0.1:5000> and register your account.

Optional environment variables: `HOST` and `PORT` (defaults `127.0.0.1`
and `5000`), `FLASK_ENV=production` for production mode (secure session
cookie, no debug), and `SCHEDULER_ENABLED=false` to disable the email
reminder scheduler.

## Project structure

```
ShopMate/
├── run.py                  # entry point
├── requirements.txt
├── .env.example            # copy to .env (never commit .env)
├── config/
│   ├── settings.py         # configuration from environment variables
│   └── database.py         # MariaDB connection helpers
├── database/
│   ├── schema.sql          # full database schema
│   └── migration_language.sql
└── app/
    ├── __init__.py         # app factory, language switch, error pages
    ├── auth/  dashboard/  weekly/  one_time/  categories/
    ├── history/  notifications/  profile/  settings/
    ├── models/             # SQL data-access layer
    ├── scheduler/          # weekly email reminder job
    ├── services/           # email sending + reminder template
    ├── utils/translations.py   # en / fa / fi strings + item/category/title maps
    ├── templates/          # Jinja2 templates
    └── static/             # CSS + theme toggle JS
```

## Changelog — modernization update (December 2026)

### Bug fixes
- **Database schema was missing `users.language`**, which the code reads and
  writes — a fresh install from `schema.sql` would crash. Column added to
  `schema.sql`, plus `database/migration_language.sql` for existing databases.
- **Profile photo upload never worked**: the file input was outside the
  form. It is inside the form now; invalid images show a friendly error
  instead of a 500, transparent PNGs uploaded as `.jpg` are converted
  correctly, and the old photo file is deleted when replaced.
- **One-time list items had no quantity field** in the add form (always 1)
  and their estimated price was never shown. Both fixed.
- **Completed one-time lists** could still be edited/toggled/completed
  again; they are now read-only, and toggling a deleted item returns 404
  instead of writing a bogus history entry.
- **Email reminders were easy to miss**: the job only sent when the check
  landed exactly on the chosen minute (a 15:03 reminder never fired), used
  server-local time, and ignored `SCHEDULER_ENABLED`. It now checks a
  5-minute window in Europe/Helsinki time, never sends twice in one day,
  isolates per-user failures, and respects the on/off setting.
- **Reminder email HTML injection**: item/user names are now escaped;
  emails are built in the user's language with RTL for Dari; SMTP port 465
  (SSL) is supported; email-log failures no longer crash the job.
- **Security**: login `next` parameter could redirect to external sites
  (`//evil.com`); logout was a GET link (CSRF-able) and is now a POST form;
  `/health` leaked raw database errors; production mode now uses a secure
  session cookie and warns if `FLASK_SECRET_KEY` is unset; the session is
  rotated on login/logout.
- **Categories**: creating a category whose name was previously deleted
  crashed on the unique constraint (now revived), duplicates show a clear
  message instead of a raw database error, and the "+ New Category" button
  no longer shows "+ New List" in Dari/Finnish.
- Checkbox toggles now revert and show an error if the request fails
  (previously the UI silently disagreed with the server).
- Notification settings save uses an upsert; the time validator no longer
  accepts nonsense like `23:30 PM`; profile email + fields update in one
  query; future dates of birth are rejected; oversized uploads and
  404/500 pages show friendly translated pages; the top bar now shows the
  active page in the sidebar; quantities display as `2` instead of `2.00`
  and a price of `0.00` is shown; deprecated `datetime.utcnow()` replaced;
  debug mode is no longer forced off in development.

### Three complete languages
- Every user-facing string now goes through the translation system:
  page text, flash messages, form labels **and validation errors**,
  confirm dialogs, units (pcs/pack/box…), the login/register pages and
  reminder emails — 218 keys in each of English, Dari and Finnish.
- Language switcher (EN / دری / FI) in the top bar and on auth pages;
  the choice is kept in the session and saved to the account, and new
  accounts start in the language chosen on the register page.
- Dari renders fully right-to-left (`dir="rtl"`, logical CSS properties,
  Vazirmatn font, RTL switch/checkbox alignment).
- Fixed wrong translations, e.g. Finnish "Road Trip" (`Tietie` →
  `Automatka`), the delete-confirmation placeholder (must stay `DELETE`),
  and several unnatural Finnish/Dari phrases. Missing keys now fall back
  to English instead of showing the raw key.

### Modern 2026 design
- New stylesheet: refreshed color system with CSS variables, gradient
  accents, glassy sticky sidebar/top bar, softer shadows, larger radii,
  per-page pastel banners (light + dark variants), animated cards and
  buttons, visible keyboard focus rings, `prefers-reduced-motion` support.
- Dark mode follows the OS setting on first visit and is remembered.
- Fully responsive: the sidebar becomes a top bar on phones, grids and
  the add-item form stack instead of overflowing.
