# Production deployment

TuniBAC uses a split deployment: the Vite/React frontend is a static site on Vercel, and the FastAPI API runs as a Python web service on Render. The API continues to use the existing Supabase, Groq, and Pinecone integrations.

```text
Browser → Vercel (frontend) → Render (FastAPI) → Supabase / Groq / Pinecone
```

## Render API

The root [`render.yaml`](render.yaml) defines a new `tunibac-ai-backend` service. It uses the `backend` directory, Python 3.12, Frankfurt, the Free plan, one Uvicorn worker, and the current `master` branch. It deploys automatically when backend files change on `master`. The Render health check uses `GET /`, which is the health endpoint already provided by the API.

1. Push the deployment configuration to the GitHub repository.
2. Create a new Render Blueprint from `https://github.com/yassinecherbib/AI_Bac_Tutoring` and apply the `tunibac-ai-backend` service. Do not select or edit the separate `unconscious-mapper-backend` service.
3. In the new service's Environment settings, provide fresh production values for `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`, `GROQ_API_KEY`, and `PINECONE_API_KEY`. Render generates `JWT_SECRET` from the Blueprint.
4. After creating the Vercel project, set `ALLOWED_ORIGINS` to the exact production Vercel origin, for example `https://tunibac-ai-frontend.vercel.app`. Add local development origins only if needed.
5. Confirm the service is live and `GET https://<render-service>.onrender.com/` returns the API's status JSON.

The service name may be unavailable in Render, in which case Render will require a unique name and URL. Use the URL Render actually assigns in the Vercel configuration below.

## Vercel frontend

The Vercel project must be a **new project** connected to this GitHub repository; do not select an existing project. Set its Root Directory to `frontend`. [`frontend/vercel.json`](frontend/vercel.json) configures `npm ci`, `npm run build`, the `dist` output directory, and the SPA fallback needed when a React Router route is opened directly or refreshed.

Add this production environment variable in Vercel before building:

```env
VITE_API_BASE_URL=https://<render-service>.onrender.com/api/v1
```

Replace the host with the Render URL assigned to the new TuniBAC service. This is a public API URL; backend credentials must never be added to Vercel. Deploy the `master` branch to Production.

## Order and final checks

1. Create the Render service and enter its fresh production credentials.
2. Create the Vercel project, set `VITE_API_BASE_URL`, and deploy `master`.
3. Copy the assigned Vercel production origin into the Render `ALLOWED_ORIGINS` value and redeploy the API.
4. Verify the Render health endpoint, open `/auth/login` directly on Vercel, refresh a nested route, and confirm browser API requests reach the Render service without CORS errors.

## Credentials

The repository currently tracks `backend/.env` and `frontend/.env`. Do not copy their values into either hosting provider. Rotate any credentials from the tracked backend environment file before production use, then add the replacement values directly to the new Render service's Environment settings. `.env` files are not part of the deployment configuration.
