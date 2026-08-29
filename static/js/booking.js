// static/js/booking.js — Interroge /api/slots pour remplir dynamiquement
// les créneaux disponibles d'une date choisie, et affiche les places /
// tables restantes en direct.

document.addEventListener("DOMContentLoaded", () => {
  const dateInput = document.querySelector("#date");
  const slotSelect = document.querySelector("#time_slot");
  const statusEl = document.querySelector("#slot-status");

  if (!dateInput || !slotSelect) return;

  // Empêche de choisir une date passée
  const today = new Date().toISOString().split("T")[0];
  dateInput.setAttribute("min", today);

  async function loadSlots() {
    const date = dateInput.value;
    slotSelect.innerHTML = "";

    if (!date) {
      slotSelect.innerHTML = '<option value="">Choisissez d\'abord une date</option>';
      return;
    }

    setStatus("Chargement des créneaux...", "loading");

    try {
      const response = await fetch(`/api/slots?date=${encodeURIComponent(date)}`);
      const data = await response.json();

      if (!response.ok) {
        setStatus(data.error || "Une erreur est survenue.", "full");
        return;
      }

      if (!data.slots.length) {
        slotSelect.innerHTML = '<option value="">Fermé ce jour-là</option>';
        setStatus("Le restaurant est fermé à cette date. Choisissez un autre jour.", "full");
        return;
      }

      slotSelect.innerHTML = '<option value="">Choisissez un créneau</option>';
      data.slots.forEach((slot) => {
        const option = document.createElement("option");
        option.value = slot.time_slot;
        option.textContent = slot.full
          ? `${slot.time_slot} — complet`
          : `${slot.time_slot} (${slot.seats_remaining} places restantes)`;
        option.disabled = slot.full;
        slotSelect.appendChild(option);
      });

      setStatus("Sélectionnez un créneau disponible ci-dessus.", "ok");
    } catch (err) {
      setStatus("Impossible de vérifier les disponibilités pour le moment.", "full");
    }
  }

  function setStatus(message, kind) {
    if (!statusEl) return;
    statusEl.textContent = message;
    statusEl.className = `slot-status slot-status--${kind}`;
  }

  dateInput.addEventListener("change", loadSlots);

  // Si une date est déjà pré-remplie (retour arrière navigateur), on charge direct
  if (dateInput.value) {
    loadSlots();
  }
});
