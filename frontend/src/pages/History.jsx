import { useEffect, useState } from "react";
import { api } from "../api";

export default function History() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchHistory = async () => {
    setLoading(true);
    try {
      const res = await api.get("/history?limit=50");
      setHistory(res.data.history || []);
    } catch (err) {
      alert("Failed to fetch history");
    }
    setLoading(false);
  };

  const handleDelete = async (id) => {
    if (!confirm("Delete this search?")) return;
    try {
      await api.delete(`/history/${id}`);
      setHistory(history.filter(h => h.id !== id));
    } catch (err) {
      alert("Failed to delete");
    }
  };

  const handleRecheck = async (id) => {
    try {
      const res = await api.post(`/recheck/${id}`);
      alert("Recheck done. You can view details below.");
      // Optional: redirect to details page if implemented
    } catch (err) {
      alert("Failed to recheck");
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  if (loading) return <p className="p-6 text-center">Loading...</p>;

  if (history.length === 0)
    return <p className="p-6 text-center">No previous searches found.</p>;

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <h1 className="text-3xl font-bold mb-6 text-center">Search History</h1>
      <table className="min-w-full border rounded-lg overflow-hidden">
        <thead className="bg-gray-200">
          <tr>
            <th className="border p-3 text-left">ID</th>
            <th className="border p-3 text-left">Product Name</th>
            <th className="border p-3 text-left">URLs Count</th>
            <th className="border p-3 text-left">Date</th>
            <th className="border p-3 text-center">Actions</th>
          </tr>
        </thead>
        <tbody>
          {history.map((h) => (
            <tr key={h.id} className="border-b">
              <td className="border p-3">{h.id}</td>
              <td className="border p-3">{h.product_name || "N/A"}</td>
              <td className="border p-3">{(h.product_urls || []).length}</td>
              <td className="border p-3">{new Date(h.created_at).toLocaleString()}</td>
              <td className="border p-3 text-center flex gap-2 justify-center">
                <button
                  onClick={() => handleRecheck(h.id)}
                  className="px-3 py-1 bg-blue-600 text-white rounded"
                >
                  Recheck
                </button>
                <button
                  onClick={() => handleDelete(h.id)}
                  className="px-3 py-1 bg-red-600 text-white rounded"
                >
                  Delete
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
