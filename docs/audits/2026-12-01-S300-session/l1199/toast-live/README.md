# Sticky error toast, live check (S300, AA-1199)

CIS admin live 7a3efa24, /admin/reference-prices, 01/12 ~17:15 +07. The browser answers every non-GET admin call with 500 (`page.route`), so nothing reaches the API. Accept on the first suggested row → kit error toast. Result: present at 2 s and at 12 s, one close button, gone after it is pressed (`toast.cjs` output: alerts_at_2s 1, alerts_at_12s 1, close_button 1, alerts_after_close 0). Screenshot at 12 s: `toast-error-after-12s-1440.webp`.
