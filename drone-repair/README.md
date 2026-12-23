# SkyMend: DJI drone repair website

A static site with no build step. Upload this folder to any web host.

- `config.js`: your WhatsApp number, address, hours and email. **Set the number before you go live.**
- `site.js`: repair types, drone models, support tips and the quote message.
- `scene.js`: the 3D drone (Three.js r160, included in `vendor/`).
- `style.css`: colours are at the top.

Preview locally with `python3 -m http.server`, then open http://localhost:8000.
