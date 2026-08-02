# TuniBAC AI frontend

This Vite application renders the TuniBAC AI student experience. It provides authentication, exam and exercise browsing, regular correction chat, BAC practice mode, and concept-gap views.

## Development

```powershell
npm install
$env:VITE_API_BASE_URL = "http://localhost:8000/api/v1"
npm run dev
```

The development server defaults to `http://localhost:5173`. The backend API must allow that origin through `ALLOWED_ORIGINS`.

## Production check

```powershell
npm run build
```

Practice mode loads its BAC question packs from `src/data`. The first free-text/code answer is submitted for correction; follow-up messages use the typed chat client and retain the last ten browser-held messages. Regular exercise chat uses the same client with persisted correction IDs.
