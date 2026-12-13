
import { Navigate, Route, Routes } from "react-router-dom";

import { useAuth } from "./context/AuthContext";

import Navbar from "./components/Navbar";
import ProtectedRoute from "./components/ProtectedRoute";

import Register from "./pages/Register";
import Login from "./pages/Login";
import Events from "./pages/Events";
import EventDetails from "./pages/EventDetails";
import MyBookings from "./pages/MyBookings";
import MyWaitlist from "./pages/MyWaitlist";
import MyTickets from "./pages/MyTickets";
import AdminDashboard from "./pages/AdminDashboard";

import "./App.css";

function HomeRedirect() {
  const { user, loading } = useAuth();

  if (loading) {
    return <p>Loading...</p>;
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return (
    <Navigate
      to={user.role === "admin" ? "/admin" : "/events"}
      replace
    />
  );
}

export default function App() {
  return (
    <div className="app">
      <Navbar />

      <Routes>
        <Route path="/" element={<HomeRedirect />} />

        <Route path="/register" element={<Register />} />
        <Route path="/login" element={<Login />} />

        <Route element={<ProtectedRoute />}>
          <Route path="/events" element={<Events />} />
          <Route path="/events/:id" element={<EventDetails />} />

          <Route path="/my-bookings" element={<MyBookings />} />
          <Route path="/my-waitlist" element={<MyWaitlist />} />
          <Route path="/my-tickets" element={<MyTickets />} />
        </Route>

        <Route element={<ProtectedRoute adminOnly />}>
          <Route path="/admin" element={<AdminDashboard />} />
        </Route>

        <Route path="*" element={<HomeRedirect />} />
      </Routes>

      <footer className="footer">
        <p>Event Booking System © 2026</p>
      </footer>
    </div>
  );
}
