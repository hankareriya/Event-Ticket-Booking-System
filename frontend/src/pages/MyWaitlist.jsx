
import { useEffect, useState } from "react";
import api, { getErrorMessage } from "../services/api";

export default function MyWaitlist() {
  const [entries, setEntries] = useState([]);
  const [events, setEvents] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadWaitlist() {
    setLoading(true);
    setError("");

    try {
      const [waitlistResponse, eventResponse] = await Promise.all([
        api.get("/waitlist/me"),
        api.get("/events"),
      ]);

      setEntries(waitlistResponse.data);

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

  async function leaveWaitlist(id) {
    if (!window.confirm("Leave this waitlist?")) return;

    try {
      await api.delete(`/waitlist/${id}`);
      await loadWaitlist();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  }

  useEffect(() => {
    loadWaitlist();
  }, []);

  if (loading) return <main className="container">Loading waitlist...</main>;

  return (
    <main className="container">
      <h1>My Waitlist</h1>

      {error && <p className="error-message">{error}</p>}

      {entries.length === 0 ? (
        <div className="empty-state">
          <h3>No waitlist entries</h3>
          <p>You haven't joined any event waitlists.</p>
        </div>
      ) : (
        <div className="booking-list">
          {entries.map((entry) => (
            <div className="booking-card" key={entry.id}>
              <h3>
                {events[entry.event_id]?.name ||
                  `Event #${entry.event_id}`}
              </h3>

              <p>
                <strong>Tickets requested:</strong>{" "}
                {entry.tickets_requested}
              </p>

              <p>
                <strong>Queue position:</strong> {entry.position}
              </p>

              <p>
                <strong>Status:</strong> {entry.status}
              </p>

              <p>
                <strong>Joined:</strong>{" "}
                {new Date(entry.created_at).toLocaleString()}
              </p>

              {entry.status === "waiting" && (
                <button
                  className="danger-button"
                  onClick={() => leaveWaitlist(entry.id)}
                >
                  Leave Waitlist
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </main>
  );
}
