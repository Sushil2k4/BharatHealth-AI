# BharatHealth AI release handover

Start with [Phase 12](PHASE12.md). Production is a manually staged Vercel Hobby static release from dce04b9. Confirm the current main and public deployment separately. The [deployment guide](DEPLOYMENT.md) describes the clean staging boundary. Never connect the checkout or local FastAPI server to the public project.

Run npm run build --prefix frontend for the private application and npm run build:public --prefix frontend for the demonstration. Use scripts/verify_static.py on the exact release build and scripts/public_browser.py --production for anonymous Edge checks. Keep local records and credentials private. Use separate synthetic rate windows. Review [open work](NEXT_STEPS.md) before expanding scope.
