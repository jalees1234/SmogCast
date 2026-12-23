# Usman ke liye demo aur submission guide

## GPU run pass ho gaya

Overview.html Chrome mein kholo. GPU table mein M-16 ki serial aur CUDA rows dikhao. 35.868 / 4.024 = 8.91×. S-16 mein serial tez hai. Dono timings ek hi T4 machine ki hain. GPU dobara chalana sirf live demo ya code change ke liye zaroori hoga. Neeche step 6 optional hai.

## Pehle approval

Ma’am se poochhein “Hum ne Phase 1 mein Lahore Kaggle/Open-Meteo data use kiya tha. Kya Phase 2 mein yahi approved hai? Official serial reference kis file se compare karna hai? Kya disclosed AI-generated implementation aur hamari three-member team allowed hai?” Written sheet synthetic data, 4–5 members aur AI explanation/debugging ka zikr karti hai. Official test fail ho to Phase 2 submit karne se pehle baseline fix karna hoga.

## Windows par run

1. ZIP extract karein. SmogCast ke andar Phase2 kholein. Agar WSL installed nahi to Administrator PowerShell mein wsl --install -d Ubuntu chala kar zarurat par restart karein. Ubuntu user bana lein.
2. Phase2 folder mein File Explorer ki address bar mein wsl likh kar Enter karein. Ubuntu mein pwd aur ls se check karein ke run.sh aur src yahin hain. Agar Ubuntu default distro nahi to wsl -d Ubuntu use karein.
3. Pehli dafa ye commands chalayein.

       sudo apt update
       sudo apt install -y g++ python3 openmpi-bin libopenmpi-dev
       bash run.sh demo
       explorer.exe results

4. Naye demo-... folder ki demo.html open karein. Agar explorer command na chale to manually results kholein. Pehle se bana hua sample evidence/demo.html hai. Live run alag folder banata hai.
5. Class se pehle bash run.sh full chalayein. Naye full-... folder se checks.txt, matrix.csv aur demo.html sambhal lein. Invalid input ke errors jaan boojh kar test kiye gaye hain. Aakhir mein PASS all requested checks for full dekhna hai.
6. Lab mein NVIDIA GPU par isi Phase2 folder mein nvidia-smi aur nvcc --version check karein. Phir bash run.sh gpu-full chalayein. Agar campus policy allow karti hai to included GPU notebook ko Google Colab mein GPU runtime par chala sakte hain. Output aur GPU model save karein. Driver error ya missing GPU ko PASS na kahein.

## Ma’am ko 3 minute mein dikhayein

- Pehle Verification.pdf ka implementation table kholein. Batayein ke S mein 120 × 120, M mein 480 × 480 cells hain. Har scenario 48 hours ka hai.
- bash run.sh demo live chalayein. Rank 0 [0,4) ka matlab pehle chaar scenarios. Baqi ranks agle chaar chaar chalate hain. IDs files mein 1 se shuru hoti hain. Terminal mein Phase 1 archived hashes, OpenMP, MPI aur independent reference PASS dikhayein.
- demo.html mein hour 5 par 150 aur 250 change karein. Zone mean ek scenario ka hai. Map sab 16 ka hai. 1/16 ka matlab 6.25% historical scenarios hain. Zero map aana mumkin hai. Ye real school closure prediction nahi hai.
- matrix.csv mein S-5, MPI 4 dikhayein. 5 ko 4 par equally divide nahi kar sakte. S-1 MPI 4 mein teen ranks idle hain magar sab collectives mein aati hain. M-16 row aur archer.txt bhi dikhayein.
- evidence/gpu/checks.txt ki last line, evidence/gpu/matrix.csv aur src/gpu.cuh dikhayein. python3 tests/audit.py se saved results check karein.

## Viva

- Do grids kyun? Har naya cell purane time step ke neighbors se banta hai. In-place update se order result ko badal sakta hai.
- OpenMP race kaise roki? Har thread apni rows likhta hai. Implicit barrier ke baad private pointers swap hote hain. Har row ka alag district array fixed order mein merge hota hai.
- MPI halo kyun nahi? Har rank ke paas complete grid hai aur scenarios independent hain. Reduce map ke counts jorta hai. Gatherv unequal-length output ko order mein root tak lata hai.
- CUDA mein block kya karta hai? 16 × 16 threads cells update karte hain. District sums ke liye 128 threads shared memory mein partial results jortay hain.
- 150 exactly aaye to? Sirf 150 se zyada count hoga. Agar rounding se count badle to test fail hoga.
- Speedup? Phase 2 ka focus correctness hai. Proper scaling aur final platform decision Phase 3 mein hain.

## GitHub aur hand-in

Existing repo ki latest clone mein Phase2 folder copy karein. Root README mein Phase2/README.md ka link aur AI disclosure add karein. Root data aur old records ko overwrite na karein. Har member apna review, tests ya actual changes khud commit kare. git status aur git diff --staged se files check karein. records/Weekly-log.csv mein asal date, kaam aur commit ID likhein. Apne results ko Phase2/evidence/team/ mein copy karein kyun ke results/ ignored hai. GPU run ka asal record weekly log mein likhein. Approved branch push karein aur GitHub par file list check karein.

Ma’am ko updated repo link, commit ID, report, test evidence, inputs, scripts aur contribution log dein. Agar LMS ZIP maangta hai to latest reviewed repo ka ZIP bana kar dein. Sheet exact LMS format ya video specify nahi karti. Screenshot backup useful hai. Live demo ka order upar hai.
