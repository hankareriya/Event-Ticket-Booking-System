
import { useEffect, useState } from "react";
import EventCard from "../components/EventCard";
import api, { getErrorMessage } from "../services/api";

export default function Events() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [filters, setFilters] = useState({
    name: "",
    category: "",
    venue: "",
    min_price: "",
    max_price: "",
    start_date: "",
    end_date: "",
  });

  async function loadEvents() {
    setLoading(true);
    setError("");

    try {
      const response = await api.get("/events");

      setEvents(
        Array.isArray(response.data)
          ? response.data
          : response.data.items || response.data.events || []
      );
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  async function searchEvents(e) {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      const params = Object.fromEntries(
        Object.entries(filters).filter(
          ([, value]) => value !== ""
        )
      );

      const response = await api.get("/events/search", {
        params,
      });

      setEvents(
        Array.isArray(response.data)
          ? response.data
          : response.data.items || response.data.events || []
      );
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  function handleChange(e) {
    setFilters({
      ...filters,
      [e.target.name]: e.target.value,
    });
  }

  function clearFilters() {
    setFilters({
      name: "",
      category: "",
      venue: "",
      min_price: "",
      max_price: "",
      start_date: "",
      end_date: "",
    });

    loadEvents();
  }

  useEffect(() => {
    loadEvents();
  }, []);

  return (
    <main className="container">
      <section className="page-header">
        <h1>Discover Events</h1>
        <p>Find and book your next experience.</p>
      </section>

      <form className="filter-form" onSubmit={searchEvents}>
        <input
          name="name"
          value={filters.name}
          onChange={handleChange}
          placeholder="Search event name"
        />

        <input
          name="category"
          value={filters.category}
          onChange={handleChange}
          placeholder="Category"
        />

        <input
          name="venue"
          value={filters.venue}
          onChange={handleChange}
          placeholder="Venue"
        />

        <input
          type="number"
          name="min_price"
          value={filters.min_price}
          onChange={handleChange}
          placeholder="Minimum price"
        />

        <input
          type="number"
          name="max_price"
          value={filters.max_price}
          onChange={handleChange}
          placeholder="Maximum price"
        />

        <label>Start date</label>
        <input
          type="date"
          name="start_date"
          value={filters.start_date}
          onChange={handleChange}
        />

        <label>End date</label>
        <input
          type="date"
          name="end_date"
          value={filters.end_date}
          onChange={handleChange}
        />

        <button type="submit">Search</button>

        <button type="button" onClick={clearFilters}>
          Clear Filters
        </button>
      </form>

      {error && <p className="error-message">{error}</p>}

      {loading ? (
        <p>Loading events...</p>
      ) : events.length === 0 ? (
        <p>No upcoming events found.</p>
      ) : (
        <div className="event-grid">
          {events.map((event) => (
            <EventCard key={event.id} event={event} />
          ))}
        </div>
      )}
    </main>
  );
}
