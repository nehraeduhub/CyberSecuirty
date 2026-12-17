# Cyber Rakshak – डिजिटल सुरक्षा की जंग: Hostinger par app ki tarah launch

Game ek **installable web app (PWA)** hai. Hostinger par upload karte hi log ise browser mein khel sakte hain,
"Install app" / "Add to Home screen" se phone par app ki tarah rakh sakte hain, aur ek baar khulne ke baad yeh offline bhi chalta hai.
Iske liye koi server code, database ya monthly app fee nahi chahiye: sirf static files.

## 1. Upload file taiyaar karein

Taiyaar zip: `dist/cyber-jaal-hostinger.zip`. Isme sirf woh files hain jo players ko chahiye (koi tools ya source nahi).

Khud banana ho to (full build ke baad):

```bash
bash tools/app/package.sh      # → dist/cyber-jaal-hostinger.zip
```

## 2. Domain ya subdomain chunein

Do aasaan raaste:

| Kahan | Address | Kab chunein |
|---|---|---|
| Subdomain (sujhaav) | `game.techguardians.in` | Game ka apna saaf address, aage Play Store app ke liye bhi best |
| Folder | `techguardians.in/cyberjaal` | Agar subdomain nahi banana |

**Subdomain banane ke liye:** hPanel → **Websites** → aapki site → **Domains → Subdomains** → naam likhein (jaise `game`) → **Create**.
Hostinger is subdomain ka folder bana deta hai (jaise `public_html/game`).

## 3. Files upload karein

1. hPanel → **Files → File Manager**.
2. Subdomain ke folder mein jaayein (ya folder wale raaste ke liye `public_html` mein ek naya folder `cyberjaal` banayein).
3. Upar **Upload** → `cyber-jaal-hostinger.zip` chunein.
4. Zip par right-click → **Extract**. Ek folder `cyber-jaal` banega.
5. `cyber-jaal` folder ke **andar** ki saari files (index.html, js, assets, audio, sw.js, manifest.webmanifest, .htaccess, .well-known) ek level upar le jaayein, taaki `index.html` seedha subdomain ke folder mein ho.
   (File Manager mein sab select karein → **Move** → upar wala folder.)
6. Zip file aur khali `cyber-jaal` folder delete kar dein.

> `.htaccess` ek "hidden" file hai. Agar dikhe nahi, File Manager ki settings mein **Show hidden files** chalu karein. Yeh file zaroori hai: HTTPS, sahi file types aur updates isi se theek chalte hain.

## 4. SSL (HTTPS) chalu karein

hPanel → **Security → SSL** → apne domain/subdomain par **Install** (Hostinger ka free SSL).
HTTPS ke bina app install nahi hoga aur offline nahi chalega. `.htaccess` sabko apne aap HTTPS par bhej deta hai.

## 5. Check karein

Phone par `https://game.techguardians.in` kholein:

- [ ] Start screen par Tech Guardians logo, "Cyber Rakshak – डिजिटल सुरक्षा की जंग", "रचनाकार: RJ Nehra" dikhe.
- [ ] Level board par 10 stage tabs hon; STAGE 01 (Digital Trap) ke 10 level khelne layak hon (har level 10–12 minute ka). Pehla level khula, baaki ek-ek karke khulenge; level 11–101 "agle update" mein.
- [ ] Chrome menu (⋮) mein **Install app** / **Add to Home screen** aaye; install ke baad icon par TG shield ho.
- [ ] Ek case shuru karke internet band karein: game chalta rahe.

## 6. Naya version daalna (update)

Naye case ya badlaav ke baad: full build → `node tools/app/build-sw.js` → `bash tools/app/package.sh` →
File Manager mein purani files ke upar nayi files upload/extract (overwrite).
Players ko agli baar game kholne par naya version apne aap mil jaata hai (`sw.js` cache nahi hota, `.htaccess` isse ensure karta hai).

## 7. Aage: Play Store app (optional)

Hostinger wala address hi Play Store app ban sakta hai (Trusted Web Activity). Poori jaankari `APP.md` mein hai. Short mein:

1. `npm i -g @bubblewrap/cli`
2. `bubblewrap init --manifest https://game.techguardians.in/manifest.webmanifest`
   (package name sujhaav: `in.techguardians.cyberjaal`)
3. `bubblewrap build` → `.aab` file Play Console mein upload.
4. Bubblewrap jo **SHA-256 fingerprint** deta hai, use `.well-known/assetlinks.template.json` mein daalein,
   file ka naam `assetlinks.json` karein, aur upload karein. Address hona chahiye:
   `https://game.techguardians.in/.well-known/assetlinks.json`
5. Play Console developer account: ek baar US $25.

## Dhyan rakhein

- **Voice licence:** Hindi Piper voices CC BY-NC-SA aur English female voice CC BY-NC hain: **sirf non-commercial**.
  Free game (bina ads, bina payment) theek hai. Paise kamane se pehle voice apni awaaz mein record karein (`APP.md` dekhein).
- **Sarkari app nahi:** game 1930, cybercrime.gov.in aur Sanchar Saathi batata hai, par listing mein yeh na lagne dein ki yeh sarkar ya police ka app hai.
- Game koi data bahar nahi bhejta; progress player ke phone mein hi rehti hai. Isliye privacy policy simple hai: "koi personal data collect nahi hota".
