# Deploy the Frontend to Vercel

This guide deploys the SupportHub React/Vite frontend. The backend and database must be deployed separately; the frontend calls the backend API directly.

## Before you start

- Push the project to a Git provider supported by Vercel.
- Deploy the backend and database, and confirm the backend health endpoint responds at `https://YOUR-BACKEND-HOST/health`.
- Have the deployed backend API URL available. It should include the API prefix, for example `https://YOUR-BACKEND-HOST/api/v1`.

## Create the Vercel project

1. In Vercel, choose **Add New → Project** and import the SupportHub repository.
2. Set **Root Directory** to `Frontend`.
3. Use these build settings:

   | Setting | Value |
   |---|---|
   | Framework Preset | Vite |
   | Install Command | `npm ci` |
   | Build Command | `npm run build` |
   | Output Directory | `dist` |

   The build command runs the TypeScript project build and then creates the production site.

4. Add the environment variable below before deploying.

## Environment variables

The frontend currently reads only one environment variable:

| Variable | Required | Set in | Example value |
|---|---:|---|---|
| `VITE_API_URL` | Yes | Vercel project settings | `https://supporthub-api.onrender.com/api/v1` |

Use your actual deployed backend hostname instead of the example. Do not include quotes or a trailing slash. The frontend client normalizes the URL and adds `/api/v1` if it is missing, but using the full URL avoids ambiguity.

To add it in Vercel:

1. Open the Vercel project and go to **Settings → Environment Variables**.
2. Set **Key** to `VITE_API_URL`.
3. Set **Value** to your backend's public API URL, for example `https://supporthub-api.onrender.com/api/v1`.
4. Select **Production**. Also select **Preview** and **Development** if those deployments should call the same backend.
5. Save, then redeploy so the build includes the value.

For local development, the equivalent entry in the repository-root `.env` file is:

```dotenv
VITE_API_URL=https://supporthub-api.onrender.com/api/v1
```

The repository-root `.env` file is for local use and is not committed. Configure the value in Vercel's project settings for deployed builds; Vite reads it at build time.

`VITE_API_URL` is included in the browser bundle, so it must contain only the public API URL. Do not add backend secrets such as `DATABASE_URL`, `SECRET_KEY`, or `SUPABASE_SERVICE_ROLE_KEY` to Vercel frontend variables or to any `VITE_*` variable. Those belong only in the backend deployment environment.

## Configure backend CORS

The backend must allow requests from the deployed frontend origin. Set its `CORS_ORIGINS` environment variable in the backend hosting settings (not in Vercel's frontend variables) to a comma-separated list of exact origins, for example:

```text
https://your-project.vercel.app,https://support.example.com
```

Include the production Vercel domain and any custom domain used by the site. Add preview deployment origins too if previews need to call the backend; Vercel preview URLs can vary, and this backend configuration accepts explicit origins rather than wildcard subdomains. Redeploy or restart the backend after changing its environment variables.

## Deploy and verify

1. Deploy from Vercel, or push a commit to the connected Git branch.
2. Open the Vercel deployment URL and confirm the landing page loads.
3. Refresh a nested frontend route, such as `/kb` or `/login`. `Frontend/vercel.json` contains the rewrite that sends client-side routes to `index.html`.
4. Test a feature that calls the API, such as loading FAQs or signing in. Check the browser's Network and Console panels if the API request fails.

## Troubleshooting

- **API requests go to the Vercel domain:** Set `VITE_API_URL` to the deployed backend API URL and redeploy.
- **Browser reports a CORS error:** Add the exact frontend origin (scheme and hostname) to the backend's `CORS_ORIGINS` value, then restart the backend.
- **A refreshed nested route returns 404:** Confirm Vercel is using `Frontend` as the root directory and that `Frontend/vercel.json` is included in the deployment.
- **The deployment build fails:** Confirm the Vercel root directory is `Frontend` and that the configured build command is `npm run build`.
