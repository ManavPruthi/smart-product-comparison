import { useState } from "react";
import { api } from "../api";
import ComparisonGrid from "../components/ComparisonGrid";
import ComparisonTable from "../components/ComparisonTable";
import { Link } from "react-router-dom";

export default function Home() {
  const [inputText, setInputText] = useState("");
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(false);   // <-- NEW

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!inputText.trim()) return;

    setLoading(true);   // <-- START LOADING
    setProducts([]);

    try {
      const response = await api.post("/compare", {
        urls: inputText.split("\n").map((url) => url.trim()),
      });

      setProducts(response.data.products || []);
    } catch (error) {
      console.error("Error comparing products:", error);
    } finally {
      setLoading(false); // <-- STOP LOADING
    }
  };

  return (
    <div className="container mx-auto p-4">

      <div className="flex justify-between items-center mb-4">
        <h1 className="text-2xl font-bold text-center">Smart Product Comparison</h1>

        <Link
          to="/history"
          className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg"
        >
          View History
        </Link>
      </div>

      <form onSubmit={handleSubmit} className="mb-6">
        <textarea
          className="w-full h-32 border rounded p-2"
          placeholder="Paste product URLs : one per line"
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
        />
        <button
          type="submit"
          className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded mt-3"
        >
          Compare Products
        </button>
      </form>

      {/* LOADING TEXT DISPLAY */}
      {loading && (
        <p className="text-center text-lg font-semibold">Loading...</p>
      )}

      {!loading && products.length > 0 && (
        <>
          <ComparisonGrid products={products} />
          <ComparisonTable products={products} />
        </>
      )}
    </div>
  );
}
