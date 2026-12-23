# SkyMend: DJI drone repair website

A static site with no build step. Upload this folder to any web host.

- `config.js`: your WhatsApp number, address, hours and email. **Set the number before you go live.**
- `site.js`: repair types, drone models, support tips and the quote message.
- `scene.js`: the 3D drone (a trimmed Three.js r160 build is in `vendor/`). It loads after the page.
- `policies.js`: privacy, repair terms, warranty, refunds and shipping. **Check these match how you work.**
- `style.css`: colours are at the top.

Preview locally with `python3 -m http.server`, then open http://localhost:8000.
