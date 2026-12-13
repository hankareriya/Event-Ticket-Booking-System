
import { useEffect, useRef, useState } from "react";
import { Html5Qrcode } from "html5-qrcode";
import api, { getErrorMessage } from "../services/api";

const initialForm = {
  event_code: "",
  name: "",
  venue: "",
  category: "",
  description: "",
  date_time: "",
  ticket_price: "",
  total_seats: "",
};

export default function AdminDashboard() {
  const [events, setEvents] = useState([]);
  const [form, setForm] = useState(initialForm);
  const [editingId, setEditingId] = useState(null);

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const [qrToken, setQrToken] = useState("");
  const [validation, setValidation] = useState(null);

  const scanner = useRef(null);

  async function loadEvents() {
    try {
      const response = await api.get("/events");

      setEvents(
        Array.isArray(response.data)
          ? response.data
          : response.data.items || response.data.events || []
      );
    } catch (err) {
      setError(getErrorMessage(err));
    }
  }

  useEffect(() => {
    loadEvents();

    return () => {
      if (scanner.current?.isScanning) {
        scanner.current.stop().catch(() => {});
      }
    };
  }, []);

  function handleChange(e) {
    setForm({
      ...form,
      [e.target.name]: e.target.value,
    });
  }

  function resetForm() {
    setForm(initialForm);
    setEditingId(null);
  }

  async function handleSubmit(e) {
    e.preventDefault();

    setLoading(true);
    setError("");
    setMessage("");

    try {
      const payload = {
        ...form,
        date_time: new Date(form.date_time).toISOString(),
        ticket_price: Number(form.ticket_price),
        total_seats: Number(form.total_seats),
      };

      if (editingId) {
        await api.put(`/events/${editingId}`, payload);
        setMessage("Event updated successfully.");
      } else {
        await api.post("/events", payload);
        setMessage("Event created successfully.");
      }

      resetForm();
      await loadEvents();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  function editEvent(event) {
    setEditingId(event.id);

    setForm({
      event_code: event.event_code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      description: event.description || "",
      date_time: new Date(event.date_time)
        .toISOString()
        .slice(0, 16),
      ticket_price: event.ticket_price,
      total_seats: event.total_seats,
    });

    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function deleteEvent(id) {
    if (!window.confirm("Are you sure you want to delete this event?")) {
      return;
    }

    setError("");
    setMessage("");

    try {
      await api.delete(`/events/${id}`);
      setMessage("Event deleted successfully.");
      await loadEvents();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  }

  async function addSeats(id) {
    const quantity = Number(
      window.prompt("Enter the number of additional seats:")
    );

    if (!Number.isInteger(quantity) || quantity <= 0) {
      return;
    }

    try {
      await api.post(`/events/${id}/add-seats`, {
        seats: quantity,
      });

      setMessage("Additional seats added successfully.");
      await loadEvents();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  }

  async function validateTicket(token) {
    if (!token.trim()) return;

    setError("");
    setMessage("");
    setValidation(null);

    try {
      const response = await api.post("/tickets/validate", {
        qr_token: token.trim(),
      });

      setValidation(response.data);
      setMessage(response.data.message);
      setQrToken("");
    } catch (err) {
      setError(getErrorMessage(err));
      setValidation({
        valid: false,
        message: getErrorMessage(err),
      });
    }
  }

  async function startScanner() {
    try {
      if (!scanner.current) {
        scanner.current = new Html5Qrcode("qr-reader");
      }

      if (scanner.current.isScanning) return;

      await scanner.current.start(
        { facingMode: "environment" },
        {
          fps: 10,
          qrbox: { width: 230, height: 230 },
        },
        async (decodedText) => {
          await stopScanner();
          await validateTicket(decodedText);
        },
        () => {}
      );
    } catch {
      setError(
        "Camera could not start. Allow camera access or enter the QR token manually."
      );
    }
  }

  async function stopScanner() {
    if (scanner.current?.isScanning) {
      await scanner.current.stop().catch(() => {});
    }
  }

  const totalSeats = events.reduce(
    (sum, event) => sum + Number(event.total_seats || 0),
    0
  );

  const availableSeats = events.reduce(
    (sum, event) => sum + Number(event.available_seats || 0),
    0
  );

  return (
    <main className="container">
      <h1>Admin Dashboard</h1>
      <p>Manage events and validate digital tickets.</p>

      {error && <p className="error-message">{error}</p>}
      {message && <p className="success-message">{message}</p>}

      <section className="admin-stats">
        <div className="stat-card">
          <h3>Upcoming events</h3>
          <strong>{events.length}</strong>
        </div>

        <div className="stat-card">
          <h3>Total seats</h3>
          <strong>{totalSeats}</strong>
        </div>

        <div className="stat-card">
          <h3>Available seats</h3>
          <strong>{availableSeats}</strong>
        </div>

        <div className="stat-card">
          <h3>Allocated seats</h3>
          <strong>{totalSeats - availableSeats}</strong>
        </div>
      </section>

      <section className="admin-section">
        <h2>{editingId ? "Update Event" : "Create Event"}</h2>

        <form className="admin-form" onSubmit={handleSubmit}>
          <label>Event code</label>
          <input
            name="event_code"
            value={form.event_code}
            onChange={handleChange}
            required
          />

          <label>Event name</label>
          <input
            name="name"
            value={form.name}
            onChange={handleChange}
            required
          />

          <label>Venue</label>
          <input
            name="venue"
            value={form.venue}
            onChange={handleChange}
            required
          />

          <label>Category</label>
          <input
            name="category"
            value={form.category}
            onChange={handleChange}
            required
          />

          <label>Description</label>
          <textarea
            name="description"
            value={form.description}
            onChange={handleChange}
          />

          <label>Date and time</label>
          <input
            type="datetime-local"
            name="date_time"
            value={form.date_time}
            onChange={handleChange}
            required
          />

          <label>Ticket price</label>
          <input
            type="number"
            min="0"
            step="0.01"
            name="ticket_price"
            value={form.ticket_price}
            onChange={handleChange}
            required
          />

          <label>Total seats</label>
          <input
            type="number"
            min="1"
            name="total_seats"
            value={form.total_seats}
            onChange={handleChange}
            required
          />

          <button type="submit" disabled={loading}>
            {loading
              ? "Saving..."
              : editingId
                ? "Update Event"
                : "Create Event"}
          </button>

          {editingId && (
            <button type="button" onClick={resetForm}>
              Cancel Edit
            </button>
          )}
        </form>
      </section>

      <section className="admin-section">
        <h2>Manage Events</h2>

        <button onClick={loadEvents}>Refresh Events</button>

        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Event</th>
                <th>Date</th>
                <th>Price</th>
                <th>Seats</th>
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>
              {events.map((event) => (
                <tr key={event.id}>
                  <td>
                    {event.name}
                    <small>{event.event_code}</small>
                  </td>

                  <td>
                    {new Date(event.date_time).toLocaleDateString()}
                  </td>

                  <td>₹{event.ticket_price}</td>

                  <td>
                    {event.available_seats} / {event.total_seats}
                  </td>

                  <td>
                    <button onClick={() => editEvent(event)}>
                      Edit
                    </button>

                    <button onClick={() => addSeats(event.id)}>
                      Add Seats
                    </button>

                    <button
                      className="danger-button"
                      onClick={() => deleteEvent(event.id)}
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="admin-section">
        <h2>Ticket Check-in</h2>

        <p>Scan the QR code or enter the QR token manually.</p>

        <div id="qr-reader" />

        <button onClick={startScanner}>
          Start QR Scanner
        </button>

        <button onClick={stopScanner}>
          Stop Scanner
        </button>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            validateTicket(qrToken);
          }}
        >
          <label>QR token</label>

          <input
            value={qrToken}
            onChange={(e) => setQrToken(e.target.value)}
            placeholder="Enter QR token"
          />

          <button type="submit">
            Validate Ticket
          </button>
        </form>

        {validation && (
          <div className={validation.valid ? "success-message" : "error-message"}>
            <h3>
              {validation.valid ? "Entry Allowed" : "Entry Denied"}
            </h3>

            <p>{validation.message}</p>

            {validation.ticket_code && (
              <p>Ticket: {validation.ticket_code}</p>
            )}

            {validation.event_name && (
              <p>Event: {validation.event_name}</p>
            )}
          </div>
        )}
      </section>
    </main>
  );
}
