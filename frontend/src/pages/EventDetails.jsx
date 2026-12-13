
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import BookingModal from "../components/BookingModal";
import api, { getErrorMessage } from "../services/api";

export default function EventDetails() {
  const { id } = useParams();

  const [event, setEvent] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [bookingOpen, setBookingOpen] = useState(false);

  useEffect(() => {
    api.get("/events")
      .then((response) => {
        const list = Array.isArray(response.data)
          ? response.data
          : response.data.items || response.data.events || [];

        const found = list.find(
          (item) => String(item.id) === String(id)
        );

        if (!found) {
          setError("Event not found.");
        } else {
          setEvent(found);
        }
      })
      .catch((err) => setError(getErrorMessage(err)))
      .finally(() => setLoading(false));
  }, [id]);

  async function joinWaitlist() {
    setError("");
    setMessage("");

    try {
      await api.post(`/events/${id}/waitlist`, {
        tickets_requested: 1,
      });

      setMessage("Successfully joined the waitlist.");
    } catch (err) {
      setError(getErrorMessage(err));
    }
  }

  if (loading) return <main className="container">Loading event...</main>;

  if (!event) {
    return (
      <main className="container">
        <p className="error-message">{error}</p>
        <Link to="/events">Back to events</Link>
      </main>
    );
  }

  const soldOut = event.available_seats <= 0;

  return (
    <main className="container">
      <Link to="/events">← Back to Events</Link>

      <section className="event-details">
        <h1>{event.name}</h1>

        <p>{event.description}</p>

        <p><strong>Category:</strong> {event.category}</p>
        <p><strong>Venue:</strong> {event.venue}</p>

        <p>
          <strong>Date:</strong>{" "}
          {new Date(event.date_time).toLocaleString()}
        </p>

        <p><strong>Price:</strong> ₹{event.ticket_price}</p>

        <p>
          <strong>Available seats:</strong>{" "}
          {event.available_seats}
        </p>

        {error && <p className="error-message">{error}</p>}
        {message && <p className="success-message">{message}</p>}

        {!soldOut ? (
          <button onClick={() => setBookingOpen(true)}>
            Book Now
          </button>
        ) : (
          <button onClick={joinWaitlist}>
            Join Waitlist
          </button>
        )}
      </section>

      {bookingOpen && (
        <BookingModal
          event={event}
          onClose={() => setBookingOpen(false)}
          onBooked={(booking) => {
            setBookingOpen(false);
            setMessage(
              `Booking confirmed! Your booking reference is ${booking.id}.`
            );

            setEvent({
              ...event,
              available_seats:
                event.available_seats - booking.tickets,
            });
          }}
        />
      )}
    </main>
  );
}
