export default function Hero() {
  return (
    <section className="flex flex-col items-center justify-center text-center min-h-screen bg-gradient-to-b from-blue-50 to-white pt-24">
      <h1 className="text-5xl font-extrabold text-gray-800 mb-4">
        Manage Your Aircraft Fleet <br /> Efficiently & Intelligently
      </h1>
      <p className="text-lg text-gray-600 max-w-2xl mb-8">
        Track aircrafts, monitor sensors, manage crews, and schedule flights —
        all in one powerful dashboard.
      </p>
      <div className="flex space-x-4">
        <a href="/signup" className="bg-blue-600 text-white px-6 py-3 rounded-xl shadow hover:bg-blue-700 transition">
          Get Started
        </a>
        <a href="#features" className="px-6 py-3 rounded-xl border border-blue-600 text-blue-600 hover:bg-blue-50 transition">
          Learn More
        </a>
      </div>
    </section>
  );
}
