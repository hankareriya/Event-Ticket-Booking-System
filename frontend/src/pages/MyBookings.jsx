
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api, { getErrorMessage } from "../services/api";

export default function MyBookings() {
  const [bookings, setBookings] = useState([]);
  const [events, setEvents] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadBookings() {
    setLoading(true);
    setError("");

    try {
      const [bookingResponse, eventResponse] = await Promise.all([
        api.get("/bookings/me"),
        api.get("/events"),
      ]);

      setBookings(bookingResponse.data);

      const eventList = Array.isArray(eventResponse.data)
        ? eventResponse.data
        : eventResponse.data.items || eventResponse.data.events || [];

      const eventMap = {};

      eventList.forEach((event) => {
        eventMap[event.id] = event;
      });

      setEvents(eventMap);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  async function cancelBooking(bookingId) {
    const confirmed = window.confirm(
      "Are you sure you want to cancel this booking?"
    );

    if (!confirmed) return;

    try {
      await api.post(`/bookings/${bookingId}/cancel`);
      await loadBookings();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  }

  useEffect(() => {
    loadBookings();
  }, []);

  if (loading) return <main className="container">Loading bookings...</main>;

  return (
    <main className="container">
      <h1>My Bookings</h1>

      {error && <p className="error-message">{error}</p>}

      {bookings.length === 0 ? (
        <div className="empty-state">
          <h3>No bookings found</h3>
          <p>You haven't booked any events yet.</p>
          <Link to="/events">Explore Events</Link>
        </div>
      ) : (
        <div className="booking-list">
          {bookings.map((booking) => {
            const event = events[booking.event_id];

            return (
              <div className="booking-card" key={booking.id}>
                <h3>
                  {event?.name || `Event #${booking.event_id}`}
                </h3>

                <p>
                  <strong>Booking ID:</strong> {booking.id}
                </p>

                <p>
                  <strong>Tickets:</strong> {booking.tickets}
                </p>

                <p>
                  <strong>Total amount:</strong> ₹{booking.total_price}
                </p>

                <p>
                  <strong>Booking date:</strong>{" "}
                  {new Date(booking.booked_at).toLocaleString()}
                </p>

                <p>
                  <strong>Status:</strong>{" "}
                  <span className={`status ${booking.status}`}>
                    {booking.status}
                  </span>
                </p>

                <Link to="/my-tickets">
                  View My Tickets
                </Link>

                {booking.status === "confirmed" && (
                  <button
                    className="danger-button"
                    onClick={() => cancelBooking(booking.id)}
                  >
                    Cancel Booking
                  </button>
                )}
              </div>
            );
          })}
        </div>
      )}
    </main>
  );
}
