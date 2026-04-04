export default function ComparisonTable({ products }) {
  if (!products || products.length === 0) return null;

  const specKeys = new Set();
  products.forEach(p => {
    if (typeof p.specs === "object") {
      Object.keys(p.specs).forEach(k => specKeys.add(k));
    }
  });

  const rows = Array.from(specKeys);

  return (
    <div className="mt-10 p-6 bg-white rounded-2xl shadow-xl border border-gray-200 overflow-x-auto">
      <table className="min-w-full border-collapse">
        <thead>
          <tr className="bg-gray-100">
            <th className="p-4 font-bold text-left text-gray-700 border-b">Feature</th>
            {products.map((p, idx) => (
              <th key={idx} className="p-4 text-center font-semibold border-b text-blue-600">
                {p.name}
              </th>
            ))}
          </tr>
        </thead>

        <tbody>
          {rows.map((row, idx) => (
            <tr key={idx} className="hover:bg-gray-50 transition">
              <td className="p-3 font-medium text-gray-700 border-b">{row}</td>
              {products.map((p, i) => (
                <td key={i} className="p-3 text-center text-gray-900 border-b">
                  {p.specs?.[row] || "-"}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
