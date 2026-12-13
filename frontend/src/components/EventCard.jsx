
import { Link } from "react-router-dom";

export default function EventCard({ event }) {
  const soldOut = event.available_seats <= 0;

  return (
    <div className="event-card">
      <div className="event-card-header">
        <span>{event.category}</span>
      </div>

      <div className="event-card-body">
        <h3>{event.name}</h3>

        <p>{event.description}</p>

        <p>
          <strong>Venue:</strong> {event.venue}
        </p>

        <p>
          <strong>Date:</strong>{" "}
          {new Date(event.date_time).toLocaleString()}
        </p>

        <p>
          <strong>Price:</strong> ₹{event.ticket_price}
        </p>

        <p>
          <strong>Available seats:</strong>{" "}
          {event.available_seats}
        </p>

        <span className={soldOut ? "sold-out" : "available"}>
          {soldOut ? "Sold Out" : "Available"}
        </span>

        <Link
          to={`/events/${event.id}`}
          className="primary-link"
        >
          View Details
        </Link>
      </div>
    </div>
  );
}
