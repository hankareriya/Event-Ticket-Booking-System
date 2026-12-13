
import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout, isAdmin } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <header className="navbar">
      <NavLink to={user ? "/events" : "/login"} className="logo">
        Event<span>Book</span>
      </NavLink>

      <nav>
        {user && (
          <>
            <NavLink to="/events">Events</NavLink>
            <NavLink to="/my-bookings">My Bookings</NavLink>
            <NavLink to="/my-waitlist">My Waitlist</NavLink>
            <NavLink to="/my-tickets">My Tickets</NavLink>

            {isAdmin && (
              <NavLink to="/admin">Admin Dashboard</NavLink>
            )}
          </>
        )}
      </nav>

      <div className="navbar-right">
        {user ? (
          <>
            <span>{user.name}</span>
            <button onClick={handleLogout}>Logout</button>
          </>
        ) : (
          <>
            <NavLink to="/login">Login</NavLink>
            <NavLink to="/register">Register</NavLink>
          </>
        )}
      </div>
    </header>
  );
}
