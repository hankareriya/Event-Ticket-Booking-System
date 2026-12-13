
import { useEffect, useState } from "react";
import api, { getErrorMessage } from "../services/api";

export default function MyTickets() {
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get("/tickets/me")
      .then((response) => {
        setTickets(response.data);
      })
      .catch((err) => {
        setError(getErrorMessage(err));
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  async function downloadQR(ticket) {
    try {
      const response = await api.get(
        `/tickets/${ticket.id}/qr`,
        { responseType: "blob" }
      );

      const url = window.URL.createObjectURL(response.data);

      const link = document.createElement("a");
      link.href = url;
      link.download = `${ticket.ticket_code}.png`;

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.URL.revokeObjectURL(url);
    } catch (err) {
      setError(getErrorMessage(err));
    }
  }

  if (loading) {
    return <main className="container">Loading tickets...</main>;
  }

  return (
    <main className="container">
      <div className="ticket-heading">
        <div>
          <h1>My Digital Tickets</h1>
          <p>Keep your tickets ready for event entry.</p>
        </div>

        <button onClick={() => window.print()}>
          Print / Save as PDF
        </button>
      </div>

      {error && <p className="error-message print-hidden">{error}</p>}

      {tickets.length === 0 ? (
        <div className="empty-state print-hidden">
          <h3>No tickets available</h3>
          <p>Book an event to receive your digital tickets.</p>
        </div>
      ) : (
        <div className="ticket-list">
          {tickets.map((ticket) => (
            <article className="digital-ticket" key={ticket.id}>
              <div className="ticket-header">
                <h2>EVENT TICKET</h2>
                <span className={ticket.status}>
                  {ticket.status}
                </span>
              </div>

              <h3>{ticket.event_name}</h3>

              <p>
                <strong>Ticket code:</strong> {ticket.ticket_code}
              </p>

              <p>
                <strong>Venue:</strong> {ticket.venue}
              </p>

              <p>
                <strong>Date:</strong>{" "}
                {new Date(ticket.event_date).toLocaleString()}
              </p>

              <p>
                <strong>Booking reference:</strong> {ticket.booking_id}
              </p>

              {ticket.status === "valid" && (
                <button
                  className="print-hidden"
                  onClick={() => downloadQR(ticket)}
                >
                  Download QR Code
                </button>
              )}

              {ticket.status === "checked_in" && (
                <p>Ticket already checked in.</p>
              )}

              {ticket.status === "cancelled" && (
                <p>This ticket has been cancelled.</p>
              )}
            </article>
          ))}
        </div>
      )}
    </main>
  );
}
