import { useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import API from "../services/api";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from "chart.js";

import { Bar } from "react-chartjs-2";

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
);

function Dashboard() {
  const navigate = useNavigate();

  const token = localStorage.getItem("token");
  const user = JSON.parse(localStorage.getItem("user"));

  const [stats, setStats] = useState({
    products: 0,
    categories: 0,
    suppliers: 0,
    stockBatches: 0,
    expiryAlerts: 0,
  });

  const fetchStats = async () => {
    try {
      const [products, categories, suppliers, stockBatches, expiryAlerts] =
        await Promise.all([
          API.get("/products"),
          API.get("/categories"),
          API.get("/suppliers"),
          API.get("/stock-batches"),
          API.get("/expiry-alerts"),
        ]);

      setStats({
        products: products.data.length,
        categories: categories.data.length,
        suppliers: suppliers.data.length,
        stockBatches: stockBatches.data.length,
        expiryAlerts: expiryAlerts.data.length,
      });
    } catch {
      console.log("Error while fetching dashboard statistics!");
    }
  };

  const chartData = {
    labels: [
      "Products",
      "Categories",
      "Suppliers",
      "Stock Batches",
      "Expiry Alerts",
    ],
    datasets: [
      {
        label: "Total",
        data: [
          stats.products,
          stats.categories,
          stats.suppliers,
          stats.stockBatches,
          stats.expiryAlerts,
        ],
        backgroundColor: [
          "#285943",
          "#4b8065",
          "#75a88b",
          "#a3c9b2",
          "#c5dfce",
        ],
        borderRadius: 6,
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        display: false,
      },
      title: {
        display: true,
        text: "Food Shop Statistics",
      },
    },
  };

  useEffect(() => {
    if (!token || !user) {
      navigate("/");
    } else {
      const loadStats = async () => {
        await fetchStats();
      };

      loadStats();
    }
  }, [token, user, navigate]);

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");

    navigate("/");
  };

  return (
    <div className="dashboard-container">
      <aside className="sidebar">
        <h2>Food Shop</h2>

        <nav>
          <a href="/dashboard">Dashboard</a>
          <a href="/products">Products</a>
          <a href="/categories">Categories</a>
          <a href="/suppliers">Suppliers</a>
          <a href="/stock-batches">Stock Batches</a>
          <a href="/expiry-management">Expiry Management</a>
        </nav>

        <button onClick={handleLogout}>Logout</button>
      </aside>

      <main className="dashboard-main">
        <header className="dashboard-header">
          <h1>Dashboard</h1>
          <p>Welcome, {user.name}!</p>
        </header>

        <section className="dashboard-welcome">
          <h2>Welcome to Food Shop Management System</h2>
          <p>Manage your shop activities from one place.</p>
        </section>

        <section className="dashboard-cards">
          <div className="dashboard-card">
            <h3>Products</h3>
            <p>{stats.products}</p>
          </div>

          <div className="dashboard-card">
            <h3>Categories</h3>
            <p>{stats.categories}</p>
          </div>

          <div className="dashboard-card">
            <h3>Suppliers</h3>
            <p>{stats.suppliers}</p>
          </div>

          <div className="dashboard-card">
            <h3>Stock Batches</h3>
            <p>{stats.stockBatches}</p>
          </div>

          <div className="dashboard-card">
            <h3>Expiry Alerts</h3>
            <p>{stats.expiryAlerts}</p>
          </div>
        </section>

        <section className="dashboard-chart">
          <Bar data={chartData} options={chartOptions} />
        </section>

        <section className="dashboard-user">
          <h3>User Information</h3>
          <p>Name: {user.name}</p>
          <p>Email: {user.email}</p>
          <p>Role: {user.role}</p>
        </section>
      </main>
    </div>
  );
}

export default Dashboard;
