// static/js/auth.js — Validation côté client des formulaires login/register.
// Ne remplace pas la validation serveur (routes/auth_routes.py) : c'est un
// confort UX pour éviter un aller-retour serveur sur des erreurs évidentes.

document.addEventListener("DOMContentLoaded", () => {
  const registerForm = document.querySelector("#register-form");
  if (registerForm) {
    registerForm.addEventListener("submit", (event) => {
      const password = registerForm.querySelector("#password").value;
      const passwordConfirm = registerForm.querySelector("#password_confirm").value;
      const errorEl = registerForm.querySelector("#password-error");

      let message = "";
      if (password.length < 8) {
        message = "Le mot de passe doit contenir au moins 8 caractères.";
      } else if (password !== passwordConfirm) {
        message = "Les mots de passe ne correspondent pas.";
      }

      if (message) {
        event.preventDefault();
        if (errorEl) {
          errorEl.textContent = message;
          errorEl.style.display = "block";
        }
      }
    });
  }
});
