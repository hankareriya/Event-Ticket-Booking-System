
import { useState } from "react";
import api, { getErrorMessage } from "../services/api";

export default function BookingModal({ event, onClose, onBooked }) {
  const [quantity, setQuantity] = useState(1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleBooking(e) {
    e.preventDefault();
    setError("");

    if (quantity < 1 || quantity > 10) {
      setError("You can book between 1 and 10 tickets.");
      return;
    }

    setLoading(true);

    try {
      const response = await api.post(
        `/events/${event.id}/book`,
        {
          tickets: Number(quantity),
        }
      );

      onBooked(response.data);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  if (!event) return null;

  return (
    <div className="modal-overlay">
      <div className="modal">
        <button className="close-button" onClick={onClose}>
          ×
        </button>

        <h2>Book Tickets</h2>
        <h3>{event.name}</h3>

        <p>Price per ticket: ₹{event.ticket_price}</p>

        <form onSubmit={handleBooking}>
          <label>Number of tickets</label>

          <input
            type="number"
            min="1"
            max={Math.min(10, event.available_seats)}
            value={quantity}
            onChange={(e) =>
              setQuantity(Number(e.target.value))
            }
            required
          />

          <h3>
            Total: ₹
            {Number(event.ticket_price) * Number(quantity)}
          </h3>

          {error && <p className="error-message">{error}</p>}

          <button type="submit" disabled={loading}>
            {loading ? "Processing..." : "Confirm Booking"}
          </button>
        </form>
      </div>
    </div>
  );
}
