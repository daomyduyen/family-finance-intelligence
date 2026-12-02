# FFI Mobile starter (Expo)

This is a minimal Android/iOS client scaffold that consumes the same FastAPI backend. It is not included in the first web MVP run.

1. Install Node.js LTS.
2. `cd mobile && npm install`
3. Replace `YOUR_API_HOST` in `App.tsx` with the API host reachable from your phone/emulator. For Android emulator, host access is commonly `10.0.2.2`; for a physical device, use the development computer's LAN IP. For production use an HTTPS domain.
4. `npm start`, then use Expo Go or an emulator.

Do not expose the unauthenticated demo API to the public internet.
